# Eth R&D Discord 2025-2026: execution-layer networking, blob/cell propagation, slot-time changes

## 1. Scope

What the Eth R&D Discord (archive up to 2026-10-09) says about: the devp2p `eth` protocol versions eth/68 to eth/73, `snap/2`,
EL discovery (discv4 to discv5), the sparse blobpool (EIP-8070) and its follow-ups, mempool announcement changes (EIP-8077, EIP-8094),
cell-level deltas / partial messages for PeerDAS (EIP-8136), shorter slots (EIP-7782, EIP-8198), fast payload broadcast (EIP-8411),
and the "P2P networking" breakout calls #1-#11 (May-Nov 2026). Each Discord claim is checked against the EIP text, the devp2p spec,
forum posts and call summaries where these exist. Research date: 2026-11-18.

Channels read in full: `el-networking`, `sparse-blobpool`, `cell-level-deltas`, `P2P_networking__9_...`, `shorter-slot-times`,
`8198-quick-slots`, `8411-fast-payloads`, `delayed-execution`, `node-requirements`. Read selectively (grep, then the passages around the hits):
`data-availability-sampling`, `peerdas-testing`, `block-access-lists`, `execution-dev/2025`, `execution-dev/2026`, `allcoredevs/2025`, `allcoredevs/2026`.
All transcript paths below are relative to `sources/discord/archive/`. Primary sources are saved in `sources/raw/discord-el-networking/`.

**Main gap.** In the assigned channels nobody discussed replacing RLPx, running QUIC on the EL, a post-quantum devp2p handshake,
or ethp2p for the EL. The only grep hits for "RLPx" in 2025-2026 are log lines and a quoted message-size limit. The devp2p `rlpx.md`
spec was last changed on 2023-11-27 (commit list in `gh api repos/ethereum/devp2p/commits`). See section 4.6 and section 9.

---

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2024-10-05 | EIP-7782 "Reduce Block Latency" (12 s to 6 s) created | `raw/.../eip-7782.md` |
| 2025-01-17..26 | kevaundray opens `#node-requirements`; draft of EIP-7870 (hardware and bandwidth recommendations) posted as EIPs PR 9270 | `node-requirements.md` 2025-01-17, 2025-01-26 |
| 2025-02-08 | fradamt proposes the "mempool change" for PeerDAS: blob txs carry cell proofs computed by the sender (network wrapper change) | `peerdas-testing.md` 2025-02-08; https://hackmd.io/@fradamt/mempool-change |
| 2025-03-24 | Latest eth/69 changes are in EIPs PR 9237; Besu agrees | `execution-dev/2025.md` 2025-03-24 |
| 2025-03-25 | cskiraly: "cell-level messaging" lets getBlobs supply part of a column, so not every node needs all blobs | `peerdas-testing.md` 2025-03-25 |
| 2025-04-08 | cskiraly lists three getBlobs semantics; Lighthouse drops partial getBlobs responses | `peerdas-testing.md` 2025-04-08 |
| 2025-04-22..05-20 | `#delayed-execution` (EIP-7886): free-DA problem, then a BAL-based variant. Channel archived 2025-12-02 | `delayed-execution.md` |
| 2025-05-12 | devp2p `caps/eth.md` updated for eth/69 (EIP-7642) | devp2p commit list |
| 2025-05-29 | Nimbus EL has eth/69; Besu has it behind an `-X` flag | `allcoredevs/2025.md` 2025-05-29 |
| 2025-06-04 | leobago, "A new design for DAS and sharded blob mempools" (ethresear.ch 22537) | `raw/.../ethresearch-sharded-blob-mempools-22537.md` |
| 2025-06-16 | EIP-7975 eth/70 (partial receipt lists) created | `eip-7975.md` |
| 2025-06-30 | terencechain posts mainnet attestation-arrival timing capture | `shorter-slot-times.md` 2025-06-30 |
| 2025-07-25..08-05 | Debate: slot deadlines in config (ms or fractions) vs compile-time presets (consensus-specs PR 3510) | `shorter-slot-times.md` |
| 2025-08-04 | fradamt: lower networking duplication before going to 2D DAS; move to 32 field elements per cell | `data-availability-sampling.md` 2025-08-04 |
| 2025-08-15 | cskiraly proposes a dedicated EL networking channel (topics: discovery, devp2p, mempool partial diffusion) | `execution-dev/2025.md` 2025-08-15 |
| 2025-09-03 | MarcoPolo, "Gossipsub's Partial Messages Extension and Cell Level dissemination" (ethresear.ch 23017) | `raw/.../ethresearch-partial-messages-cell-dissemination-23017.md` |
| 2025-09-03 | misilva73, "An analysis of attestation timings in a 6 s slot" (ethresear.ch 23016) | `raw/.../ethresearch-attestation-timings-6s-23016.md` |
| 2025-10-06 | `#el-networking` channel opens | `el-networking.md` 2025-10-06 |
| 2025-10-24 | fjl: EIP-7542 (an earlier eth/70) withdrawn; "eth/69 is implemented by all clients at this point" | `execution-dev/2025.md` 2025-10-24 |
| 2025-10-29 | EIP-8070 sparse blobpool created (Magicians thread opened 2025-10-30) | `eip-8070.md`, `magicians-eip8070-26023.md` |
| 2025-11-07 | EIP-8077 (announce transactions with nonce) created | `eip-8077.md` |
| 2025-11-27 | cskiraly proposes discv5 deadlines: support by 2026-01-15, on by default by 2026-01-31, v4 off after 2026-03-31 | `el-networking.md` 2025-11-27 |
| 2025-11-28 | fjl: Geth finished eth/70; "we need this EIP to scale beyond 80M gas"; Geth will remove eth/68 soon | `el-networking.md` 2025-11-28 |
| 2025-11-29 / 12-02 | EIP-8094 (eth/vhash) created; cskiraly introduces EIP-8077 and EIP-8094 | `eip-8094.md`, `el-networking.md` 2025-12-02 |
| 2025-12-02 | discv5 tracker published at notes.ethereum.org/@cskiraly/el-discovery-v5-tracker | `el-networking.md` 2025-12-02 |
| 2025-12-04 | ACDE: EIP-8070 noted "CFI*" for Glamsterdam; on 2025-12-18 "not yet reflected as CFI, pending ACDC confirmation" | `allcoredevs/2025.md` 2025-12-04, 2025-12-18 |
| 2025-12-10 | garyrong: take BALs out of the block body; add `GetBlockLevelAccessList (0x12)` / `(0x13)` to eth | `block-access-lists.md` 2025-12-10 |
| 2026-01-29 | ACDE: EIP-8070 on the agenda; cskiraly's slides on EIP-8077 and EIP-8094 | `allcoredevs/2026.md` 2026-01-29 |
| 2026-02-12 | EIP-8159 eth/71 (BAL exchange) created | `eip-8159.md` |
| 2026-03-06 | EIP-8189 snap/2 created; 2026-03-10 ethresear.ch post "Snap v2: replacing trie healing with BALs" | `eip-8189.md`, `el-networking.md` 2026-03-10 |
| 2026-03-17 | snap/2 uses new message IDs 0x08/0x09 (not reused 0x06/0x07) | `execution-dev/2026.md` 2026-03-17 |
| 2026-03-17 | EIP-8198 Quick Slots created | `eip-8198.md` |
| 2026-03-30 | devp2p spec: eth/70 merged; bosulmun posts the Geth statement on EIP-8070 (HackMD) | devp2p commits; `el-networking.md` 2026-03-30 |
| 2026-04-16..24 | `#cell-level-deltas` opens; blob-devnet-0 runs partial messages only; Lighthouse merges cell-level deltas to `unstable` (04-24) | `cell-level-deltas.md` |
| 2026-04-23 | execution-apis PR 774 (`engine_getBlobsV4`, FCUv4 `custodyColumns`) presented; merged 2026-05-01 | `el-networking.md` 2026-04-23; `gh pr view 774` |
| 2026-05-12 | eth/71 "SFI'd"; devp2p PR 264 opened for merge | `el-networking.md` 2026-05-12 |
| 2026-05-20 | P2P Networking call #1 (cell-level deltas, sparse blobpool, ethp2p) | `raw/.../pm-p2p-call-2051.md`, `magicians-p2p-call-1-28500.md` |
| 2026-05-21 | `engine_hasBlobs` merged in Geth master (PR 34859) | `cell-level-deltas.md` 2026-05-21 |
| 2026-06-03 | `#sparse-blobpool` opens; P2P call #2 | `sparse-blobpool.md` |
| 2026-06-04 | devp2p: eth/71 merged | devp2p commits |
| 2026-06-15 | devp2p: discv5 topic discovery spec merged (PR 270) | devp2p commits |
| 2026-07-01 | devp2p: snap/2 spec merged; P2P call #3 | devp2p commits |
| 2026-07-02 | devp2p: eth/72 "cell level blob relay" merged (PR 263, author healthykim) | `gh pr view 263 --repo ethereum/devp2p` |
| 2026-07-15 | Geth PR 34047 "implement sparse blobpool" merged | `gh pr view 34047` |
| 2026-07-20 | ACDT summary: "QUIC confirmed enabled on devnet 7" (CL libp2p; AI-generated summary) and "Discv5 only for EL on devnet 8" | `allcoredevs/2026.md` 2026-07-20 |
| 2026-07-27 / 08-03 | ACDT: sparse-blobpool Engine API for devnet 8; dispute over `custodyColumns` inside FCU | `allcoredevs/2026.md` 2026-07-27, 2026-08-03 |
| 2026-07-29 | cskiraly: kurtosis results for discv5-only, by client | `el-networking.md` 2026-07-29 |
| 2026-09-01 | EIP-8408 eth/73 (indexed cell requests) created | `eip-8408.md` |
| 2026-09-05 | EIP-8411 Fast Execution Payload Broadcast created (EIPs PR 12299) | `eip-8411.md` |
| 2026-09-17 / 09-23 | cskiraly, ethresear.ch 26025 (segmented diffusion) and 26070 (Shadow cross-check) | `raw/...` |
| 2026-09-24 | cskiraly, CHAMP peer-protection post; shipped in Geth v1.17.5 | `el-networking.md` 2026-09-24 |
| 2026-09-25 | EIP-8198 consensus specs merged (consensus-specs PR 5592) | `shorter-slot-times.md` 2026-09-25 |
| 2026-10-01..02 | `#8411-fast-payloads`: contested necessity debate | `8411-fast-payloads.md` |
| 2026-10-07 | P2P call #9: 8411 discussed; agreement on "minimal segmentation and batch publishing" | `magicians-p2p-call-9-29902.md` |
| 2026-10-07 | yorickdowne: discv5 defaults per client (from `--help` texts) | `el-networking.md` 2026-10-07 |
| 2026-10-08 | Proposal: run 8198 toggled off (12 s) if fewer than 3 clients support quick slots by 2026-10-28 | `8198-quick-slots.md` 2026-10-08 |
| ~2026-10-19 | Lighthouse enables partial messages on mainnet by default (reported on P2P call #10, 2026-10-21) | `magicians-p2p-call-10-29970.md` |
| 2026-10-30 | devp2p: `Cells` response cells listed blob-major (PR 291) | devp2p commits |
| 2026-11-01 | Last-call deadline for EIP-7975, EIP-8159, EIP-8189, EIP-8070 | EIP front matter |
| 2026-11-05 | Magicians: GetCells/Cells request-id layout splits implementations (reth vs geth/Nethermind/Besu) | `magicians-eip8070-26023.md` #4 |

---

## 3. How it works

### 3.1 devp2p `eth` versions in 2025-2026 (wire formats)

Source: `raw/.../devp2p-caps-eth.md` (master, fetched 2026-11-18). Its header says "The current protocol version is **eth/72**".
The change log dates the versions as eth/69 (April 2025), eth/70 (June 2025), eth/71 (June 2026) and eth/72 (July 2026). These are the
dates of the EIP/spec work, not of deployment.

**eth/69 (EIP-7642, status Final).** Sources: `eip-7642.md`, `devp2p-caps-eth.md`.
- `Status (0x00)`: eth/68 `[version, networkid, td, blockhash, genesis, forkid]` becomes
  `[version: P, networkid: P, genesis: B_32, forkid, earliestBlock: P, latestBlock: P, latestBlockHash: B_32]`. The `td` (total difficulty) field is gone.
- `Receipts (0x10)`: receipt becomes `[tx-type, post-state-or-status, cumulative-gas, logs]`, with no `bloom` and none of the typed-receipt byte wrapping.
- New `BlockRangeUpdate (0x11)`: `[earliestBlock: P, latestBlock: P, latestBlockHash: B_32]`, sent "at most once per epoch (32 blocks)".
- Why: history expiry (clients may drop pre-merge history after 2025-05-01), so peers need to know which block range a node serves.
  Dropping the bloom saves "roughly 530GiB per syncing node or (at least) 95GiB snappy compressed".

**eth/70 (EIP-7975, Last Call, deadline 2026-11-01).** Source: `eip-7975.md`.
- `GetReceipts (0x0f)`: `[request-id: P, firstBlockReceiptIndex: P, [blockhash₁, ...]]`.
- `Receipts (0x10)`: `[request-id: P, lastBlockIncomplete: {0,1}, [[receipt₁, ...], ...]]`.
- A partial last list cannot be checked against the header's receipts root. The receiver applies sanity checks instead: the receipt count equals the
  transaction count; each receipt is at most `gaslimit/8` bytes; the total size is no larger than the block gas limit allows.
- Why: EIP-7825 caps a transaction at 16,777,216 gas, so one receipt has at most 2 MiB of log data. A block's receipt list, however, can pass
  the 10 MiB message cap that clients commonly apply "at a block gas limit of ~83M".

**eth/71 (EIP-8159, Last Call; "SFI'd" per nero_eth 2026-05-12).** Source: `eip-8159.md`.
- Header gains `block-access-list-hash: B_32 = keccak256(rlp(BAL))` after `requests-hash` (Amsterdam).
- `GetBlockAccessLists (0x12)`: `[request-id: P, [blockhash₁: B_32, ...]]`.
- `BlockAccessLists (0x13)`: `[request-id: P, [bal₁, bal₂, ...]]`. An unavailable BAL is returned as RLP empty string `0x80`. Recommended soft limit 2 MiB.
- BAL RLP layout: `[address, storage-changes, storage-reads, balance-changes, nonce-changes, code-changes]` per account, sorted by address.
  `block-access-index` is 0 for pre-execution system calls, `1..n` for transactions, and `n+1` for post-execution system calls and withdrawals.
- Why separate messages rather than adding BALs to block bodies: "BALs average ~70 KiB"; not every sync needs them; they are pruned on a different schedule.

**eth/72 (EIP-8070, Last Call).** Sources: `eip-8070.md`; `devp2p-caps-eth.md`, which differs from the EIP in places (see section 9).
- `NewPooledTransactionHashes (0x08)`: `[types: B, [size...], [hash...], cell_mask: B_16]`. The devp2p spec names the field `cells`.
  It is a 128-bit bitmap over `CELLS_PER_EXT_BLOB`; a set bit means the announcer holds that cell index for every blob of every type-3 tx in the message.
- `PooledTransactions (0x0a)`: type-3 transactions are sent without blobs. The EIP encodes them as `0x03 || rlp([tx_payload_body, wrapper_version, [], commitments, cell_proofs])`;
  `blobs` MUST be `0xc0` (empty list), not `0x80`.
- New `GetCells (0x14)`. devp2p form: `[request-id: P, [txhash...], cells: B_16]`, soft limit 64 hashes.
- New `Cells (0x15)`. devp2p form: `[request-id: P, [txhash...], [[cell: B_2048, ...], ...], cells: B_16]`, soft limit 2 MiB. Within a transaction group the cells are blob-major:
  "the cell of blob `b` at the `i`-th index set in the bitmap is at position `b * popcount(cells) + i`" (devp2p PR 291, 2026-10-30).
  The response bitmap must be a subset of the requested one. A peer that sends cells inconsistent with the bitmap "must be disconnected".
- Blob geometry, per the devp2p spec: a blob is 128 KiB and is extended into 128 cells of 2 KiB at rate 1/2. Cell indices in messages are per transaction:
  index i means "cell i of every blob in the tx".

**eth/73 (EIP-8408, Draft, 2026-09-01, author Vikram Bhattacharjee).** Source: `eip-8408.md`.
- Adds an "indexed" form to `GetCells`/`Cells`: `[request_id, [hash...], [mask_0: B_16, ...], mask_ids: B]`, with one byte per hash pointing into a table of
  unique masks. Limits: 1-64 hashes and 1-64 masks. Masks must be unique, all referenced, and listed in first-reference order (so the encoding is canonical).
  The shared form stays and MUST be used when all masks are equal. The two forms are told apart by RLP list length.
- The authors call it a conditional optimisation: "In one corrected sparse-node observation, 92 scheduling batches contained zero fragmented batches."
- Privacy note in the EIP: "transaction-specific masks reveal more information about a requester's missing data", so shared requests are preferred for routine sampling.

**Proposed, no version number yet:**
- EIP-8077 "eth/XX". `NewPooledTransactionHashes` gains `[txsource₁: B_20, ...]` and `[txnonce₁: P, ...]`.
  Status: Considered for Inclusion for Hegotá (`raw/.../eip-8081-hegota-meta.md`).
- EIP-8094 "eth/vhash". Type-3 txs are sent without sidecars, with new `GetPooledBlobs [request-id, [vhash...]]` / `PooledBlobs [request-id, [blob...]]`.
  Status: Declined for Inclusion for Hegotá.

### 3.2 `snap/2` (EIP-8189, Last Call)

Sources: `eip-8189.md`, `ethresearch-snap-v2-24333.md`, `el-networking.md` 2026-03-09..13, `block-access-lists.md` 2026-03-16..17.
- Removes `GetTrieNodes (0x06)` / `TrieNodes (0x07)`. Adds `GetBlockAccessLists (0x08)`: `[request-id, [blockhash...], bytes: P]` and `BlockAccessLists (0x09)`.
  Messages 0x00-0x05 are unchanged. A missing BAL is returned as `0x80`; responses may be truncated from the tail.
- Algorithm: pick pivot P (for example HEAD-64); bulk-download accounts, storage and bytecode at P. When P goes stale, fetch BALs for P+1..P' and apply them
  in strict order, checking each against its header hash. Finally recompute the state root.
  garyrong (2026-03-09): "In v1, we synchronize the trie and derive the leaves (flat states), in v2, we synchronize the leaves (flat state) and rebuild the trie."
- Reorg past the pivot: let W be the common ancestor. Collect the old-fork BALs for W+1..P, delete the entries changed only on the old fork, re-fetch them
  with range requests, then apply the new-fork BALs. If the orphaned BALs are unavailable, restart sync. Nodes **should** keep orphaned BALs for the retention period.
- BAL retention: the EL "MUST retain BALs for at least the duration the weak subjectivity period (`=3533 epochs`)" (`block-access-lists.md` 2025-12-19).
  On 2026-09-30 nero_eth asked ELs to raise this to 14299 epochs, to match the CL payload retention window.

### 3.3 Sparse blobpool (EIP-8070) mechanism

Sources: `eip-8070.md`, `devp2p-caps-eth.md`, `hackmd-bosulmun-sparse-blobpool.md`, `sparse-blobpool.md`.

- **Roles.** For each new type-3 tx a node becomes a *provider* with probability p = 0.15 (it fetches the full blob) or a *sampler* (it fetches only
  its CL custody columns). The decision may be remembered using "stateless heuristics", for example hashing tx properties with a time-bound value.
- **Provider:** after a peer signals full availability, fetch with `GetPooledTransactions` and `GetCells` using an all-ones mask, validate, and re-announce with an all-ones mask.
- **Sampler:** fetch only the tx body; wait for "at least 2 distinct provider announcements"; then request the custody-aligned cells. Requests to a provider add
  `C_extra = 1` random column ("sampling noise").
- **Parameters** (EIP §Parameters): p = 0.15; mesh degree D = 50 ("Geth's default"); `SAMPLES_PER_SLOT = 8`; reconstruction threshold 64 cells;
  minimum providers 2; `C_extra = 1`. The devp2p spec calls these `MIN_P = 0.15` ("local parameter greater than or equal to") and `AVAILABILITY_THRESHOLD = 2`.
- **Bandwidth formula:** 0.15 + 0.85/8 ≈ 0.25 of today's full blobpool, a ~4x reduction (EIP abstract).
- **Reliability (D = 50, p = 0.15):** P(at least 3 provider peers) = 0.985811; P(0 providers) = 0.000296. Secondary: 47 samplers holding 8 random columns each cover
  an expected 124.3 distinct columns, so P(≥64) > 99.99%. About 10 samplers are needed for >80% reconstruction probability.
- **Block builders:** "eager mode", p = 1.0 for every type-3 tx the builder intends to include. Switching to eager mode only 2-3 slots before building is
  "not recommended" because the change in behaviour reveals the builder and invites DoS.
- **Supernodes:** load-balance across samplers and providers; prefer reconstruction from 64 columns; keep larger peer sets.
- **Engine API:**
  - `engine_forkchoiceUpdatedV4` gains an optional `custodyColumns: DATA|null` (16-byte bitarray). On expansion the EL fetches the delta columns;
    on contraction it re-announces first and prunes afterwards.
  - `engine_getBlobsV4(versioned_blob_hashes, indices_bitarray: uint128)` returns `[]BlobCellsAndProofsV1 {blob_cells (nil for missing), proofs}`, timeout 500 ms.
  - Geth also added `engine_hasBlobs`, which reports presence only (PR 34859, merged 2026-05-21).
- **Geth prototype** (HackMD, about 2026-03-30): "The blobpool stores custody cells instead of full blobs"; there is a new "blob fetcher". Transactions and cells are fetched
  asynchronously with buffers, because cell validation needs the commitments carried with the tx, and tx acceptance needs the cells.
  "if k providers cannot be secured, the process switches to full fetch" (0.3% at p = 0.15, k = 2). After a custody change the union of the old and new sets is kept for a while.
  The tx hash, not the vhash, keys cell requests, so the requester does not know how many blobs a tx has, and "requests may be larger or smaller than expected".
- **Proposed rollout with mixed eth/71 and eth/72 peers** (same HackMD): always full-fetch from eth/71 peers and announce only fully available txs to them.

### 3.4 Cell-level deltas / partial messages (EIP-8136)

Sources: `eip-8136.md`, `ethresearch-partial-messages-cell-dissemination-23017.md`, `cell-level-deltas.md`.
- Uses the gossipsub Partial Messages Extension (libp2p/specs PR 685). A partial message is identified by a **Group ID** chosen by the application, not by a hash.
  In Fulu the Group ID is the block root; the topic is the column subnet; one cell is one bit in a bitmap. Peers exchange "partial IHAVE" and "partial IWANT" bitmaps
  ("partsMetadata"). Data can arrive in 1 RTT, compared with 1.5 RTT for announce, request, respond.
- Default dissemination is pull ("defaulting to a pull-based dissemination strategy of cells rather than a push based one"). The rule for eager push:
  "Eager push when there is confidence that this will be the first delivery of this partial message", for example for private blobs.
- Backward compatible, no fork needed: peers fall back to full columns when either side lacks the extension.
- The EIP warns that implementations "SHOULD NOT discriminate against peers that do not support this extension", and that "A peer should not score higher if they
  provide cells one at a time versus all at once".
- **Gloas version** (consensus-specs `specs/gloas/partial-columns/p2p-interface.md`): the partial data column header is removed. `PartialDataColumnGroupID` = `{beacon_block_root, slot}`
  (Lighthouse first implemented `{slot, beacon_block_root}`, fixed after aarshshahoffchain's report on 2026-09-04). Lists are `ProgressiveList`.
  danielknopik (2026-06-19) on why the slot is in the group ID: so a node can "discard that message instead of starting block lookup" for old slots.
- **EL interface used by CLs:** `getBlobsV3` (partial per-blob responses, nulls for missing), `hasBlobs` (bitmap of availability with no data, can be served from memory),
  and `getBlobsV4` (cells only). sukunrt (2026-05-12) summarised the reasoning: getBlobsV3 is "in the forwarding path for gossipsub. In metrics we see this call taking 100-500ms";
  hasBlobs lets the CL send its parts metadata immediately and fetch the data in parallel.

### 3.5 EIP-8411 Fast Execution Payload Broadcast

Source: `eip-8411.md` (Draft, created 2026-09-05; authors kamilsa, cskiraly, potuz, raulk, satushh).
- Replaces the EIP-7732 gossip topic `execution_payload` with `execution_payload_chunks`.
- Constants: `TOTAL_EXECUTION_PAYLOAD_CHUNKS = 64`; `CHUNK_INCLUSION_PROOF_DEPTH = 6`; `MAX_PAYLOAD_CHUNK_SIZE = MAX_PAYLOAD_SIZE // 64` (163,840 bytes).
- The builder's bid adds `payload_chunks_root` = `hash_tree_root(Vector[Bytes32, 64])` over the SHA-256 hashes of the chunks of the serialized `ExecutionPayloadEnvelope`.
  Chunks are unpadded (`chunk_size = ceil(len/64)`). `beacon_block_root` is removed from the envelope because the builder commits before the block exists.
- `PayloadChunk {payload_chunks_root, index, chunk, chunk_inclusion_proof[6], slot, beacon_block_root}`. `slot` and `beacon_block_root` are unauthenticated routing hints.
- Gossip checks: [IGNORE] current slot; [REJECT] index < 64 ("load-bearing", because `is_valid_merkle_branch` reads only the low 6 bits);
  [IGNORE] root seen in a valid bid; [REJECT] valid inclusion proof; [IGNORE] first seen per (root, index). Accepted chunks are forwarded immediately.
- Why 64: "not derived from measurement". It allows a later extension to c-kzg erasure coding (64 chunks extended to 128).
  Why Merkle rather than KZG: KZG "place[s] proof generation on the builder's critical path".

### 3.6 Slot-time proposals

- **EIP-7782** (Draft): 12 s to 6 s through `SLOT_SCHEDULE`; gas limit and blob target/limit halved. Deadlines: proposal 0 ms, attestations 3000 ms, aggregates 4500 ms.
  Motivation includes "It is impractical to increase block sizes beyond 10MiB without substantial networking changes" and "Bandwidth Smoothing".
- **EIP-8198 Quick Slots** (Draft; Considered for Inclusion for Hegotá): adds `SLOT_DURATION_SCHEDULE`, entries "MUST activate at the epoch of a network upgrade, `HEZE_FORK_EPOCH` or later",
  and moves to 10 s. Deadlines stay in basis points but are "pinned to the fork" because "propagation, aggregation, and block building carry fixed overheads".
  `MIN_BLOB_DATA_RETENTION_MS = 1572864000` (~18.2 days). The EL is decoupled: the base-fee rule reads header spacing and `BASE_FEE_REFERENCE_SLOT_SECONDS = 12`.
  Gas per second is kept by coordinating the gas-limit target ahead of the fork (×5/6, e.g. 100M to ~83.3M); without coordination the overshoot is up to 20%.
  Networking section: `MAXIMUM_GOSSIP_CLOCK_DISPARITY`, `TTFB_TIMEOUT` and `RESP_TIMEOUT` "MUST NOT be rescaled"; `EPOCHS_PER_SUBNET_SUBSCRIPTION` stays 256 epochs
  (rotation every ~22.8 h instead of ~27.3 h). Specs merged 2026-09-25 (consensus-specs PR 5592).

### 3.7 CHAMP (Geth peer protection)

Source: `ethresearch-champ-26074.md`. Geth drops a random peer when a pool is full (PR 31476, 2025). CHAMP shields the top ~10% per pool in each of three independent
dimensions, keeping at least 70% of each pool droppable:
- recent-included EMA: credit when a tx the peer delivered first is included;
- recent-finalized EMA: slow, about one day half-life;
- 1/RequestLatencyEMA for `GetPooledTransactions`: α = 0.01, about 70-sample half-life.

New peers are exempt for 10 minutes. Shipped in Geth v1.17.5 (PR 34702); the latency dimension is in PR 34771. A future "blob-serving" dimension is planned for the sparse blobpool.

---

## 4. Decision records

### 4.1 eth/69: announce served history range, drop bloom and TD
- *Decision:* new eth version with `earliestBlock`/`latestBlock` in `Status`, a `BlockRangeUpdate` message, receipts without bloom, and no TD.
- *Options considered:* EIP-7542 (an earlier "eth/70 - available-blocks-extended"), withdrawn "because a political decision on history expiry had not been reached at the time" (EIP-7642 motivation).
- *Why:* nodes may drop pre-merge history after 2025-05-01, and peers must know who still serves it. Blooms cost 530 GB per sync while no client stores them.
- *Discord:* pipermerriam (2025-03-24): "It would be good for EL teams to weigh in on the eth/69 changes. Besu has signaled they agree."
  fjl (2025-10-24): "This EIP is withdrawn. We implemented eth/69 instead... AFAIK eth/69 is implemented by all clients at this point."
  yperbasis (2026-02-10): Erigon since v3.2.0.
- *Status:* Final; deployed by all clients by late 2025. cskiraly (2026-02-10): "We are planning to deprecate eth/68 soonish. We are not seeing it used in nodes we run."

### 4.2 eth/70: paginated receipts rather than proofs
- *Decision:* paginate receipts with `firstBlockReceiptIndex` / `lastBlockIncomplete` and sanity checks; no Merkle proof for partial lists.
- *Options considered:* jochembrouwer (2026-02-15) proposed range proofs over the receipt trie ("We can do so by reconstructing the trie and just attaching a range proof there").
- *Why:* fjl (2026-02-15): "the downside of attaching a proof is that it slows down the delivery. The receipt trie is not stored by any client, it always has to be reconstructed in memory for hashing... With the current approach... we can use the same verifier that we use for all the other block body constituents."
  jochembrouwer agreed: "This is simpler and less viable for DoS."
- *Urgency:* fjl (2025-11-28): "we need this EIP to scale beyond 80M gas so it is somewhat urgent to get it launched in clients."
  Measurement by __flcl (2026-02-12, 100 mainnet blocks): average receipts RLP 212.13 KB per block, max 534.66 KB, average receipt 693 bytes. One 10M-gas airdrop tx had a
  470 KB receipt, "which means we need like 240MGas block full of such txs to start having problems". jochembrouwer (2026-02-16): ACDT reported that blocks with too-large receipts break networking in tests.
- *Consequence:* the receiver may buffer >10 MB of unvalidated input across requests (EIP rationale). mariusvanderwijden (2026-02-16): receipts are "not strictly necessary" for snap sync,
  and with history expiry "the demand to sync historical receipts will decrease significantly".
- *Status:* Last Call (2026-11-01); devp2p spec merged 2026-03-30; implemented in Geth (2025-11) and Besu main (`block-access-lists.md` 2026-04-21). Listed under "Networking EIPs" in the Glamsterdam meta EIP.

### 4.3 eth/71: BAL exchange as separate messages, plus snap/2
- *Decision:* add `GetBlockAccessLists`/`BlockAccessLists` (0x12/0x13) to eth/71 and duplicate them in snap/2 as 0x08/0x09.
- *Options considered:*
  1. Not serving BALs over p2p at all. draganrakita (2025-11-17): "most logical things for us is to not serve it over eth p2p, to not store it at all."
     jwasinger: "if it's not served over devp2p, then BALs cannot be used for the removal of snap sync healing phase."
  2. BALs inside the block body. garyrong (2025-12-10) argued against: smaller `BlockBodies`, an independent retention policy, and full-history nodes can omit BALs.
  3. snap/2 reusing the eth/71 messages instead of its own copies. nero_eth (2026-03-09): "it duplicates the messages in eth/71 and snap/2, following the 'sync primitives belong in satellite protocols' philosophy... I don't have a strong opinion on neither."
  4. A diff-only BAL request (`only_diff=True`, with `header.bal_hash = keccak(state_diff_hash || rlp(reads))`). nero_eth (2026-02-12): "not worth the complexity for saving a few KiB over the wire."
- *Why separate messages:* EIP-8159 rationale ("BALs average ~70 KiB"; optional retrieval; separate retention).
- *Status:* eth/71 "SFI'd" (nero_eth 2026-05-12); devp2p merged 2026-06-04. Client implementations reported by Besu, Erigon and Nimbus EL (2026-04/05); "all clients should have an eth/71 implementation" (2026-06-01).
  The EIP is in Last Call.

### 4.4 snap/2 message IDs: new or reused
- *Decision:* new IDs 0x08/0x09, not reusing 0x06/0x07.
- *Options and why:* garyrong (2026-03-17) preferred reuse: "reusing IDs can look cleaner at the protocol specification level... I would prefer the reusing one."
  mirgee (Besu): "If someone sees `0x08` in code, traces or metrics, increment-only numbering makes it easier... aliasing message IDs across versions is more error prone, whereas gaps are operationally harmless and ID space is abundant."
  matkt0 (Besu): "reusing IDs creates invisible technical debt."
- *Status:* new IDs adopted (EIPs PR 11418, reported by nero_eth 2026-03-17).

### 4.5 snap/2 rollout: tied to a fork or not
- *Decision:* not tied to the fork; each client rolls it out on its own timeline.
- *Arguments:* lukaszrozmej (2026-03-17): "recommend snap/2 being implemented and mark snap/1 obsolete... I wouldn't rip out snap/1 for a long time (chains without BAL's still need it)."
  garyrong: roll out serving and syncing together, because "If snap/2 is deployed for serving only, it will be negotiated as the primary protocol version... it may become difficult to find snap/1 peers for syncing"; and "if Geth is the only client supporting snap/2, it can still use snap/2... by syncing from other Geth nodes."
- *Reorg past pivot:* nero_eth (2026-03-09) set out three options: snap/1 fallback; restart ("most pragmatic"); keep orphaned BALs. He favoured keeping orphaned BALs, with snap/1 as fallback.
  garyrong (2026-03-10): "Option 3 is the better approach... store the BALs of orphaned blocks within the weak subjectivity period." gakonst: "seems like a nobrainer".
- *Status:* nero_eth (2026-08-06): "on own timelines / testnets. Iirc, most clients said to be ready for glamsterdam." Besu reports its snap v2 as "functionally complete" (`block-access-lists.md` 2026-08-05).
  devp2p spec merged 2026-07-01.

### 4.6 Ordered eth versions vs feature capabilities
- *Debate:* jochembrouwer (2026-04-15): "EIP-8070 was created before EIP-8150 (eth/71). So based on introductions EIP-8070 should be eth/71... it feels like 'protocol capabilities' active or not would be better here (partial receipts on/off, BALs on/off, sparse blobpool on/off) (But of course this somewhat blow up the complexity...)".
  (He wrote "EIP-8150"; the eth/71 EIP is 8159. EIP-8150 does not exist; fetching it returns 404.)
- *Outcome:* linear versions kept (eth/70, eth/71, eth/72, eth/73). Each version extends the previous one, so EIP-8070 requires EIP-8159.

### 4.7 EL discovery: discv5 mandatory, discv4 sunset
- *Decision (in progress):* every EL enables discv5 by default; discv4 then defaults to off. cskiraly first proposed deadlines (2025-11-27); then "off by Glamsterdam" (tracker).
- *Options considered:* (a) keep both indefinitely; (b) turn off discv4 at a hard fork; (c) per-client deprecation without coordination.
  __flcl (2025-11-27): "People don't upgrade nodes for long time, I'd deprecate right after the next fork probably" (Glamsterdam).
  deme1744 (Nimbus, 2026-02-11): "We would be happy to default turn off discv4 in Nimbus, but without indication/commitment that other clients will default turn on discv5, it could have an impact on the network."
  He also said (2026-02-17): "it is not really a hardfork change imo. But you can use the hardfork boundary to get every client updated to the default setting."
- *Why:* fjl (2025-10-13): "I really want to turn off discv4 by default... the only reason we still have it at all in Geth is to support clients which are not running v5... we are now at the point where all major clients have v5 implemented."
  Rationale document: devp2p `discv5/discv5-rationale.md` (tracker link). A side issue: a node cannot advertise in its ENR that it lacks discv5 (cskiraly 2025-10-13).
- *Engineering findings:*
  - Small networks find peers slowly over discv5: on Hoodi, "Full ramp-up took until 1:55... random search over many peers... a large part of these are already full" (cskiraly 2026-01-06).
    Planned fixes: faster random walk, topic index, and a devp2p-level peer exchange.
  - Same-UDP-port handling: Geth uses a fall-through ("get packet, if it's not v4, pass it on to next handler, which happens to be v5", cskiraly 2026-05-20). Reth does the reverse ("discv5 owns the socket and anything it doesn't recognize gets forwarded into discv4").
    Besu ran either v4 or v5, not both.
  - Bootstrapping discv5 from an enode: only Geth, Nethermind and Ethrex can (cskiraly 2026-07-29). deme1744: "I consider enode equally obsolete as discv4. And I've always considered discv5 from enode a hack. It defeats the purpose of ENRs."
  - Topic discovery: __flcl (2026-07-01) suggested topic = `keccak(rlp([fork_hash, fork_next]))`; fjl (2026-07-02): "we recently merged the spec of the service discovery system" (devp2p PR 270, 2026-06-15). fjl presented it on P2P call #9.
  - DNS discovery (EIP-1459) was kept: cskiraly (2026-07-30): "I would argue the DNS is part of our resilience, and wouldn't sunset it"; rjected: "fairly useful for testnet peering".
- *Status (2026-10-07, yorickdowne, from `--help`):*

  | Client | discv5 default |
  |---|---|
  | Erigon | discv5 only; discv4 behind a switch |
  | Nimbus EL | discv5 only; discv4 being removed (PR 4476) |
  | Geth, Ethrex, Nethermind, Reth | v4 and v5 |
  | Besu v26.9.0 | v4 by default; next version v4+v5 (PR 11344) |

  ACDT (2026-07-27): devnet 8 to run "discv5-only (no v4 fallback) to surface real errors". Mainnet discv4 shutdown had not been scheduled.

### 4.8 Sparse blobpool (EIP-8070): sampling inside the EL mempool
- *Decision:* probabilistic, custody-aligned cell sampling in the EL blobpool (eth/72) instead of full replication. The engine API is extended so the CL can tell the EL its custody set
  and fetch cells.
- *Problem:* EIP-8070: "the full-replication nature of today's EL blobpool will begin dominating bandwidth utilization... has already been observed in Fusaka devnets, where the average bandwidth consumption of a full node is dominated by the EL blobpool". On Fusaka devnet 5, "The average bandwidth consumption of the EL is ~4-5x that of the CL."
- *Options considered:*
  - Vertical/horizontal mempool sharding. The vertical design was "the preferred option discussed during devcon" (`execution-dev/2025.md` line ~198). See also leobago's sharded blob mempools post and fradamt's blob tickets (`data-availability-sampling.md` 2025-03-03).
  - Normative peer scoring, dropped: "we deemed this approach brittle and dropped the feature... such mechanism would strongly encode assumptions and confine the system to conform to some modellic behaviour" (EIP-8070).
  - More expressive announcement masks (per-tx masks, union types, RLE), rejected "at this time" as too complex. Indexed masks were later revived as eth/73.
  - Integrating EIP-8094 vhash addressing (Geth HackMD footnote, not adopted).
- *Why this design:* "preserves the unstructured, stochastic nature of the current blobpool rather than introducing complex sharding architectures, prioritizing simplicity and resilience" and "preserves the CL's ability to satisfy its own sampling needs with the pre-propagated data in the EL blobpool (through the `getBlobs` Engine API)" (EIP).
  Geth statement (bosulmun, HackMD): "it reduces bandwidth usage for non-proposer nodes while preserving the current role of the blobpool, which is the pre-propagation of custody columns."
- *Attacks discussed:*
  - EIP list: DoS by partial disclosure, selective withholding, eclipse, free riders. Sampling noise (`C_extra`) defends against a fake provider that stores only the victim's predictable columns.
  - kedihacker (Magicians, 2026-01-13): "I don't get how extra noise adds any security. Peers can act normally to eclipse a node then not serve more than 50 percent of a blob to block da."
  - Blobpool-poisoning scenario (`hackmd-sparse-blobpool-attack.md`): k attacker peers signal availability only to the victim. A0 enters the victim's pool but never propagates, and later nonces (A1...) become gapped elsewhere.
    The author notes Geth gives two-thirds of slots to inbound (MaxPeers 50: 34 in, 16 out) and randomly drops a peer every 3-7 minutes.
  - Geth's candidate heuristics: score peers by inclusion of announced txs and by response rate; cap accounts whose lowest-nonce tx is partial, and cap their share of the pool; periodically pick partial blobs at random for full fetch and drop them on failure.
- *Test results:*
  - Geth image `bosulmun/geth-sbp`; Ethrex branch (PR 6776, image `ethpandaops/ethrex:feat-l1-eip8070`).
  - Engine API hive tests: fab_10 (2026-08-11) got 145/145 passing for Besu after test fixes. Earlier failures came from test bugs: `gasLimit=15000` blob txs, and invalid versioned hashes.
  - Geth flag `txpool.fetchprobability` (0.15-1.0) for devnet latency tests (bosulmun 2026-06-18).
  - fab_10 (2026-09-25) saw duplicate eth/72 announcements on glamsterdam-devnet-8; they turned out to come from different peers ("this is not an issue").
  - bosulmun (2026-08-12): there is no tool to see when a submitted tx has propagated across a devnet.
  - The getBlobsV3 path is slower in sparse mode "Because the sparse blobpool does not keep blobs in the mempool (only cells), while getBlobsV3 expects them. So we need to recover them on demand" (bosulmun 2026-05-04).
  - cskiraly (2026-08-18) optimised Reed-Solomon and KZG in `go-eth-kzg` and `c-kzg-4844` "Triggered by some work on how we recover and serve blobs in sparse blobpool".
- *Engine API dispute:* ACDT 2026-07-27: "concerns about overloading FCU with custody columns field; separate `updateCustodyColumns` (?) call discussed but no change agreed".
  marioevz: "`custodyColumns` might not belong in the `forkchoiceUpdated` endpoint, raised by <potuz>, but there's no alternative proposal atm." ACDT 2026-08-03: "No resolution reached".
- *CL support gap:* bosulmun's table (2026-06-16):

  | CL | getBlobsV3 | getBlobsV4 |
  |---|---|---|
  | Lighthouse | unstable | draft PR |
  | Prysm | feature branch | none |
  | Lodestar | none | none |
  | Teku | none | none |
  | Nimbus | draft | none |

  barnabasbusa: "we just don't have enough ppl on many teams working in this as it's not a fork priority".
  tersec proposed skipping V3: "don't wait for some pointless intermediate period, more immediately obsolete jank". bosulmun: "once we have V4 it will replace V3".
- *Fork status:* CFI* at ACDE 2025-12-04; "optional in glam devnet 7" (bosulmun 2026-06-16). The Glamsterdam meta EIP lists 8070 under "Networking EIPs", not under SFI.
  The EIP itself says it "does not strictly require a hard fork... it is RECOMMENDED that this EIP be deployed within the context of a hard fork."
  Geth implementation merged to master 2026-07-15; Nethermind on branch `sparse-blob-pool`; Besu implementing the Engine API (2026-07-30).
- *Open (EIP "Open points"):* RBF impact; further threat modelling.

### 4.9 Sparse blobpool follow-up: eth/73 indexed cell requests (EIP-8408)
- *Decision (proposed):* allow per-tx masks through a deduplicated mask table, while keeping the shared form.
- *Options:* a parallel array of per-tx masks (16 bytes per hash), rejected as wasteful; partitioning batches into multiple shared requests (the status quo).
- *Why:* heterogeneous missing-cell sets appear after partial responses. The EIP's own data shows no fragmentation in practice (0 of 92 batches).
- *Status:* Draft. Its value depends on measurements still to be made.

### 4.10 EIP-8077: sender and nonce in tx announcements
- *Decision (proposed):* add `txsource` (B_20) and `txnonce` to `NewPooledTransactionHashes`.
- *Problem:* cskiraly (2025-10-08): Geth "never propagate[s] or announce[s] transactions which are behind a nonce gap"; for blobs "we don't even allow gaps at the moment, dropping transactions that are not in order... when pulling from multiple sources, blob transactions can easily arrive out-of-order."
  Besu instead keeps gapped txs in a memory-bounded "Sparse" layer evicted oldest-first (fab_10, 2025-10-08).
  cskiraly (2025-12-02): "I feel we are already suffering from having only limited info when scheduling pulls, and this will get much worse as we scale mempool capacity and nodes start to have partial views."
- *Options in the EIP:* restrict to blob txs only; send detailed announcements only probabilistically; identify txs by (source, nonce, RBF version); add fee fields so the receiver can compare RBF versions.
  The EIP also says it may be better to send richer announcements to fewer peers.
- *Security:* announced metadata is unverified until fetch. Answering announcements with `state[txsource].nonce` lookups is a state-read amplification (EIP-8141 frame txs).
  A mismatch with the fetched tx is a protocol violation.
- *Status:* Draft; Considered for Inclusion for Hegotá. The eth version number is unassigned ("eth/XX").

### 4.11 EIP-8094: blob-aware mempool (vhash) for RBF
- *Decision (proposed, then declined for Hegotá):* send type-3 txs without sidecars and fetch blobs by vhash.
- *Problem:* cskiraly (2025-12-02): "Even if we change only a few bytes, the whole content is ristributed again." RBF peaks during fee volatility, which is also when the network is loaded.
- *Options (EIP):* (1) put vhashes in announcements; (2) use nonce from EIP-8077 to guess "simple replacement"; (3, selected) push or announce txs without sidecar and add a separate sidecar request.
  The extra RTT of option 3 is offset by pushing small sidecar-less txs.
- *Status:* Declined for Inclusion (Hegotá meta). Its overlap with EIP-8070 was left as "TODO".

### 4.12 Cell-level deltas: gossipsub partial messages instead of new topics or RPCs
- *Decision:* use the gossipsub Partial Messages Extension with application-defined Group IDs and bitmaps, pull by default (EIP-8136).
- *Options considered (EIP-8136 "Alternative Designs"):*
  1. Smaller gossipsub messages (one cell per message): a 20-byte message ID per cell; IDONTWANT "would always race against the peers pushing the same cells"; a content-hash ID lacks block context; it would need a new topic.
  2. A new RPC method: "we risk only increasing network and compute load rather than reducing it".
  3. A new protocol outside gossipsub: "too big a change... Especially if we'd like to deploy this without a hard fork".
  4. RLNC coding (MedardDuffy on ethresear.ch 23017): a queueing argument that coding speeds delivery more than finer granularity does. MarcoPolo replied that the point is to send only the missing parts.
  5. Row-based reconstruction or dissemination: .just_kk (2026-07-17) proposed row-based reconstruction on supernodes; marcopolo: "I'd like to see data on how much this would help first."
- *Why:* fixes the cliff in which one missing blob forces a node to download whole columns (EIP-8136 motivation). It deploys without a fork.
- *Problems found in deployment:*
  - Nodes kept gossiping full columns through IHAVE. Prysm did not pass the partial-message `TopicOpt` on fanout/lazy joins (marcopolo 2026-04-20; fixed 2026-04-29).
  - Lighthouse forwarded full messages to peers asking for partials (danielknopik 2026-04-21).
  - Lighthouse did not publish completion when getBlobs returned everything; after the fix "network traffic dropped quite a bit" (2026-06-08).
  - **Scoring:** aarshshahoffchain (2026-04-28): "a peer that sends only one cell gets the same scoring bump for the 'MeshMessageDeliveries' and the 'FirstMessageDeliveries' components that a full message peer gets... it's easy for the mesh to be overtaken by partial message peers only."
    The EIP's rule (not scoring cell-by-cell senders higher) responds to this concern.
  - getBlobs latency is now on the critical path (see 4.13).
- *Gloas disagreement:* aarshshahoffchain (2026-06-22) argued there is no eager push in Gloas, the header is removed, the block is the only source of KZG commitments, and Prysm downscores peers that send cells before parts metadata (PR 16873).
  danielknopik: "A node can always choose to eager push" and "Lighthouse propagates any columns it receives eagerly before getBlobs returns." Fulu support was also disputed: Prysm wanted to ship after Gloas only;
  danielknopik: "Gloas is still not on the horizon... Luckily, this is backwards compatible."
- *Status:* EIP-8136 Last Call. Prysm: Fulu release with flag off by default (2026-07-09); default-on for Fulu and Gloas merged to develop (2026-09-29). Lighthouse: `unstable` 2026-04-24; default on Hoodi/Sepolia (2026-06-22);
  default on mainnet about 2026-10-19 (P2P call #10). Teku "still falling behind" (2026-09-04). barnabasbusa (2026-06-22): "I dont think any other team is seriously considering supporting partial cells pre gloas tbh."

### 4.13 How the CL reads blobs from the EL: getBlobsV3 vs hasBlobs vs getBlobsV4
- *Decision (de facto):* `hasBlobs` (presence bitmap from memory) followed by getBlobsV3 or V4 for the data. V4 replaces V3 once available.
- *History:* cskiraly (2025-04-08) on getBlobs semantics: "give me all these or an error: useful now / give me what you can of all these: useful only if we have cell-level messaging / get me all these please: useful to trigger EL fetch" and "The 'do you have it right now' should not be confused with the 'can you get it for me'."
  fradamt (2025-04-08): "on the CL the partial response is just useless" in Fusaka, since nothing fetches the rest. execution-apis PR 674, "move partial return support to mandatory engine_getBlobsV3", was closed on 2025-07-08.
- *Why hasBlobs:* getBlobsV3 measured at 100-500 ms in the gossip forwarding path (sukunrt 2026-05-12). On Sepolia/Hoodi it was "closer to 100ms rather than 30ms" (marcopolo 2026-05-06), compared with ~1 ms in Geth in-memory benchmarks
  ("benchmarks were using in memory db", .just_kk 2026-05-01). raulvk (2026-05-19): "page faults that end up hitting disk because Go KV stores return mmap'ped slices."
  jonny.derp: encoding should be ~20 ms for 72 blobs, not 117 ms. A Prysm/Lighthouse histogram bucket mismatch produced a fake "10s latency spike" (bosulmun 2026-05-27).
  aarshshahoffchain (2026-05-12): "What HasBlobs gets us is a quick way to answer 'what blobs do I have in the EL mempool' without doing a disk read (GetBlobsV3/V4 always hit the disk)."
- *Caveat:* hasBlobs and getBlobs are not atomic. P2P call #2 (2026-06-03): raulk raised "breaking the atomicity guarantee". The action was an implementer's note documenting the inconsistency and recovery path.
- *Status:* `engine_getBlobsV4` spec merged (execution-apis PR 774, 2026-05-01); `engine_hasBlobs` in Geth master (2026-05-21). Engine API spec status for hasBlobs not verified.

### 4.14 Blob capacity vs networking work
- *Debate:* whether to raise blob limits (BPOs) before networking upgrades land.
- *Positions:* trent_vanepps (2026-10-09): "prepare for latent/unrealized demand... please do not overly anchor to the current userbase".
  leobago (2025-11-17): "The real question is whether the network can handle the pressure at a sustained high bandwidth level."
  cskiraly (2025-11-17): "making sure we have the capacity when need arises requires networking changes. Until the attitude to networking improvements is 'there is anyway no demand so there will be no demand till Hegota', we are just not giving good signs."
  barnabasbusa (2026-06-22): "blob demand has been quite devastating... we are hovering at 3.9blobs/slot usage now."
  jtraglia (2026-10-09): "below 5 blobs/block on average". barnabasbusa: "we can schedule a BPO in 3 weeks approx imo."
- *2D vs 1D:* fradamt (2025-08-04): "We can first get a lot of efficiency gains by just minimizing the networking overhead (duplication factor in particular)... moving to pull-based gossip or to peer sampling. The ROI here is much higher than big architectural changes." He also said "we should most likely move to 32 field elements per cell" and that 2D is ~3x more efficient for samples only.
- *Status:* open.

### 4.15 EIP-8411 fast payload broadcast: chunk now or wait for data
- *Decision (in progress):* split the Gloas execution payload envelope into 64 Merkle-committed chunks with the root in the bid. P2P call #9 (2026-10-07) reached consensus "to proceed with minimal segmentation and batch publishing",
  "with Lighthouse client team committing to implement it even if not accepted for the H fork".
- *Arguments for:*
  - .just_kk (2026-10-01): "around ~800-900ms for ~200KB blocks... With EIP-7870 nodes... in our simulations it takes ~4 seconds to reach 95% of nodes"; "We're getting 3-4x latency decrease if we send individual chunks and can start forwarding them before we received the full message"; "make room for additional traffic that PQ will bring".
  - potuz: "Blocks are going to be in the average case under contention 2MB at 200MGas... that's 10 times the the size of blocks that are taking almost a second to propagate today"; "this is undoubtedly the EIP with the most impact on scaling, at the same time with a low complexity footprint".
    He also called it "Probably a **must have** for FOCIL includers to send fresh transactions".
  - vladimir_ea (builder): "From a builder perspective faster block propagation is critical (especially given the somewhat squeezed timeframe for execution payload dispersal in Gloas..)"; "There is zero incentive to delay propagating execution payload under Gloas".
  - barnabemonnot: "I don't think 8411 is a must-have for quick slots and moving to 10 seconds, but something like 8411 is likely on the critical path of much shorter slots."
- *Arguments against or for delay:*
  - matthewkeil (Lodestar): "it feels like a premature optimization... there is no 'partial' gossip anything that is 'minimal'. the switch from blobs to columns was a massive lift".
  - wemeetagain: "I thought the 200M limit was picked so that there would be no problem with our current broadcast method?"
  - nflaig: "we have 0 data so far that shows that payload propagation will be the bottleneck... I rather ship hegota and focil faster"; "the bottleneck has by far been execution time".
  - sky.cactus: builders will spend the saved time on building later ("If propagation is fast, they submit later in their window").
  - 0xunclebill: "if we are moving to execution proofs 'soon' is the effort to optimize payload propagation worth it?"
- *DoS:* potuz: "if you do have the block then you can validate each chunk immediately, in fact it's better than today cause you need to check a Merkle root instead of a signature."
- *Design alternatives:* cskiraly's variants were A (one topic, segmented), B (partial-message extension) and C (one topic per segment), each with or without RS coding. The first post recommended A.
  KZG commitment was rejected (critical path). Erasure coding is left as "future considerations".
- *Status:* Draft; merged into the EIPs repo (P2P call #9); not listed in the Hegotá meta EIP as of 2026-11-18.

### 4.16 Shorter slots: 6 s (EIP-7782) vs 10 s quick slots (EIP-8198)
- *Decision (proposed):* EIP-8198 (10 s, schedule infrastructure) is Considered for Inclusion for Hegotá as a non-headliner. EIP-7782 (6 s) is not in the Hegotá list.
- *Options:* 6 s headliner (EIP-7782, proposed for Glamsterdam; Magicians thread "EIP-7782: the case for 2x shorter slot times in Glamsterdam", bridged 2025-06-20); 8 s; 10 s; keeping 12 s; "quick blocks without quick slots" (potuz 2026-09-19); "Rapidblocks" (cskiraly).
- *Why 10 s:* CarlBeek (Magicians 27708, 2026-02-10): "6 second-slots is possibly too much alongside FOCIL... eight seconds may be more realistic. Even ten seconds would be a meaningful improvement."
  barnabemonnot (2026-08-11): "10s threads a good needle, where it's very very unlikely that we'd regret in the future having moved to 10s in Hegotá."
  EIP-8198: "Nobody knows the safe minimum slot duration with today's client implementations, and the bottleneck is not picking a number: it is the twelve-second assumption hardcoded across every consensus and execution client."
- *Networking arguments:*
  - Propagation budget: misilva73's analysis (Aug 2025 data) found block propagation p95 ~800 ms after relay publication, but block arrival p95 3.3 s after slot start. "suggests that the start of the slot is not being solely used for block propagation."
    Attestations for missed slots averaged 831 ms after 4 s, p95 2066 ms; per-subnet p95 averaged 3590 ms, still below the 4.5 s mark for 6 s slots.
  - Throughput is not increased: nero_eth (2026-03-27): "**shorter slots is not a scaling EIP**: reducing slot time implies to reduce the gas limit and blob count in tandem".
  - Geography: potuz (2025-07-17): "rewards suck in the southern hemisphere". barnabemonnot (2026-08-08): "get slot times to the lowest possible given physical constraints of round-the-world latencies".
  - Aggregation: barnabemonnot (2025-07-15) argued the question is whether, for each committee, "an aggregate is available that includes most of the honest attestations", not whether every node sees every attestation.
    ajsutton warned that incremental re-aggregation could make "the aggregate topic have the same traffic as the single attestation topic".
  - Proving: tersec (2026-08-06): "zk proofs are currently taking $50k (optimistically) or $100k USD hardware"; greystroke asked whether proving should limit slot reductions.
- *Ecosystem side effects (not networking):* sky.cactus (2026-08-12..13) said apps hard-code 12 s because JSON-RPC exposes no slot-time query: "Any time you change the tires of a moving bus full of children, there are risks."
  Blob retention was redefined in ms because of optimistic-rollup challenge windows: barnabemonnot (2026-09-28): "18d was chosen because smallest power of 2 (4096 epochs) that is greater than 14d."
- *Status:* specs merged 2026-09-25. Plan (jtraglia, 2026-10-08): "Toggle 8198 off (by keeping 12s slots) if fewer than 3 clients support quick slots by October 28th."
  Implementations in progress: Prysm PR 17260, Teku, Lighthouse branch, Lodestar PR 9933 (barnabemonnot 2026-10-09).

### 4.17 Slot deadlines in config, not presets
- *Decision:* deadlines became configurable (ms, then basis points: `ATTESTATION_DUE_BPS` etc.) rather than compile-time presets.
- *Why:* barnabasbusa (2025-07-29): "I really want `ATTESTATION_DUE_MS` and `AGGREGATE_DUE_MS`... set in config.yaml not in presets... otherwise testing is gonna be very difficult"; potuz: "preset is by definition a compilation time constant".
  dankrad.eth: "the times don't really scale proportionally".
- *Status:* basis points adopted. EIP-8198 pins them to the fork. barnabasbusa (2026-09-28): "we went from seconds_per_slot to slot_duration_ms and now slot_duration_schedule".

### 4.18 Delayed execution (EIP-7886), networking aspect only
- *Debate (2025-04/05):* how to avoid "free DA" when execution is deferred. fradamt preferred reverting the payload when `gas_used` is wrong ("it forces the block proposer to pay for it by missing the payload").
  A later variant uses BALs with post-values to get an optimistic post-state for FOCIL checks. nero_eth (2025-05-20): with a block "propagated at second 2 in the slot, they'd only have 2 more seconds to execute"; "39% of the time is spent on the post state root calculation".
- *Status:* channel archived 2025-12-02. ePBS (EIP-7732) took the slot-restructuring role in Glamsterdam. EIP-7862 (Delayed State Root) was declined for Hegotá.

### 4.19 CHAMP: protect useful peers without a single score
- *Decision:* keep random churn, but exempt the top slice in each quality dimension, anchored to on-chain inclusion and finalization.
- *Options:* a single scalar score (gossipsub-style, EigenTrust). Rejected because "You have to pick the weights" and it "can overlook peers that are excellent along one axis".
- *Status:* shipped in Geth v1.17.5. Its open questions (10% slice, EMA constants, effect on graph randomness) are listed in the post.

---

## 5. Numbers worth quoting

| Number | Context | Source, date |
|---|---|---|
| ~530 GiB (95 GiB snappy) per sync | Bloom data saved by eth/69 | EIP-7642 |
| ~83M gas | Block gas limit at which `Receipts` can exceed 10 MiB | EIP-7975 |
| 2 MiB | Max log data of one tx under EIP-7825 (16,777,216/8) | EIP-7975 |
| 212.13 KB avg / 534.66 KB max | Receipts RLP per mainnet block (100 blocks); 693 B per receipt | __flcl, `el-networking.md` 2026-02-12 |
| 470 KB | One receipt of a 10M-gas airdrop tx; ~240 MGas of such txs needed to hit limits | same |
| ~70 KiB | Average BAL size | EIP-8159 |
| 3533 epochs (~16 days) | BAL retention (WSP); proposal to raise to 14299 epochs | `el-networking.md` 2026-03-09; `block-access-lists.md` 2026-09-30 |
| 128 blocks | Geth diff layers; pivot HEAD-64 | garyrong, `el-networking.md` 2026-03-12 |
| 43.8 GB / 10h50m vs 20.44 GB / 2h6m | Fast sync vs snap sync at block ~11.2M | snap v2 post (quoting devp2p snap.md) |
| ~4-5x | EL vs CL average download on Fusaka devnet 5 (22/33 and 48/72 blobs) | EIP-8070 Fig. 1 |
| 0.15 + 0.85/8 ≈ 0.25 | Sparse blobpool bandwidth vs full blobpool | EIP-8070 |
| 98.6% / 0.03% | P(≥3 of 50 peers are providers) / P(no provider) at p = 0.15 | EIP-8070 |
| ~12 KiB | Overhead of one sampling-noise column per request | EIP-8070 |
| 1:55 (h:mm, per the screenshot) | discv5-only peer ramp-up on Hoodi | cskiraly 2026-01-06 |
| 10x less data | DataColumnSidecar bytes with partial messages, 2-supernode kurtosis | ethresear.ch 23017 (2025-09-03) |
| 3 MiB/s to 2 MiB/s | Total bandwidth of Australian Lighthouse nodes after partial messages; "removing the 200ms Australia penalty" | danielknopik 2026-07-09 |
| 2.5 to 2 MiB/s; 1.3 to 1.15 s | Lighthouse bandwidth and DA latency on Hoodi (AI summary) | P2P call #3, 2026-07-01 |
| ~150 of ~2000 | Hoodi nodes with partial messages enabled | .just_kk 2026-07-09 |
| 100-500 ms | getBlobsV3 latency seen by CLs | sukunrt 2026-05-12 |
| ~30 ms (local, 20 blobs) vs ~100 ms (Sepolia/Hoodi) | getBlobsV3 | .just_kk, marcopolo 2026-05-06 |
| ~600 ms single thread / 56 ms on 16 threads | Verify 64 blobs' cell proofs; 16 ms for 1 blob | jtraglia, `peerdas-testing.md` 2025-02-08 |
| 3.9 blobs/slot; <5 blobs/block | Mainnet blob usage | barnabasbusa 2026-06-22; jtraglia 2026-10-09 |
| 104-348 ms p50; 0.9 ms/KB p50, 3.7 ms/KB p99 | Pure gossip dispersion of CL blocks by post-snappy size | ethPandaOps "Block Size vs. Propagation", data 2026-04-25..05-02 |
| ~800-900 ms for ~200 KB | Block propagation quoted for 8411 | .just_kk 2026-10-01 |
| ~4 s to 95% of nodes | Simulated whole-payload propagation with EIP-7870 nodes, 300-500 KB payloads | .just_kk 2026-10-01 |
| ~2 MB | Average payload at 200 MGas under contention | potuz 2026-10-01 |
| 5 s to <1 s (p50); 6 s to ~1 s (tail) | 1 MiB payload, home builder, whole message vs segmented "tier 1"; 4.6 vs 1.5 payload copies per node | ethresear.ch 26025 (2026-09-17) |
| 30-180 ms | Block validation time on Ethrex | vladimir_ea 2026-10-01 |
| p95 ~800 ms / 3.3 s | Block propagation after relay / arrival after slot start | misilva73, ethresear.ch 23016 |
| 831 ms avg, 2066 ms p95 | Attestation propagation (missed slots) | same |
| 50/15, 50/25, 100/50 Mbps | EIP-7870 bandwidth (down/up): full node / attester / local builder | EIP-7870 |
| ~22.8 h vs ~27.3 h | 4788/2935 buffer lookback and subnet rotation at 10 s vs 12 s | EIP-8198 |
| 1572864000 ms (~18.2 d) | `MIN_BLOB_DATA_RETENTION_MS` | EIP-8198 |
| 0 of 92 | Fragmented GetCells batches observed (motivating eth/73) | EIP-8408 |

---

## 6. Open questions and live debates (as of 2026-11-18)

1. **Sparse blobpool in Glamsterdam or later, and the Engine API shape.** It is unresolved whether `custodyColumns` belongs in FCUv4 (potuz) or in a separate call. EIP-8070 is in Last Call
   (deadline 2026-11-01) but listed only under "Networking EIPs". CL support for getBlobsV4 is thin. The RBF interaction and threat model are open (EIP "Open points").
   There is also a request-id wire-format split: reth uses the EIP-2481 nested shape; Geth, Nethermind and Besu use the flat devp2p shape (Magicians #4, 2026-11-05).
2. **Whether eth/73 is needed.** The authors themselves say measurements are required.
3. **Mempool announcement metadata** (EIP-8077, CFI for Hegotá): overhead vs scheduling benefit; how frame transactions (EIP-8141/8250) change nonce semantics.
4. **discv4 shutdown date.** Defaults are converging (2026-10-07), but Besu's mainnet default still includes v4 and some Hive discv5 tests still fail. deme1744 wants client commitments before any client turns v4 off.
   The ENR `snap` key semantics were raised on P2P call #10 (devp2p issue 286, EIPs PR 12493).
5. **EIP-8411 in Hegotá or I\*.** Proponents (potuz, kamilsa/.just_kk, cskiraly, vladimir_ea, barnabemonnot) vs those asking for mainnet data (matthewkeil, nflaig, wemeetagain).
6. **Quick slots target.** 10 s placeholder; fallback to 12 s if fewer than 3 clients are ready by 2026-10-28. App tooling cannot query slot time over JSON-RPC.
7. **Partial-message scoring and Gloas eager-push semantics** (Prysm vs Lighthouse); Teku and Lodestar support.
8. **Blob limit increases vs networking readiness** (trent_vanepps vs barnabasbusa/leobago; cskiraly).
9. **BAL retention window** (3533 vs 14299 epochs), and whether orphaned-block BALs are kept (needed for snap/2 reorg recovery).
10. **Future of the EL transport.** No RLPx replacement, EL QUIC or PQ handshake was proposed in these channels. ethp2p (see 4.6 note and section 7) is described as a QUIC-native stack with "EL coordination".
    raulkr (`post-quantum.md` 2025-10-24) called the minp2p and ethp2p efforts "lean-specific". Raúl's call #8 design targets Prysm, not ELs.

---

## 7. Terms

- **Announcement / pull (eth):** `NewPooledTransactionHashes` advertises hash, type and size (plus cell mask in eth/72). The receiver pulls with `GetPooledTransactions`. Blob txs are never pushed whole (EIP-4844 rule).
- **Nonce gap:** a pending tx whose nonce is above the sender's next expected nonce; it cannot be included until the gap is filled.
- **RBF (replace-by-fee):** resubmitting a tx with the same nonce and higher fees.
- **Blobpool:** the EL sub-pool holding type-3 (blob) transactions with their sidecars.
- **Sidecar / network wrapper:** blobs, commitments and proofs that travel with a type-3 tx but are not part of the signed body. Since Fusaka (EIP-7594) the wrapper carries cell proofs (`wrapper_version`).
- **Cell:** 2 KiB unit of an erasure-extended blob (128 cells per blob, 64 needed for reconstruction).
- **Column:** the cells at one index across all blobs of a block (PeerDAS `DataColumnSidecar`). In eth/72 a cell index refers to that cell in every blob of one tx.
- **Custody columns / custody set:** the column indices a CL node must store and serve (minimum 8 for full nodes, `SAMPLES_PER_SLOT = 8`). Supernodes custody all.
- **Provider / sampler (sparse blobpool):** a node that fetched the full blob (p = 0.15) / a node that fetched only its custody cells.
- **Sampling noise (`C_extra`):** an extra random column requested from providers, to catch nodes that pretend to be providers.
- **Cell mask:** a 128-bit (`B_16`) bitmap of cell indices.
- **getBlobs V1/V2/V3/V4:** Engine API methods for the CL to read blob data from the EL blobpool. V2 is all-or-nothing (Fusaka); V3 allows partial per-blob responses; V4 returns selected cells only. **hasBlobs** returns presence only.
- **FCUv4 `custodyColumns`:** a proposed `engine_forkchoiceUpdatedV4` parameter that tells the EL the CL's custody set.
- **Partial Messages Extension:** a gossipsub extension in which messages are identified by an application Group ID and exchanged as parts described by bitmaps (partial IHAVE/IWANT, "partsMetadata").
- **Cell-level deltas:** EIP-8136, the use of partial messages for PeerDAS columns.
- **Group ID:** the partial-message identifier; block root in Fulu, `{beacon_block_root, slot}` in Gloas.
- **Eager push:** sending data before it is requested.
- **IDONTWANT:** gossipsub v1.2 message that suppresses duplicates of large messages.
- **BAL (block-level access list):** EIP-7928 per-block record of accessed state and post-values. Used for parallel execution and, via eth/71 and snap/2, for sync.
- **Trie healing:** snap/1 phase that iteratively fetches changed trie nodes with `GetTrieNodes`. Replaced in snap/2 by applying BALs.
- **Pivot block:** the block whose state snap sync downloads (typically HEAD-64).
- **WSP:** weak subjectivity period (~3533 epochs at plateau).
- **discv4 / discv5:** UDP node discovery protocols. discv5 uses ENRs, topic/service discovery and encrypted sessions. **enode** is the discv4-era URL form; **ENR** is the signed node record.
- **DNS discovery (EIP-1459):** signed node lists published in DNS TXT records.
- **Induced churn / peer dropper:** periodic random disconnection of peers (Geth PR 31476).
- **CHAMP:** Geth's chain-anchored multi-dimensional peer protection.
- **BPO:** Blob Parameter Only fork; changes only blob target and max (EIP-7892).
- **SFI/CFI/PFI/DFI:** Scheduled / Considered / Proposed / Declined for Inclusion (EIP-7723).
- **Segmentation / chunking (8411):** splitting a payload into independently verifiable pieces so they pipeline hop by hop.
- **Store-and-forward delay:** each hop must receive a whole message before forwarding it.
- **Batch publishing:** the publisher sends the first copy of every piece, each to a different peer, before any second copy.
- **Disciplined pulls:** at most k requests per id, with move-on (200 ms) and park (400 ms, 30 s) timeouts (cskiraly 26025).
- **PTC:** Payload Timeliness Committee in ePBS (EIP-7732), which votes on whether the payload arrived on time.
- **Quick slots:** EIP-8198, 10 s slots plus the `SLOT_DURATION_SCHEDULE` infrastructure.
- **Basis points (deadlines):** intra-slot deadlines expressed as 1/10,000 of the slot duration.
- **ethp2p:** "a next-generation p2p networking stack purpose-built for Ethereum" (raulk). Its layers are QUIC transport, peering, erasure-coded broadcast, privacy and control (`raw/.../ethp2p-readme.md`).
- **Free DA (delayed execution):** data posted in a block whose execution later fails, so nobody pays for it.

---

## 8. Sources

### Specs and EIPs (saved in `sources/raw/discord-el-networking/`)
- `eip-7642.md`: EIP-7642 eth/69, van der Wijden, Lange, Bitar, 2024-02-29, Final. Status/BlockRangeUpdate/receipt changes.
- `eip-7542.md`: EIP-7542 eth/70 available-blocks-extended, Withdrawn. The predecessor idea.
- `eip-7975.md`: EIP-7975 eth/70 Partial Block Receipt Lists, Lange, Brouwer, Rebuffo, 2025-06-16, Last Call. Pagination and sanity checks.
- `eip-8159.md`: EIP-8159 eth/71 BAL exchange, Wahrstätter, 2026-02-12, Last Call. Messages 0x12/0x13, BAL RLP.
- `eip-8189.md`: EIP-8189 snap/2, Wahrstätter and Rong, 2026-03-06, Last Call. BAL-based healing algorithm and reorg handling.
- `eip-8070.md`: EIP-8070 eth/72 Sparse Blobpool, Kripalani, Mun, D'Amato, Kiraly, Lange, Ioannou, Stokes, Salakhiev, 2025-10-29, Last Call. Full mechanism, parameters, reliability tables, threat model.
- `eip-8408.md`: EIP-8408 eth/73 Indexed Cell Requests, Bhattacharjee, 2026-09-01, Draft.
- `eip-8077.md`: EIP-8077 announce transactions with nonce, Kiraly, 2025-11-07, Draft.
- `eip-8094.md`: EIP-8094 eth/vhash Blob-Aware Mempool, Kiraly, 2025-11-29, Draft. Option analysis for RBF.
- `eip-8136.md`: EIP-8136 Cell-Level Deltas, Last Call. Alternatives and security notes.
- `eip-8411.md`: EIP-8411 Fast Execution Payload Broadcast, 2026-09-05, Draft. Chunk format and gossip rules.
- `eip-7782.md`: EIP-7782 Reduce Block Latency (6 s), Draft.
- `eip-8198.md`: EIP-8198 Quick Slots, Draft. Phased approach, networking rescaling rules.
- `eip-7870.md`: EIP-7870 Hardware and Bandwidth Recommendations, Living.
- `eip-7773-glamsterdam-meta.md`, `eip-8081-hegota-meta.md`: fork meta EIPs. Inclusion status of networking EIPs.
- `devp2p-caps-eth.md`: devp2p `caps/eth.md` at master (current version eth/72). Authoritative wire formats, blob/cell exchange section, change log.
- `devp2p-caps-snap.md`: devp2p `caps/snap.md` at master.
- execution-apis PR 774 `engine_getBlobsV4` (merged 2026-05-01): https://github.com/ethereum/execution-apis/pull/774.
- consensus-specs Gloas partial columns: https://github.com/ethereum/consensus-specs/blob/master/specs/gloas/partial-columns/p2p-interface.md (not saved).

### Repositories and PRs
- go-ethereum PR 34047 "core, eth: implement sparse blobpool" (merged 2026-07-15); PR 34859 `engine_hasBlobs` (merged 2026-05-21); PR 34702 CHAMP inclusion protection (v1.17.5).
- devp2p PRs 263 (eth/72), 264 (eth/71), 269 (snap/2), 270 (discv5 topic discovery), 275 (GetCells soft limits), 291 (blob-major Cells).
- `ethp2p-readme.md`: README of github.com/ethp2p/ethp2p (created 2026-03-29). The QUIC-native stack design.
- Lighthouse PR 9438 (getBlobsV4), Prysm PRs 17051 (FCUv4/getBlobsV4), 16774 (hasBlobs), 17065 (Gloas partial columns), 16873 (downscore early cells), 17260 (EIP-8198).

### Forum posts
- `ethresearch-partial-messages-cell-dissemination-23017.md`: MarcoPolo, 2025-09-03. Design, example flows, 10x devnet result, RLNC debate.
- `ethresearch-snap-v2-24333.md`: nero_eth, snap v2 rationale (Discord announcement 2026-03-10).
- `ethresearch-champ-26074.md`: cskiraly, 2026-09-24. CHAMP peer protection.
- `ethresearch-eip8411-segmented-diffusion-26025.md`: cskiraly, 2026-09-17. Variants A/B/C, tiers, disciplined pulls, withholding results.
- `ethresearch-eip8411-shadow-sim-26070.md`: cskiraly, 2026-09-23. Shadow/QUIC/TCP cross-check.
- `ethresearch-sharded-blob-mempools-22537.md`: leobago, 2025-06-04. Alternative sharded-mempool design.
- `ethresearch-attestation-timings-6s-23016.md`: misilva73, 2025-09-03. Block and attestation timing data for 6 s slots.
- `magicians-eip8070-26023.md`: EIP-8070 discussion, including the 2026-11-05 GetCells request-id split.
- `magicians-quick-slots-27708.md`: CarlBeek, 2026-02-10, "The case for quick slots in Hegota".
- Not saved: "Wen fast payload broadcast?" https://ethresear.ch/t/25913 ; RowDAS https://ethresear.ch/t/25897 ; SPREAD https://ethresear.ch/t/25343.

### HackMD / notes
- `hackmd-bosulmun-sparse-blobpool.md`: Geth statement on EIP-8070, about 2026-03-30. Prototype design, heuristics, rollout questions.
- `hackmd-sparse-blobpool-attack.md`: "Sparse blobpool adversarial peers". Blobpool-poisoning scenario.
- `hackmd-bosulmun-partial-tx-limits.md`: limits for partial-blob accounts (saved, skimmed only).
- `notes-el-discovery-v5-tracker.md`: cskiraly's EL discv5 tracker (fetched 2026-11-18).
- P2P call notes (cell-level deltas WG): https://hackmd.io/BcJbP0D2TYue15rho9bvfA ; scoring Q&A https://hackmd.io/gXPFY4lmQ_OXmjvs37O9eg (not saved).

### Data and blog posts
- `ethpandaops-block-size-vs-propagation.txt`: ethPandaOps investigation (Sam Calder-Mason, 2026-05-06). Block size vs gossip dispersion on mainnet.
- ethPandaOps Fusaka bandwidth estimation: https://ethpandaops.io/posts/fusaka-bandwidth-estimation/ (linked in `node-requirements.md` 2025-10-10, not saved).
- ethlabs "quick slots ecosystem": https://ethlabs.org/writings/quick-slots-ecosystem.html (not saved).

### Call notes
- `pm-p2p-call-<issue>.md`: agendas of P2P Networking calls #1-#11 (ethereum/pm issues 2051, 2099, 2129, 2161, 2175, 2189, 2203, 2214, 2262, 2274, 2302).
- `magicians-p2p-call-<n>-<topic>.md`: AI-generated summaries for calls #1-#10. Names and terms are often mis-transcribed ("Hudi" = Hoodi, "sparse blog posts" = sparse blobpools, "GLOAS/Gloss" = Gloas, "Lodas/ZODAS" = RowDAS).
- Forkcast / EIPsInsight call #9: https://forkcast.org/calls/p2p/009/?summary=notes , https://eipsinsight.com/calls/p2p/009 (linked in `P2P_networking__9_...md`, not fetched).
- ACDT summaries (AI, marioevz) in `allcoredevs/2026.md` 2026-07-20, 07-27, 08-03.

### P2P Networking calls: agendas and outcomes (from the pm issues and Magicians summaries)
| # | Date | Agenda | Outcomes (summary) |
|---|---|---|---|
| 1 | 2026-05-20 | Cell-level deltas; sparse blobpool; ethp2p | getBlobs latency "critical... before mainnet"; specify bitmap bit ordering in Engine API/EIP; partial columns on by default on Hoodi, off on mainnet; discv5 follow-ups (Besu parallel stacks, Nethermind mainnet); attestation batching at source (raulk) |
| 2 | 2026-06-03 | Client updates; cell-level deltas; sparse blobpool and blob devnet readiness; PQ devnet simulations | Create `#sparse-blobpool`; hasBlobs/getBlobs non-atomicity note; caching for V3 under sparse mode; Lighthouse disables mplex by default; Teku QUIC work "stale" |
| 3 | 2026-07-01 | Client updates; sparse blobpool readiness (Prysm PR 17051) | Partial columns improve bandwidth and latency; sparse blobpool on devnet 6 has bugs; plan ethshadow 500-node test; Teku QUIC fixes in production |
| 4 | 2026-07-15 | Client updates; SPREAD (anonymous gossipsub) | Lighthouse traffic halved; Geth sparse-blobpool PRs merged; Nethermind adds fork hash to discv4/v5 |
| 5 | 2026-07-29 | Attestation bundling EIP (Sukun); networking simulator (Anton); Chainscope (Csaba) | Topic streams extension (Marco); gVM simulator up to 8,000 nodes; Chainscope maps >200k node IDs |
| 6 | 2026-08-12 | Client updates; Waggle protocol | Waggle: pubsub with first-class partial messages and QUIC stream priorities; payload segmentation with Merkle commitments (PQ-friendly) |
| 7 | 2026-08-26 | Liveness of DOG and gossipsub under attack | No summary available |
| 8 | 2026-09-09 | RowDAS; fast payload broadcast; EIP-8411; ethp2p | 8411 to specify chunk handling before the beacon block arrives; raulk's design of one QUIC endpoint shared by ethp2p and libp2p in Prysm |
| 9 | 2026-10-07 | Gloas Sepolia bandwidth; service discovery (fjl); decoupled consensus simulations; 8411 | Consensus on minimal segmentation and batch publishing; Lighthouse to implement 8411 regardless; Lodestar duplicate-payload issue |
| 10 | 2026-10-21 | Informed diffusion; decoupled consensus; EIP-8334; ENR "snap" entry | Lighthouse partials default on mainnet; ENR snap key to be raised with EL devs; CCAST broadcast protocol (Csaba) |
| 11 | 2026-11-18 | (agenda empty when fetched) | n/a |

### Discord (transcript file, date, handle)
- `el-networking.md`: cskiraly, .fjl, fab_10, tersec, deme1744, __flcl, jochembrouwer, nero_eth, garyrong, rjected, yorickdowne (2025-10-06..2026-10-07).
- `sparse-blobpool.md`: bosulmun, .just_kk, edgl_dev, tersec, barnabasbusa, fab_10, spencer_tb (2026-06-03..09-28).
- `cell-level-deltas.md`: marcopolo__, danielknopik, aarshshahoffchain, sukunrt, barnabasbusa, jtraglia, raulvk, .just_kk (2026-04-16..09-29).
- `8411-fast-payloads.md`: .just_kk, matthewkeil, potuz, vladimir_ea, nflaig, sky.cactus, barnabemonnot (2026-10-01..08).
- `shorter-slot-times.md`, `8198-quick-slots.md`: barnabemonnot, potuz, barnabasbusa, jtraglia, sky.cactus, misilva73, nflaig.
- `block-access-lists.md` (2025-11-17..2026-10-02), `execution-dev/2025.md`, `execution-dev/2026.md`, `allcoredevs/2025.md`, `allcoredevs/2026.md`, `peerdas-testing.md` (2025-02..04), `data-availability-sampling.md` (2025-03..2026-10), `delayed-execution.md`, `node-requirements.md`.

---

## 9. Not verified / conflicts

1. **EIP-8070 vs the devp2p spec.**
   - The EIP's provider fetches with an "all-ones `cell_mask`"; the devp2p spec says "setting more than half of the total cell indices to 1".
   - The EIP fixes p = 0.15; devp2p makes `MIN_P = 0.15` a minimum, with p a "local parameter".
   - The EIP's `C_extra` sampling noise is absent from the devp2p text.
   - Field naming: `cell_mask` (EIP) vs `cells` (devp2p).
   - The EIP's GetCells/Cells schemas lack `request_id`; devp2p has it. The Magicians post of 2026-11-05 reports that implementations disagree on layout (reth nested; Geth, Nethermind, Besu flat).
   Per the guide's rule the spec (devp2p) is taken as authoritative for wire format, but the EIP defines the behaviour. This conflict is unresolved.
2. **"8 out of 64 cells" vs "8 out of 128 cells".** The EIP abstract says validators download "as little as 1/8 of the data (8 out of 64 cells)"; the Magicians thread says "(8 out of 128 cells)" for full nodes.
   An extended blob has 128 cells, so 8 columns is 1/16 of the extended data but 1/8 of the original data. The formula 0.85/8 uses 1/8.
3. **eth/71 inclusion status.** nero_eth says it was "SFI'd" (2026-05-12), yet the Glamsterdam meta EIP lists EIP-8159 under "Other EIPs / Networking EIPs", not "Scheduled for Inclusion". Networking EIPs may simply be tracked separately; not confirmed.
4. **EIP-8070 fork status.** "CFI*" (2025-12-04) and "pending ACDC confirmation" (2025-12-18). Later it is "optional" on devnet 7 and its Engine API was "proposed for devnet 8". No SFI decision was found. The forkcast page was not fetched.
5. **"QUIC confirmed enabled on devnet 7"** (ACDT 2026-07-20) comes from an AI-generated summary and almost certainly refers to CL libp2p QUIC, not the EL. barnabasbusa (2026-08-03) said another summary wrongly attributed discv5 remarks to him, so these summaries are unreliable.
6. **P2P call summaries are AI-generated** and contain transcription errors (see section 8). Figures from them (for example 2.5 to 2 MiB/s, 1.3 to 1.15 s; the gVM simulator at 8,000 nodes / 500 GB RAM) need the recordings to confirm.
7. **EIP-8136 `created: 2025-01-23`** predates the September 2025 ethresear.ch post and the April 2026 channel. Possibly a typo in the EIP header; not checked against EIPs git history.
8. **Snap v2 post date.** Discord announces it 2026-03-10; the fetched raw topic shows 2026-04-12 for post #1 (possibly edited or reposted).
9. **EIP-8411 status.** The P2P call #9 summary says it "has been merged into the EIP repository" (true: the file exists, Draft). It is not in the Hegotá meta EIP. Whether it was formally proposed (PFI) was not verified.
10. **Lighthouse mainnet default for partial messages:** the date (~2026-10-19) is inferred from the call #10 summary ("on Monday"); not checked against Lighthouse release notes.
11. **ethPandaOps "~4 seconds to reach 95% of nodes"** for 300-500 KB payloads with EIP-7870 nodes is .just_kk's simulation claim; the simulation itself was not located.
12. **The barnabasbusa / trent_vanepps exchange quoted in `data-availability-sampling.md`** ("we can schedule a BPO in 3 weeks approx imo") appears twice in the transcript, under 2025-11-17 and 2026-10-09. This looks like a transcript-merge artifact; the 2026-10-09 placement fits the surrounding messages. Treat the date as uncertain.
13. **Absence claims:** "no RLPx replacement / EL QUIC / PQ handshake discussion" rests on keyword greps (`rlpx`, `quic`, `ethp2p`, `ml-kem`, `kyber`, `pq handshake`) over the assigned channels and a whole-archive `rlpx`/`ethp2p` grep. A discussion using other words could have been missed.

=== GHSA-6r9q-wjp4-34gh Pre-STATUS RLPx connections are excluded from --max-peers accounting, letting a peer hold unbounded connections via distinct node identities | published 2026-10-02T02:23:09Z
Besu enforces --max-peers using EthPeers.peerCount(), which counts only peers that have completed the eth STATUS handshake. Connections that have completed the devp2p HELLO but not yet sent eth STATUS live in a separate incompleteConnections cache with a 20-second expiry and are not counted by peerCount(), the remote-connection-fraction limits, or the net_peerCount gauge. A peer that completes HELLO but never replies with STATUS stays pinned in incompleteConnections, holding an open socket/file-descriptor while remaining invisible to --max-peers; on cache eviction the removal listener does not close a lone pre-STATUS connection, so the socket can be leaked outright. A single peer using distinct node identities per connection can therefore hold far more connections than --max-peers permits, consuming file descriptors and heap unbounded. This is CertiK finding HYB-06 (Medium). Not yet fixed as of Besu 26.7.1.


Independently reported a second time via the Ethereum Foundation bug bounty program; that duplicate report is credited here rather than tracked as a separate advisory.

## Patches and references

Fixed in Besu 26.8.0.

- Patch commit on `main`: https://github.com/besu-eth/besu/commit/e540ae239495
- Pull request: https://github.com/besu-eth/besu/pull/11096


=== GHSA-j2j5-x2rr-cv75 A single devp2p peer can drive unbounded block-fetch work via repeated NEW_BLOCK_HASHES/NEW_BLOCK announcements for the same block number | published 2026-08-14T10:05:53Z
A peer that completes the eth/68 handshake could drive uncontrolled scheduled block-fetch work (memory and threads) over the default devp2p surface, with no JSON-RPC/WebSocket required, by sending many different hashes for the same block number. This is CertiK finding HYB-01 (Major, NEW_BLOCK_HASHES fan-out) and HYB-04 (Medium, NEW_BLOCK unknown-parent retrieval). Fixed by tracking requested blocks in a SortedMap keyed by block number, so a second announcement for an already-requested number is accepted only from a strictly-better-reputation peer, bounding outstanding work to roughly (connected peers x propagation range). Fixed in Besu 26.7.1 by commit d8033caea93d96165f5aa9699123b99eebc09033 (besu-eth/besu PR #10892). 


=== GHSA-rw6m-h55m-hggm Besu's transaction pool has no per-transaction encoded-size cap, causing peer clients to penalize or disconnect nodes that relay oversized transactions | published 2026-10-02T02:37:04Z
Besu's transaction-pool admission path enforces no maximum RLP-encoded size for a pooled
transaction, while geth, reth, erigon, and nethermind all reject transactions above a
128 KiB encoded-size cap at admission. A transaction can be crafted with a large
`calldata` payload that stays under Besu's gas-limit, EIP-7623, and EIP-7825 checks but
exceeds 128 KiB once RLP-encoded. Besu's `MainnetTransactionValidator` accepts such a
transaction into its pool and gossips it to peers.

Reth and erigon both treat receipt of an oversized transaction as a protocol violation by
the relaying peer. Reth records a bad-import strike per delivery and bans the relaying
peer for 12 hours once its reputation threshold is crossed; erigon disconnects the
relaying peer on first delivery and re-kicks it on reconnection while the oversized
transaction keeps circulating through the network. A remote, unauthenticated party can
inject a handful of oversized-but-otherwise-valid transactions into any Besu node's RPC
or p2p interface and cause that node to lose connectivity to all of its reth and erigon
peers, degrading its view of the network and its ability to promptly receive blocks and
transactions from those clients.

## Patches and references

Fixed in Besu 26.8.1.

- Patch commit on `main`: https://github.com/besu-eth/besu/commit/21f794ca848b7cfa1a8efab709a29e07e96ce264
- Pull request: https://github.com/besu-eth/besu/pull/11214


=== GHSA-mp5j-q856-vvx7 Malformed peer receipts poison Besu's synced receipt store and break historical transaction/event queries | published 2026-11-18T05:22:33Z
### Summary
When Besu downloads receipts from a peer during sync, it checks them against the block header's receipts root. For a compacted receipt (eth/69, or a receipt sent without its bloom), the root is computed over a re-encoding of the fields Besu parses, but Besu stored the original bytes the peer sent. The eth/69 and compacted legacy decoders did not close the receipt list, and the compacted typed decoder did not check for bytes after it, so data appended to a receipt was not covered by the root check and still reached storage.

### Impact
A malicious peer serving receipts to a syncing Besu node can make that node's receipts for the affected blocks unreadable. Besu's storage decoder rejects the extra data, so `eth_getTransactionReceipt`, `eth_getBlockReceipts` and `eth_getLogs` fail for those blocks. The damage persists across restarts.

A single extra field on a compacted legacy receipt is read by the storage decoder as a revert reason, so the node serves a peer-chosen revert reason over RPC.

Block hashes, state and consensus are not affected. Only the node that downloaded the receipts from the malicious peer is affected.

### Affected configurations
Nodes that download historical receipts from peers, for example during snap or checkpoint sync.

### Patches
Besu now rejects a compacted receipt with trailing data as malformed, and stores a compacted receipt as an encoding of the same fields the receipts root is computed over, rather than the bytes the peer sent.

### Workarounds
None. A node whose receipts were affected can recover them by resyncing.

## Patches and references

Fixed in Besu 26.11.0.

- Patch commit on `main`: https://github.com/besu-eth/besu/commit/d266aa87139fe226b17fe9f579e2b19e2ca1ed59
- Release: https://github.com/besu-eth/besu/releases/tag/26.11.0



=== GHSA-pcv4-pxhv-99m7 Besu nodes with the snap server enabled schedule an unbounded native thread per inbound snap/1 GET request, letting a single peer exhaust thread capacity | published 2026-10-02T02:21:56Z
A Besu node with the snap server enabled (--snapsync-server-enabled=true) schedules an independent service task — and thus a native thread — for every inbound snap/1 GET request (GET_ACCOUNT_RANGE, GET_STORAGE_RANGE, GET_BYTECODES, GET_TRIE_NODES), with no per-peer, per-message, or global cap on the number of concurrently scheduled tasks. SnapProtocolManager.processMessage forwards every request to EthScheduler's services executor, an unbounded cached thread pool, so a new native thread is created whenever no idle thread can immediately accept the task. Per-task work caps inside SnapServer bound the cost of each individual task but do not bound how many run concurrently. The exhausted resource is off-heap native thread stacks, the same class of defect as the NEW_BLOCK_HASHES fan-out, reached over the snap sub-protocol rather than eth. This is CertiK finding HYB-05 (Medium). Not yet fixed as of Besu 26.7.1.

## Patches and references

Fixed in Besu 26.8.0.

- Patch commit on `main`: https://github.com/besu-eth/besu/commit/683880baa609
- Pull request: https://github.com/besu-eth/besu/pull/11101


=== GHSA-hmg2-5mmq-gv7c EIP-7825 per-block transaction gas cap compared as signed long — gas=2^63 transactions bypass pool validation and gossip to peers | published 2026-09-26T14:17:32Z
## Summary

Besu's implementation of EIP-7825 (per-block transaction gas cap) compares the transaction `gas` field to the block gas cap using a signed Java `long` comparison. A transaction declaring `gas = 9223372036854775808` (2^63) is represented as `Long.MIN_VALUE` (−9,223,372,036,854,775,808) in Java's signed arithmetic, which is less than any positive cap value — so the check passes.

## Impact

Such a transaction is accepted by Besu's transaction pool and gossiped to peers. Peers implementing the EIP-7825 gas cap check correctly will reject the transaction and may disconnect from the Besu node that relayed it, potentially isolating the Besu node from the network.

## Affected Versions

Besu versions implementing EIP-7825 (Amsterdam hardfork).

## Workaround

None known. Upgrade to a fixed release when available.

## Credits

Reported via the Ethereum bug bounty program.

## Patches and references

Fixed in Besu 26.8.1.

- Patch commit on `main`: https://github.com/besu-eth/besu/commit/54125c4805864aaa0c38045f1d2f6c9f9efdf298
- Pull request: https://github.com/besu-eth/besu/pull/11214



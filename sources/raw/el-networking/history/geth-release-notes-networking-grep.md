# go-ethereum release notes: lines mentioning networking/sync (grep of all GitHub release bodies, fetched 2026-11-18 via gh api repos/ethereum/go-ethereum/releases)
Each line belongs to the release header above it. Source: https://github.com/ethereum/go-ethereum/releases/tag/<tag>

### v1.17.10 2026-10-23
Snap sync now switches to snap/2 automatically once Amsterdam is active. Use `--snap.v2=false` or `--snap.v2=true` to force a protocol.
- Use snap/2 automatically once Amsterdam is active (#35989)
For a full rundown of the changes please consult the Geth [1.17.10](https://github.com/ethereum/go-ethereum/milestone/207?closed=1) release milestone.
### v1.17.9 2026-10-21
This release enables the Amsterdam fork 🦩 on the Hoodi testnet at block timestamp **1793036568 (Mon, 26 Oct 2026 17:42:48 UTC)**.
- Fixed snap/2 restart issue by checking for pivot block reorg in the header chain (#35930, #35982)
For a full rundown of the changes please consult the Geth [1.17.9](https://github.com/ethereum/go-ethereum/milestone/206?closed=1) release milestone.
### v1.17.8 2026-10-08
- A correctness issue in the EIP-8070 Sparse Blobpool (Amsterdam fork) implementation is fixed (#35860)
- The dial scheduler now handles IPv4 <> IPv6 transitions for DNS-resolved static nodes (#35880)
For a full rundown of the changes please consult the Geth [1.17.8](https://github.com/ethereum/go-ethereum/milestone/205?closed=1) release milestone.
### v1.17.7 2026-09-30
Users can now also choose their own history pruning point with `--history.chain <block number>:<block hash>`. It works both for pruning an existing node with `geth prune-history` and for snap sync, which then skips downloading the chain history before that block.
- Keep the snap sync v2 pivot moving by applying block-level access lists after the state sync (#35749)
- Restore the txpool empty-state fallback during snap sync, fixing the regression introduced in v1.17.3 (#35582)
- Allow restarting an interrupted snap sync when a history cutoff is configured (#35837, #35844)
For a full rundown of the changes please consult the Geth [1.17.7](https://github.com/ethereum/go-ethereum/milestone/204?closed=1) release milestone.
### v1.17.6 2026-09-23
- The Holesky testnet has been removed, as the network reached end-of-life.
- Remove the Holesky testnet (#35591)
- Fix deadlock when re-requesting partial receipts in eth/70 (#35537)
- Reject empty partial receipt responses in eth/70 (#35593)
- Cap the total size of blocked blob transactions in the sparse blobpool (#35367)
- Fix the `Cells`/`GetCells` RLP encoding in eth/72 (#35428)
- Cache recovered blobs in the blobpool to speed up serving pre-eth/72 peers (#35543)
- Avoid announcing sparse blob txs to legacy peers (#35589)
- Add eth/71 (EIP-8159) tests (#35389)
- The eth/72 blob buffer is capped at 128 MiB total and 16 MiB per peer (#35766)
- Add metrics for chain segment downloading and snap sync progress (#35678, #35689)
- Add more discv5 hive coverage to `devp2p` (#34770)
- Add eth/72 tests and Amsterdam testdata to `devp2p` (#35368, #35637, #35647, #35648, #35687)
- Add `devp2p discovery listen` to serve discv4 and discv5 on a single UDP socket (#35254)
For a full rundown of the changes please consult the Geth [1.17.6](https://github.com/ethereum/go-ethereum/milestone/203?closed=1) release milestone.
### v1.17.5 2026-07-27
- The default `GOGC` has changed from 20 to 50, trading a higher memory peak for less GC overhead. Set `--gogc=20` to keep the old behavior.
- Introduce a sparse blobpool to reduce blob transaction pool memory usage (#34047)
- Migrate legacy blobpool limbo entries to the new cell-based sidecar format on startup (#35209)
- Drop support for v0 blob sidecars in blobpool (#35191)
- Fix eth/71 block-access-list empty marker decoding which wrongly disconnected peers (#35286)
- Disable snap sync mode once the pivot block is committed (#35402, #35405)
- Fix snap sync failing to backfill blocks with missing canonical-hash mappings (#35190)
- Support `.ere` files in the era store (#34978)
- Fix freezer truncation error on newly-added empty tables after unclean shutdown (#35258)
- Support a dual-stack discovery listener in `devp2p`, with several related fixes (#35220, #35298, #35243, #35206)
For a full rundown of the changes please consult the Geth [1.17.5](https://github.com/ethereum/go-ethereum/milestone/202?closed=1) release milestone.
### v1.17.4 2026-06-22
- EIP-7928: Block-Level Access Lists: the block access list is now constructed and verified during block execution, with the serving side of the eth/71 BAL messages implemented (#34652, #34803, #34879, #34957, #34967, #34972, #34977, #35110)
- EIP-8189: snap/2, a new state-sync protocol based on block-level access lists, has been added (#34626, #34807, #35098, #35155, #35158, #35163, #35178, #35180, #35181)
- New payloads are now imported at genesis regardless of sync status (#32673)
For a full rundown of the changes please consult the Geth [1.17.4](https://github.com/ethereum/go-ethereum/milestone/201?closed=1) release milestone.
### v1.17.3 2026-05-11
This is a maintenance release with continued progress on the Amsterdam fork implementation. It also introduces ETH/70, which is now live on the network.
- Implement EIP-7975: eth/70 partial block receipt lists (#33153)
- Prerequisites of `snap/2` protocol (#34083, #34649, #34654, #34874)
- Fix gapped queue size cap in blobpool (#34831)
- Fix hive test for discv5 findnode results (#34043)
For a full rundown of the changes please consult the Geth [1.17.3](https://github.com/ethereum/go-ethereum/milestone/200?closed=1) release milestone.
### v1.17.2 2026-03-30
	- EIP-8024: Switch to branchless normalization and extend EXCHANGE (#33869)
- Fixed session key mismatch by using consistent remote address handling in discv5 tests (#34031)
For a full rundown of the changes please consult the Geth [1.17.2](https://github.com/ethereum/go-ethereum/milestone/199?closed=1) release milestone.
### v1.17.1 2026-03-03
This is a bug fix release and is recommended for all users. It resolves a regression in snap sync, as well as several security issues.
- The engine API no longer enables plain-text HTTP2, due to some reports of incompatibilities with the teku CL (#33922)
- Geth no longer supports p2p protocol version eth/68 (#33511)
- The transaction pool, and specifically the blobpool, saw some fixes that reduce relaying transactions that likely won't make it into the chain, or have already been included on chain recently. This should reduce txpool traffic (#33607, #33887, #33923, #33893)
For a full rundown of the changes please consult the Geth [1.17.1](https://github.com/ethereum/go-ethereum/milestone/198?closed=1) release milestone.
### v1.17.0 2026-02-17
- Internal state diff size accounting has been corrected, so state diffs will now be flushed to the disk store less often (#33505)
- The hardware wallet library now supports the Ledger Nano Gen5 and correctly enables EIP-712 signing for all supported versions. (#33297, #33113)
- A memory leak in the beacon chain light client was fixed (#33483)
- `eth_simulateV1` now selects the correct set of precompiles for the simulated header (#33363)
- The RPC server now enables plain-text HTTP2 for improved performance (#33812)
- Snap sync status is now tracked better, ensuring a snap sync will not be triggered accidentally by the engine API (#33157)
- The snap sync scheduler was improved to better protect the trie database against accidential mutations while the node is processing blocks. This resolves some edge cases where the database could be corrupted (#33428)
- Peer connections delivering stale transactions will be penalized less, since delivery of a few stale transactions is a common occurrence. (#32725)
For a full rundown of the changes please consult the Geth [1.17.0](https://github.com/ethereum/go-ethereum/milestone/197?closed=1) release milestone.
### v1.16.7 2025-11-04
**This release enables the Fusaka hardfork on Ethereum mainnet**.
This release also enables two blob-parameter-only (BPO) upgrades.
For a full rundown of the changes please consult the Geth [1.16.6](https://github.com/ethereum/go-ethereum/milestone/195?closed=1) and [1.16.7](https://github.com/ethereum/go-ethereum/milestone/195?closed=1) release milestones.
### v1.16.6 2025-11-03
This release enables the Fusaka hardfork on Ethereum mainnet
This release also enables the BPO1 and BPO2 forks for mainnet at `2025-12-09` and `2026-01-07` respectively.
For a full rundown of the changes please consult the Geth 1.16.6 [release milestone](https://github.com/ethereum/go-ethereum/milestone/195?closed=1).
### v1.16.5 2025-10-16
For a full rundown of the changes please consult the Geth 1.16.5 [release milestone](https://github.com/ethereum/go-ethereum/milestone/194?closed=1).
### v1.16.4 2025-09-26
This release enables the Osaka (Fusaka) fork on testnets. We also enable two blob-parameter only (BPO) forks for the testnets.
- Holesky
- `eth_call` and related operations were fixed to not apply the EIP-7825 per-transaction gas limit when executing under Osaka fork rules. (#32641)
- Starting Geth with the `--state.size-tracking` option enables collection of precise state size numbers, which can be read using the `debug_stateSize` endpoint. (#32362)
- The new `debug_executionWitness` and `debug_executionWitnessByHash` methods create a block witness for stateless execution. (#32216)
- The blobpool will now perform a migration to the v1 blob proof format around the time of the fork. (#31966, #32577, #32534, #32656, #32716)
### v1.16.3 2025-09-02
 * `GetBlockReceipts` also handles pending blocks [#32461](https://github.com/ethereum/go-ethereum/pull/32461)
For a full rundown of the changes please consult the Geth 1.16.3 [release milestone](https://github.com/ethereum/go-ethereum/milestone/192?closed=1).
### v1.16.2 2025-08-04
- Fix the condition that disables direct ancient sync mode. ([#32188](https://github.com/ethereum/go-ethereum/pull/32188))
- Add the metrics for tracking snap sync duration. ([#32258](https://github.com/ethereum/go-ethereum/pull/32258))
For a full rundown of the changes please consult the Geth 1.16.2 [release milestone](https://github.com/ethereum/go-ethereum/milestone/191?closed=1).
### v1.16.1 2025-07-02
- A buggy interaction of the new archive node and snap sync is resolved. (#32104)
For a full rundown of the changes please consult the Geth 1.16.1 [release milestone](https://github.com/ethereum/go-ethereum/milestone/190?closed=1).
### v1.16.0 2025-06-26
- Geth can now use era1 files to access history when running with pruned history. ([#31604](https://github.com/ethereum/go-ethereum/pull/31604))
- There is a new `geth download-era` subcommand for fetching era1 files. ([#31823](https://github.com/ethereum/go-ethereum/pull/31823), [#31951](https://github.com/ethereum/go-ethereum/pull/31951), [#32081](https://github.com/ethereum/go-ethereum/pull/32081))
- The beacon-chain light client, blsync, has been fixed to work correctly after Pectra. ([#31775](https://github.com/ethereum/go-ethereum/pull/31775))
- `geth --dev` now always enables preimage recording. ([#31821](https://github.com/ethereum/go-ethereum/pull/31821))
- Geth now implements p2p protocol version eth/69. ([#29158](https://github.com/ethereum/go-ethereum/pull/29158), [#31952](https://github.com/ethereum/go-ethereum/pull/31952), [#31843](https://github.com/ethereum/go-ethereum/pull/31843))
For a full rundown of the changes please consult the Geth 1.16.0 [release milestone](https://github.com/ethereum/go-ethereum/milestone/189?closed=1)
### v1.15.11 2025-05-05
For a full rundown of the changes please consult the Geth 1.15.11 [release milestone](https://github.com/ethereum/go-ethereum/milestone/188?closed=1)
### v1.15.10 2025-04-25
This is a bug-fix release that corrects an issue with the new log indexer and configures the beacon chain light client for the Electra fork on mainnet (we forgot about this in v1.15.9).
- The beacon chain light client is now configured for the Pectra fork on mainnet. (#31706)
For a full rundown of the changes please consult the Geth 1.15.10 [release milestone](https://github.com/ethereum/go-ethereum/milestone/187?closed=1)
### v1.15.9 2025-04-21
This release enables the Prague execution-layer fork on mainnet.
- [EIP-7840](https://eips.ethereum.org/EIPS/eip-7840): Add blob schedule to EL config files
For a full rundown of the changes please consult the Geth 1.15.9 [release milestone](https://github.com/ethereum/go-ethereum/milestone/186?closed=1)
### v1.15.8 2025-04-11
- The beacon chain light client, `blsync` now has a feature to export checkpoint files. (#31469)
- Database writes have been made fully synchronous again. We disabled the use of `fsync` a while ago to improve performance on slow filesystems, but it has lead to reports of instability. The performance hit from enabling data sync is negligible. (#31519)
- The blob transaction pool performs less disk reads when sending transaction announcements. (#31433)
- The discv5 'talk request' API has been changed to pass `*enode.Node` to handlers. This is a breaking change, but the only known user of this API is the shisui portal network client. (#31075)
- A flaw in the recently added discv5 challenge resend logic was fixed. (#31543)
- The eth protocol now properly handles very large `skip` values when processing `GetBlockHeaders` messages from peers. This is not a security fix, despite looking like one, it's more about correctness. (#31522)
For a full rundown of the changes please consult the Geth 1.15.8 [release milestone](https://github.com/ethereum/go-ethereum/milestone/185?closed=1)
### v1.15.7 2025-03-31
For a full rundown of the changes please consult the Geth 1.15.7 [release milestone](https://github.com/ethereum/go-ethereum/milestone/184?closed=1)
### v1.15.6 2025-03-25
- The beacon chain light client has been updated to support the Electra fork. (#31243, #31470)
- `geth import` now properly handles Ctrl-C interrupts (#31360)
For a full rundown of the changes please consult the Geth 1.15.6 [release milestone](https://github.com/ethereum/go-ethereum/milestone/183?closed=1)
### v1.15.5 2025-03-05
For a full rundown of the changes please consult the Geth 1.15.5 [release milestone](https://github.com/ethereum/go-ethereum/milestone/182?closed=1)
### v1.15.4 2025-03-01
For a full rundown of the changes please consult the Geth 1.15.4 [release milestone](https://github.com/ethereum/go-ethereum/milestone/181?closed=1)
### v1.15.3 2025-02-25
Oh look, another hotfix release! We are issuing this Geth release to correct the predefined fork configuration of the Holesky and Sepolia testnets. The deposit contract address was missing in the configuration for these networks, causing a chain validation failure.
This issue was discovered on the Holesky network after it had already forked into Pectra (Prague). As a reminder, the Sepolia network will fork to Pectra at slot 7118848 (Wed, Mar 5 at 07:29:36 UTC). You need to upgrade to Geth v1.15.3 until then in order to use the testnet after the fork.
For a full rundown of the changes please consult the Geth 1.15.3 [release milestone](https://github.com/ethereum/go-ethereum/milestone/180?closed=1)
### v1.15.2 2025-02-17
- Discv5 and DNS peer discovery has been restored. It was accidentally disabled in v1.14.9. ([#31185](https://github.com/ethereum/go-ethereum/pull/31185))
For a full rundown of the changes please consult the Geth 1.15.2 [release milestone](https://github.com/ethereum/go-ethereum/milestone/179?closed=1)
### v1.15.1 2025-02-13
This release enables the Prague fork for the Holesky and Sepolia testnets. It is a required upgrade if you want to participate in these networks.
- **Holesky** slot: 3710976, timestamp: Mon, Feb 24 at 21:55:12 UTC
For a full rundown of the changes please consult the Geth 1.15.1 [release milestone](https://github.com/ethereum/go-ethereum/milestone/178?closed=1)
### v1.15.0 2025-02-06
For a full rundown of the changes please consult the Geth 1.15.0 [release milestone](https://github.com/ethereum/go-ethereum/milestone/177?closed=1)
### v1.14.12 2024-11-19
  - `disableCode` and `disableStorage` options for `prestateTracer` ([#30648](https://github.com/ethereum/go-ethereum/pull/30648))
  - Use to increasing level sizes ([#30602](https://github.com/ethereum/go-ethereum/pull/30602)), This change makes pebble use larger files, reducing the number of files from 160K to 10K.
For a full rundown of the changes please consult the Geth [1.14.12 release milestone](https://github.com/ethereum/go-ethereum/milestone/175?closed=1).
### v1.14.11 2024-10-01
For a full rundown of the changes please consult the Geth 1.14.11 [release milestone](https://github.com/ethereum/go-ethereum/milestone/174?closed=1).
### v1.14.10 2024-09-27
- Ships stateless witness production and verification into the engine API ([#30069](https://github.com/ethereum/go-ethereum/pull/30069)).
For a full rundown of the changes please consult the Geth [1.14.10 release milestone](https://github.com/ethereum/go-ethereum/milestone/173?closed=1).
### v1.14.9 2024-09-18
* Enable discv5 by default (https://github.com/ethereum/go-ethereum/pull/30327)
* Dial nodes from discv5 (https://github.com/ethereum/go-ethereum/pull/30302)
For a full rundown of the changes please consult the Geth [1.14.9 release milestone](https://github.com/ethereum/go-ethereum/milestone/172?closed=1).
### v1.14.8 2024-08-12
- Blobpool related flags in Geth now actually work. ([#30203](https://github.com/ethereum/go-ethereum/pull/30203))
For a full rundown of the changes please consult the Geth [1.14.8 release milestone](https://github.com/ethereum/go-ethereum/milestone/171?closed=1).
### v1.14.7 2024-07-11
For a full rundown of the changes please consult the Geth [1.14.7 release milestone](https://github.com/ethereum/go-ethereum/milestone/170?closed=1).
### v1.14.6 2024-07-02
 * Add stateless witness builder and (self-)cross validator ([#29719](https://github.com/ethereum/go-ethereum/pull/29719), [#29807](https://github.com/ethereum/go-ethereum/pull/29807), [#29970](https://github.com/ethereum/go-ethereum/pull/29970), [#30024](https://github.com/ethereum/go-ethereum/pull/30024))
For a full rundown of the changes please consult the Geth [1.14.6 release milestone](https://github.com/ethereum/go-ethereum/milestone/169?closed=1).
### v1.14.5 2024-06-06
- Implement Verkle stateless gas accounting ([EIP-4762](https://eips.ethereum.org/EIPS/eip-4762)) ([#29338](https://github.com/ethereum/go-ethereum/pull/29338)).
- Add an additional snap sync check for data validity before inserting into the database ([#29485](https://github.com/ethereum/go-ethereum/pull/29485)).
- Fix a TCP/UDP discovery port test in cmd/devp2p ([#29879](https://github.com/ethereum/go-ethereum/pull/29879)).
For a full rundown of the changes please consult the Geth [1.14.4 release milestone](https://github.com/ethereum/go-ethereum/milestone/167?closed=1).
### v1.14.4 2024-06-05
- Implement Verkle stateless gas accounting ([EIP-4762](https://eips.ethereum.org/EIPS/eip-4762)) ([#29338](https://github.com/ethereum/go-ethereum/pull/29338)).
- Add an additional snap sync check for data validity before inserting into the database ([#29485](https://github.com/ethereum/go-ethereum/pull/29485)).
- Fix a TCP/UDP discovery port test in cmd/devp2p ([#29879](https://github.com/ethereum/go-ethereum/pull/29879)).
For a full rundown of the changes please consult the Geth [1.14.4 release milestone](https://github.com/ethereum/go-ethereum/milestone/167?closed=1).
### v1.14.3 2024-05-09
- `eth_feeHistory` was changed to apply a limit on the number of requested percentiles ([#29644](https://github.com/ethereum/go-ethereum/pull/29644))
For a full rundown of the changes please consult the Geth [1.14.1 release milestone](https://github.com/ethereum/go-ethereum/milestone/165?closed=1).
### v1.14.2 2024-05-08
- `eth_feeHistory` was changed to apply a limit on the number of requested percentiles ([#29644](https://github.com/ethereum/go-ethereum/pull/29644))
For a full rundown of the changes please consult the Geth [1.14.1 release milestone](https://github.com/ethereum/go-ethereum/milestone/165?closed=1).
### v1.14.0 2024-04-24
- Geth v1.14.0 replaces the completely random transaction propagation paths (in the Ethereum P2P network) with pseudo-random ones, that ensure transactions from the same account follow the same path in the network (as long as no peer churn happens). The purpose is to allow a burst of transactions from the same account to ripple through the network on the same connections, minimising reordering. Whilst this doesn't provide any guarantees, nor does it replace the potential need for more complex routing logic, it should make nonce gaps significantly less likely, reducing the probability of dropped transactions during bursts ([#29034](https://github.com/ethereum/go-ethereum/pull/29034)).
- Geth v1.14.0 ships a *beacon chain* light client ([#28822](https://github.com/ethereum/go-ethereum/pull/28822), [#29308](https://github.com/ethereum/go-ethereum/pull/29308), [#29335](https://github.com/ethereum/go-ethereum/pull/29335), [#29532](https://github.com/ethereum/go-ethereum/pull/29532), [#29567](https://github.com/ethereum/go-ethereum/pull/29567)). It uses the REST API of beacon nodes and requires the `beacon / light_client namespace`, currently supported by Lodestar and Nimbus ([specs](https://ethereum.github.io/beacon-APIs/#/Beacon)).
  - **The beacon light client provides access to consensus layer data, not execution layer data.** This currently means that it can follow the beacon chain as a light client and extract the latest head and finalised execution layer block. That can be used to drive a full execution node without running an own beacon node. There is no support yet for a full execution light client.
  -  **Validation and staking is not possible with a beacon light client.** Since the sync committee signatures on each beacon head are canonised in the next block, the beacon light client can only follow the chain with one slot delay.
  - **The beacon light client exists both as a standalone executable and integrated into Geth.** The `blsync` executable can drive any execution layer node through the standard engine API or can just do a "test run" printing block numbers and hashes to the console. The integrated mode can do the same inside Geth. If you specify at least one suitable consensus layer REST API endpoint with the `--beacon.api` flag, then Geth will run without a beacon node connected through the engine API.
- Fix the `devp2p` command to not ignore specified bootnodes ([#29091](https://github.com/ethereum/go-ethereum/pull/29091)).
- Fix an ENR RLP decoding issue in the `devp2p` command ([#29257](https://github.com/ethereum/go-ethereum/pull/29257)).
- Fix a snap sync corner-case in `hashdb` mode ([#29341](https://github.com/ethereum/go-ethereum/pull/29341)).
*We'd also like to shout out to a very high number of authors sending many nitpick PRs. Whilst we are not entirely sure about the intent behind these PRs (commit farming and all), we are nonetheless happy that the Geth codebase gets better.*
For a full rundown of the changes please consult the Geth [1.14.0 release milestone](https://github.com/ethereum/go-ethereum/milestone/164?closed=1).
### v1.13.14 2024-02-27
For a full rundown of the changes please consult the Geth [1.13.14 release milestone](https://github.com/ethereum/go-ethereum/milestone/162?closed=1).
### v1.13.13 2024-02-21
- The blobpool database will now recover from disk corruption faults instead of crashing geth on startup. ([#29001](https://github.com/ethereum/go-ethereum/pull/29001))
For a full rundown of the changes please consult the Geth [1.13.13 release milestone](https://github.com/ethereum/go-ethereum/milestone/161?closed=1).
### v1.13.12 2024-02-09
- [Geth Cancun InfluxDB Dashboard](https://github.com/ethereum/go-ethereum/files/14211069/Geth-Cancun-InfluxDB.json)
- [Geth Cancun Prometheus Dashboard](https://github.com/ethereum/go-ethereum/files/14211070/Geth-Cancun-Prometheus.json)
For a full rundown of the changes please consult the Geth 1.13.12 [release milestone](https://github.com/ethereum/go-ethereum/milestone/160?closed=1).
### v1.13.11 2024-01-24
This release fixes a few bugs and enables the Cancun upgrade for the Sepolia and Holesky networks; Sepolia will upgrade on Jan 31, and Holesky on Feb 7, and naturally this is a required upgrade if you intend to follow either chain.  
- Enable Cancun on Sepolia and Holesky, plus Cancun-related changes ([#28834](https://github.com/ethereum/go-ethereum/pull/28834), [#28246](https://github.com/ethereum/go-ethereum/pull/28246), [#28230](https://github.com/ethereum/go-ethereum/pull/28230), [#28827](https://github.com/ethereum/go-ethereum/pull/28827))
For a full rundown of the changes please consult the Geth 1.13.11 [release milestone](https://github.com/ethereum/go-ethereum/milestone/159?closed=1).
### v1.13.10 2024-01-11
This release fixes a few issues and **enables the Cancun upgrade for the Goerli network** at block timestamp 1705473120 ([#28719](https://github.com/ethereum/go-ethereum/pull/28719)) which is 6:32:am 17. Jan. 2024 UTC.
For a full rundown of the changes please consult the Geth 1.13.9 [release milestone](https://github.com/ethereum/go-ethereum/milestone/157?closed=1).
### v1.13.9 2024-01-10
This release fixes a few issues and **enables the Cancun upgrade for the Goerli network** at block timestamp 1705473120 ([#28719](https://github.com/ethereum/go-ethereum/pull/28719)) which is 6:32:am 17. Jan. 2024 UTC.
For a full rundown of the changes please consult the Geth 1.13.9 [release milestone](https://github.com/ethereum/go-ethereum/milestone/157?closed=1).
### v1.13.8 2023-12-22
For a full rundown of the changes please consult the Geth 1.13.8 [release milestone](https://github.com/ethereum/go-ethereum/milestone/156?closed=1).
### v1.13.7 2023-12-19
For a full rundown of the changes please consult the Geth 1.13.7 [release milestone](https://github.com/ethereum/go-ethereum/milestone/155?closed=1).
### v1.13.6 2023-12-18
* Fixes an issue where node liveness was not always verified correctly in discv5 ([#28686](https://github.com/ethereum/go-ethereum/pull/28686))
For a full rundown of the changes please consult the Geth 1.13.6 [release milestone](https://github.com/ethereum/go-ethereum/milestone/154?closed=1).
### v1.13.5 2023-11-14
- Fix a potential snap sync issue with the path based storage ([#28327](https://github.com/ethereum/go-ethereum/pull/28327)).
For a full rundown of the changes please consult the Geth 1.13.5 [release milestone](https://github.com/ethereum/go-ethereum/milestone/153?closed=1).
### v1.13.4 2023-10-17
- Fix a snap sync corner-case that could cause a hang by a maliciously constructed contract storage ([#28306](https://github.com/ethereum/go-ethereum/pull/28306)).
- Simplify trie range prover for some upcoming snap sync optimisations ([#28311](https://github.com/ethereum/go-ethereum/pull/28311)).
For a full rundown of the changes please consult the Geth 1.13.4 [release milestone](https://github.com/ethereum/go-ethereum/milestone/152?closed=1).
### v1.13.3 2023-10-12
- Drop support for `eth/66` (Cancun will require `eth/68` anyway) ([#28239](https://github.com/ethereum/go-ethereum/pull/28239)).
- Enforce transaction metadata announcements in `eth/68` ([#28261](https://github.com/ethereum/go-ethereum/pull/28261)).
For a full rundown of the changes please consult the Geth 1.13.3 [release milestone](https://github.com/ethereum/go-ethereum/milestone/151?closed=1).
### v1.13.2 2023-09-28
Geth v1.13.2 is a bugfix release for the 1.13 family as well as contains the Holesky testnet relaunch.
*Note, if you have previously ran Geth with the old Holesky testnet configs, the new version will probably fail to start with a genesis hash mismatch error. You will need to manually delete your `holesky/chaindata` folder and restart. Geth did not implement special code for cleaning up the failed launch of the testnet.*
- Fix various pathdb corruption corner-cases during snap sync node restart ([#28171](https://github.com/ethereum/go-ethereum/pull/28171), [#28163](https://github.com/ethereum/go-ethereum/pull/28163)).
- Reconfigure the Holesky testnet with an updated genesis ([#28191](https://github.com/ethereum/go-ethereum/pull/28191), [#28192](https://github.com/ethereum/go-ethereum/pull/28192), [#28193](https://github.com/ethereum/go-ethereum/pull/28193)).
- Remove the rollback mechanism from snap sync, unneeded post-merge ([#28147](https://github.com/ethereum/go-ethereum/pull/28147)).
For a full rundown of the changes please consult the Geth 1.13.2 [release milestone](https://github.com/ethereum/go-ethereum/milestone/150?closed=1).
### v1.13.1 2023-09-17
- Fix a db corruption in `path` scheme caused by a weirdly restarted snap sync ([#28124](https://github.com/ethereum/go-ethereum/pull/28124), [#28126](https://github.com/ethereum/go-ethereum/pull/28126)).
Apart from the fixes, v1.13.1 introduces support for configuring Geth via environmental variables ([#28103](https://github.com/ethereum/go-ethereum/pull/28103), [#28119](https://github.com/ethereum/go-ethereum/pull/28119))!
For a full rundown of the changes please consult the Geth 1.13.1 [release milestone](https://github.com/ethereum/go-ethereum/milestone/149?closed=1).
### v1.13.0 2023-09-12
Geth v1.13.0 is a major milestone in the lifetime of Geth, bits and bobs being in development for around 6 years now. Since a release note cannot do it justice, please see our [Geth v1.13.0 release blog post](https://blog.ethereum.org/2023/09/12/geth-v1-13-0).
The path database will become the default eventually, but for safety reasons, we're keeping it opt-in for the moment. The old database model is not going away soon, though long term - unless there's something fundamentally wrong with the path db -  it will. As for archive node users, we're working on a new model there too, but it does need a bit more work on top, so that's for another release.
For a full rundown of the changes please consult the Geth 1.13.0 [release milestone](https://github.com/ethereum/go-ethereum/milestone/148?closed=1), though do note that the state scheme changes and pruner have been gradually merged over the past year so are not explicitly tagged in this milestone.
### v1.12.2 2023-08-12
- Metrics names used by the blobpool have been changed to be compatible with Prometheus ([#27901](https://github.com/ethereum/go-ethereum/pull/27901))
For a full rundown of the changes please consult the Geth 1.12.2 [release milestone](https://github.com/ethereum/go-ethereum/milestone/147?closed=1).
### v1.12.1 2023-08-10
- We have also implemented an entirely new mempool -- the blobpool -- for EIP-4844 transactions. The new pool is backed by an on-disk database and has an overall simpler design than the txpool we use for regular transactions. The blobpool is not yet used by p2p networking and is still being tested in the Cancun devnets. ([#26940](https://github.com/ethereum/go-ethereum/pull/26940), [#27429](https://github.com/ethereum/go-ethereum/pull/27429), [#27463](https://github.com/ethereum/go-ethereum/pull/27463), [#27481](https://github.com/ethereum/go-ethereum/pull/27481), [#27790](https://github.com/ethereum/go-ethereum/pull/27790), [#27822](https://github.com/ethereum/go-ethereum/pull/27822))
- `eth_estimateGas` now handles internal chain reorgs more correctly ([#27505](https://github.com/ethereum/go-ethereum/pull/27505))
  If you use batch requests with geth, and also use the go-ethereum RPC client library, **we strongly recommend updating your go-ethereum library dependency** as well. The new client version handles invalid batch responses way better than before. ([#26681](https://github.com/ethereum/go-ethereum/pull/26681))
- A serious memory leak related to database writes in snap sync is fixed in this release ([#27842](https://github.com/ethereum/go-ethereum/pull/27842))
- Networking initialization now really disables all discovery when `--nodiscover` is used ([#27518](https://github.com/ethereum/go-ethereum/pull/27518))
- Obsolete parts of the LES protocol implementation, which is currently non-functional, have been removed ([#27737](https://github.com/ethereum/go-ethereum/pull/27737))
- Building go-ethereum no longer fails when .DS_Store files exist in unexpected locations ([#27521](https://github.com/ethereum/go-ethereum/pull/27521))
For a full rundown of the changes please consult the Geth 1.12.1 [release milestone](https://github.com/ethereum/go-ethereum/milestone/146?closed=1).
### v1.12.0 2023-05-25
For a full rundown of the changes please consult the Geth [1.12.0 release milestone](https://github.com/ethereum/go-ethereum/milestone/145?closed=1).
### v1.11.6 2023-04-20
  - `--log.maxsize` to set maximum size before files are rotated,
  - `--log.maxbackups` to set how many files are retailed,
  - `--log.maxage` to configure max age of rotated files,
  - `--log.compress` whether to compress rotated files
For a full rundown of the changes please consult the Geth [1.11.6 release milestone](https://github.com/ethereum/go-ethereum/milestone/144?closed=1).
### v1.11.5 2023-03-21
Geth v1.11.5 **enables the Shanghai upgrade on Wednesday, April 12, 2023 10:27:35 PM UTC**
- Changes needed use overlay protocols in discv5 ([#26699](https://github.com/ethereum/go-ethereum/pull/26699))
For a full rundown of the changes please consult the Geth [1.11.5 release milestone](https://github.com/ethereum/go-ethereum/milestone/143?closed=1).
### v1.11.4 2023-03-10
- TxPool validation rules have been tightened to defend against certain DoS attacks. The new checks are based on research by @dwn1998, @wangyibo0308, @ZhouYuxuan97, @tristartom, @fs3l. Thank you for your report and cooperation! ([#26648](https://github.com/ethereum/go-ethereum/pull/26648))
For a full rundown of the changes please consult the Geth [1.11.4 release milestone](https://github.com/ethereum/go-ethereum/milestone/142?closed=1).
### v1.11.3 2023-03-07
- Use the last announced finalized block instead of LES CHT for the ancient limit ([#26685](https://github.com/ethereum/go-ethereum/pull/26685))
For a full rundown of the changes please consult the Geth [1.11.3 release milestone](https://github.com/ethereum/go-ethereum/milestone/141?closed=1).
### v1.11.2 2023-02-22
For a full rundown of the changes please consult the Geth [1.11.2 release milestone](https://github.com/ethereum/go-ethereum/milestone/140?closed=1).
### v1.11.1 2023-02-16
If you _have_ already upgraded to `v1.11.0`, there is no urgency in upgrading to `v1.11.1`, unless you are directly affected by the issues; e.g. want to use of Sepolia. 
For a full rundown of the changes please consult the Geth [1.11.1 release milestone](https://github.com/ethereum/go-ethereum/milestone/139?closed=1).
### v1.11.0 2023-02-15
Support for certain legacy files configuration files was dropped. `geth` now will ignore these datadir files:
If any these are found, an error will be printed to the log. Setups using such files should use to the [TOML configuration-file][tomlfile] instead.
[tomlfile]: https://geth.ethereum.org/docs/fundamentals/config-files
We have added a method `debug_setTrieFlushInterval` to make it possible to set the trie flush interval via RPC ([#24785](https://github.com/ethereum/go-ethereum/pull/24785)). Essentially, this makes it possible to configure the node to be more or less "archive:ish", and without restarting the node while reconfiguring it.
  - Implement `eth/68` to support larger transactions over the wire ([#25980](https://github.com/ethereum/go-ethereum/pull/25980))
 - p2p/discover: improve discv5 NODES response packing ([#26033](https://github.com/ethereum/go-ethereum/pull/26033))
- node: drop support for static & trusted node list files ([#25610](https://github.com/ethereum/go-ethereum/pull/25610))
- eth/catalyst: make tests less time-sensitive ([#26201](https://github.com/ethereum/go-ethereum/pull/26201))
- cmd/evm: slight change in how t8n handles coinbase pre eip-158 ([#26139](https://github.com/ethereum/go-ethereum/pull/26139))
- les/fetcher : fix requestTimer leak ([#26514](https://github.com/ethereum/go-ethereum/pull/26514))
- eth/downloader, les/downloader: fix subtle flaw in queue delivery ([#25861](https://github.com/ethereum/go-ethereum/pull/25861))
- eth, les: rework chain tracer ([#25143](https://github.com/ethereum/go-ethereum/pull/25143))
For a full rundown of the changes please consult the Geth [1.11.0 release milestone](https://github.com/ethereum/go-ethereum/milestone/136?closed=1).
### v1.10.26 2022-11-03
- Various improvements to snap sync are included in this release. ([#25831](https://github.com/ethereum/go-ethereum/pull/25831), [#25694](https://github.com/ethereum/go-ethereum/pull/25694), [#25666](https://github.com/ethereum/go-ethereum/pull/25666), [#25651](https://github.com/ethereum/go-ethereum/pull/25651))
### v1.10.25 2022-09-15
Geth v1.10.25 is a tiny update to flip the mainnet chain configuration to be post-merge. This disables legacy sync and will prevent Geth from even starting sync until a consensus client is attached and sends forkchoice updates. The update prevents bad PoW actors from trying to get the node to - temporarily, but annoyingly - download bad state data.
For a full rundown of the changes please consult the Geth [1.10.25 release milestone](https://github.com/ethereum/go-ethereum/milestone/138?closed=1).
### v1.10.24 2022-09-14
For a full rundown of the changes please consult the Geth [1.10.24 release milestone](https://github.com/ethereum/go-ethereum/milestone/137?closed=1).
### v1.10.23 2022-08-24
For a full rundown of the changes please consult the Geth [1.10.23 release milestone](https://github.com/ethereum/go-ethereum/milestone/135?closed=1).
Geth ~v1.10.22~ v1.10.23 **enables the Merge for the Ethereum mainnet at a Terminal Total Difficulty of** `58_750_000_000_000_000_000_000`.
- The ethash mining implemenation now removes temporary DAG files, which could be left of disk when geth was interrupted while generating a DAG. ([#25381](https://github.com/ethereum/go-ethereum/pull/25381))
- The eth wire protocol test suite now supports protocol version eth/67. ([#25306](https://github.com/ethereum/go-ethereum/pull/25306))
- Registering of clef ruleset UIs should now work correctly. ([#25455](https://github.com/ethereum/go-ethereum/pull/25455))
For a full rundown of the original merge release changes please consult the Geth [1.10.22 release milestone](https://github.com/ethereum/go-ethereum/milestone/134?closed=1).
### v1.10.22 2022-08-22
Geth v1.10.22 **enables the Merge for the Ethereum mainnet at a Terminal Total Difficulty of** `58_750_000_000_000_000_000_000`.
- The ethash mining implemenation now removes temporary DAG files, which could be left of disk when geth was interrupted while generating a DAG. ([#25381](https://github.com/ethereum/go-ethereum/pull/25381))
- The eth wire protocol test suite now supports protocol version eth/67. ([#25306](https://github.com/ethereum/go-ethereum/pull/25306))
- Registering of clef ruleset UIs should now work correctly. ([#25455](https://github.com/ethereum/go-ethereum/pull/25455))
For a full rundown of the changes please consult the Geth [1.10.22 release milestone](https://github.com/ethereum/go-ethereum/milestone/134?closed=1)
### v1.10.21 2022-07-27
- The `--netrestrict` option is now also applied for discv5. ([#25304](https://github.com/ethereum/go-ethereum/pull/25304))
- The snap sync implementation has been updated in preparation for 'path-based state storage'. ([#24898](https://github.com/ethereum/go-ethereum/pull/24898))
For a full rundown of the changes please consult the Geth [1.10.21 release milestone](https://github.com/ethereum/go-ethereum/milestone/133?closed=1)
### v1.10.20 2022-06-29
- `eth_chainId` now always returns the configured chain ID regardless of sync status. This is a violation of EIP-695, but the previous behavior caused issues with CL clients. ([#25166](https://github.com/ethereum/go-ethereum/pull/25166), [#25168](https://github.com/ethereum/go-ethereum/pull/25168))
For a full rundown of the changes please consult the Geth 1.10.20 [release milestone](https://github.com/ethereum/go-ethereum/milestone/132?closed=1)
### v1.10.19 2022-06-15
- Introduce `eth/67` protocol, dropping support for GetNodeData ([#24093](https://github.com/ethereum/go-ethereum/pull/24093)).
For a full rundown of the changes please consult the Geth 1.10.19 [release milestone](https://github.com/ethereum/go-ethereum/milestone/131?closed=1).
### v1.10.18 2022-05-25
- When generating a state snapshot from the state trie, Geth now ensures that 'dangling' storage entries from previous snapshots are removed from the database. This fixes an issue that could lead to incorrect EVM execution results after snap sync in certain cases. ([#24811](https://github.com/ethereum/go-ethereum/pull/24811))
- An crash in LES ultralight sync is resolved. ([#24641](https://github.com/ethereum/go-ethereum/pull/24641))
- Several data races related to snap sync are fixed in this release. ([#24685](https://github.com/ethereum/go-ethereum/pull/24685))
- The snap client now de-duplicates trie node heal requests better, sorting them by the requested state trie path. This can slightly reduce the overall amount of data transferred during snap sync. ([#24779](https://github.com/ethereum/go-ethereum/pull/24779))
- accounts/abi: `ParseSelector` now handles tuple arrays. ([#24587](https://github.com/ethereum/go-ethereum/pull/24587))
- go-ethereum now uses the toolchain feature 'embed' instead of go-bindata. It is no longer necessary to run `go generate` after changing certain assets such as JS files. ([#24744](https://github.com/ethereum/go-ethereum/pull/24744))
For a full rundown of the changes please consult the Geth 1.10.18 [release milestone](https://github.com/ethereum/go-ethereum/milestone/130?closed=1).
### v1.10.17 2022-03-29
For a full rundown of the changes please consult the Geth 1.10.17 [release milestone](https://github.com/ethereum/go-ethereum/milestone/129?closed=1).
### v1.10.16 2022-02-16
-  The `devp2p` binary now supports doing `snap/v1` protocol testing against a remote node, which can be used for Hive-testing ([#24276](https://github.com/ethereum/go-ethereum/pull/24276)).
For a full rundown of the changes please consult the Geth 1.10.16 [release milestone](https://github.com/ethereum/go-ethereum/milestone/128?closed=1).
### v1.10.15 2022-01-05
- A crash in the LES server related to reorg handling is resolved. (#24189)
For a full rundown of the changes please consult the Geth 1.10.15 [release milestone](https://github.com/ethereum/go-ethereum/milestone/127?closed=1).
### v1.10.14 2021-12-23
- The eth protocol implementation now uses request IDs (added by eth/66) internally. ([#23576](https://github.com/ethereum/go-ethereum/pull/23576))
- The now-unused 2GB fast sync bloom filter has been removed. ([#24047](https://github.com/ethereum/go-ethereum/pull/24047))
For a full rundown of the changes please consult the Geth 1.10.14 [release milestone](https://github.com/ethereum/go-ethereum/milestone/126?closed=1).
### v1.10.13 2021-11-24
- Retrospectively enforce account nonces to be less than `2^64-1` ([#23853](https://github.com/ethereum/go-ethereum/pull/23853)).
- Fix a snap sync issue where a malicious response could crash the syncing node ([#23960](https://github.com/ethereum/go-ethereum/pull/23960)).
For a full rundown of the changes please consult the Geth 1.10.13 [release milestone](https://github.com/ethereum/go-ethereum/milestone/125?closed=1).
### v1.10.12 2021-11-08
**The release enables the [Arrow Glacier hard-fork](https://github.com/ethereum/execution-specs/blob/master/network-upgrades/mainnet-upgrades/arrow-glacier.md), scheduled approximately for the 8th of December. The sole change is to [postpone the difficulty-bomb](https://eips.ethereum.org/EIPS/eip-4345) until summer 2022, by which time hopefully The Merge will have happened.**
- Support password protected SSH key files in `puppeth` ([#22148](https://github.com/ethereum/go-ethereum/pull/22148)).
- Fix a crash in LES serving code ([#23865](https://github.com/ethereum/go-ethereum/pull/23865)).
For a full rundown of the changes please consult the Geth 1.10.12 [release milestone](https://github.com/ethereum/go-ethereum/milestone/124?closed=1).
### v1.10.11 2021-10-20
For a full rundown of the changes please consult the Geth 1.10.11 [release milestone](https://github.com/ethereum/go-ethereum/milestone/123?closed=1).
### v1.10.10 2021-10-15
- Geth is much less likely to crash during shutdown, especially when mining is active. ([#23435](https://github.com/ethereum/go-ethereum/pull/23435), [#21992](https://github.com/ethereum/go-ethereum/pull/21992), [#22853](https://github.com/ethereum/go-ethereum/pull/22853))
- The new `debug_getAccessibleState` RPC method finds a block number at which full state is available. ([#23646](https://github.com/ethereum/go-ethereum/pull/23646))
For a full rundown of the changes please consult the Geth 1.10.10 [release milestone](https://github.com/ethereum/go-ethereum/milestone/122?closed=1).
### v1.10.9 2021-09-29
- The eth/65 peer-to-peer protocol is no longer supported. Geth only supports eth/66 as of this release. ([#23456](https://github.com/ethereum/go-ethereum/pull/23456))
- The cross-client eth protocol tests suite better distinguishes eth/65 and eth/66. ([#23568](https://github.com/ethereum/go-ethereum/pull/23568))
For a full rundown of the changes please consult the Geth 1.10.9 [release milestone](https://github.com/ethereum/go-ethereum/milestone/121?closed=1).
### v1.10.8 2021-08-24
Beside the fix, we're merged in a few tiny polishes and fixes. For a rundown, please consult the Geth 1.10.8 [release milestone](https://github.com/ethereum/go-ethereum/milestone/120?closed=1).
### v1.10.7 2021-08-12
For a full rundown of the changes please consult the Geth 1.10.7 [release milestone](https://github.com/ethereum/go-ethereum/milestone/119?closed=1).
### v1.10.6 2021-07-22
- A regression for `eth_sendTransaction` in light client mode is fixed. ([#23215](https://github.com/ethereum/go-ethereum/pull/23215))
For a full rundown of the changes please consult the Geth 1.10.6 [release milestone](https://github.com/ethereum/go-ethereum/milestone/118?closed=1).
### v1.10.5 2021-07-14
**Geth v1.10.5 enables the London hard fork for the Ethereum mainnet at block `#12965000`**, estimated for the 4th of August, 2021. Reiterating the London hardfork summary from our previous release (note, extended):
- **For miners:** The transaction selection algorithm provided by Geth specifically picks transactions with the highest effective reward. If a minimum price is configured using the `--miner.gasprice` command-line flag, transactions providing less miner tips will not be included in blocks. ([#22896](https://github.com/ethereum/go-ethereum/pull/22896), [#22995](https://github.com/ethereum/go-ethereum/pull/22995))
  Alternatively, Geth exposes a new [`eth_feeHistory(blocks, head, percentiles)`](https://github.com/ethereum/eth1.0-specs/blob/b4ebe3d6056a2f5edb6f9411da58e042f7a95d2a/json-rpc/spec.json#L200) API endpoint which allows the user to query recent statistical infos about the amount of tips paid to miners and fees burned by transactions. Wallets are recommended to use this endpoint to give users multiple fee options to choose from ([#23033](https://github.com/ethereum/go-ethereum/pull/23033)).
- Fix transaction queries in GraphQL when backed by a light client ([#23052](https://github.com/ethereum/go-ethereum/pull/23052)).
- Fix a light client hang if the chain is reverted to before the trusted CHT ([#23162](https://github.com/ethereum/go-ethereum/pull/23162)).
- Fix a shutdown hang in light client mode ([#23139](https://github.com/ethereum/go-ethereum/pull/23139)).
For a full rundown of the changes please consult the Geth 1.10.5 [release milestone](https://github.com/ethereum/go-ethereum/milestone/117?closed=1).
### v1.10.4 2021-06-17
After a long R&D process, and extensive testing, we are pleased to announce that Geth v1.10.4 enables [snap sync] by default. At the time of this release, geth is able to fully synchronize the Ethereum mainnet in approximately 7 hours (using AWS i3.2xlarge with NVMe SSD).
- **For miners:** The transaction selection algorithm provided by geth specifically picks transactions with the highest effective reward. If a minimum price is configured using the `--miner.gasprice` command-line flag, transactions providing less fees will not be included in blocks. ([#22896](https://github.com/ethereum/go-ethereum/pull/22896), [#22995](https://github.com/ethereum/go-ethereum/pull/22995))
- Snap sync is enabled by default! ([#22973](https://github.com/ethereum/go-ethereum/pull/22973))
- Snap sync now tracks peer latency/capacity and adjusts request sizes accordingly.
- A long-standing issue in the validation of eth/64 fork IDs is resolved. ([#22879](https://github.com/ethereum/go-ethereum/pull/22879))
- The `Compact` method of database tables created by `rawdb.NewTable` now applies the key prefix of the table correctly. ([#22911](https://github.com/ethereum/go-ethereum/pull/22911))
For a full rundown of the changes please consult the Geth 1.10.4 [release milestone](https://github.com/ethereum/go-ethereum/milestone/116?closed=1).
[snap sync]: https://blog.ethereum.org/2021/03/03/geth-v1-10-0/#snap-sync
### v1.10.3 2021-05-05
Generating a snapshot after a snap sync is approximately 10 times faster.
- The ethash engine now performs less database lookups when verifying uncle headers ([#21467](https://github.com/ethereum/go-ethereum/pull/21467))
- Support for eth/64 has been removed. The minimum protocol version is now eth/65 ([#22636](https://github.com/ethereum/go-ethereum/pull/22636))
- The core of snap sync has been re-architected to allow for dynamic request sizes ([#22668](https://github.com/ethereum/go-ethereum/pull/22668), [#22777](https://github.com/ethereum/go-ethereum/pull/22777))
- Several other correctness issues in the snap sync client are resolved ([#22678](https://github.com/ethereum/go-ethereum/pull/22678), [#22789](https://github.com/ethereum/go-ethereum/pull/22789), [#22760](https://github.com/ethereum/go-ethereum/pull/22760), [#22762](https://github.com/ethereum/go-ethereum/pull/22762), [#22761](https://github.com/ethereum/go-ethereum/pull/22761))
- The discv5 message handler now reflects IPv4-in-IPv6 addresses correctly when handling PING ([#22703](https://github.com/ethereum/go-ethereum/pull/22703))
- The DNS node list tools in cmd/devp2p now support setting a size limit for node lists. This was added because the list of mainnet snap protocol nodes overflowed our AWS Route53 account ([#22694](https://github.com/ethereum/go-ethereum/pull/22694), [#22695](https://github.com/ethereum/go-ethereum/pull/22695))
For a full rundown of the changes please consult the Geth 1.10.3 [release milestone](https://github.com/ethereum/go-ethereum/milestone/115?closed=1).
### v1.10.2 2021-04-08
- In LES server RPC APIs, the node ID can now be supplied as an `enode://` URL or 32-byte hex ID ([#22423](https://github.com/ethereum/go-ethereum/pull/22423))
- LES metrics have been renamed to avoid issues in the Prometheus reporter ([#22459](https://github.com/ethereum/go-ethereum/pull/22459))
- Several bugs in the implementation of snap sync are fixed in this release, but it is still considered experimental and not yet enabled by default ([#22596](https://github.com/ethereum/go-ethereum/pull/22596), [#22513](https://github.com/ethereum/go-ethereum/pull/22513), [#22553](https://github.com/ethereum/go-ethereum/pull/22553), [#22591](https://github.com/ethereum/go-ethereum/pull/22591))
- The DNS discovery deployer tool has been updated to resolve some long-standing bugs. Publishing of large trees is now much more efficient because needless updates are avoided, and better batching means the deployer waits less for the server. The tool now uses the latest AWS and CloudFlare SDK versions. ([#22572](https://github.com/ethereum/go-ethereum/pull/22572), [#22538](https://github.com/ethereum/go-ethereum/pull/22538), [#22537](https://github.com/ethereum/go-ethereum/pull/22537), [#22588](https://github.com/ethereum/go-ethereum/pull/22588), [#22360](https://github.com/ethereum/go-ethereum/pull/22360))
- `devp2p nodeset filter -les-server` was fixed to deal with the new format of the "les" ENR entry ([#22565](https://github.com/ethereum/go-ethereum/pull/22565))
- The cross-client test suite of the 'eth' protocol has been improved a bit, and now skips eth/66 tests when the node under test does not support protocol version 66 ([#22460](https://github.com/ethereum/go-ethereum/pull/22460), [#22508](https://github.com/ethereum/go-ethereum/pull/22508), [#22482](https://github.com/ethereum/go-ethereum/pull/22482), [#22474](https://github.com/ethereum/go-ethereum/pull/22474))
- LES connection pre-negotiation via UDP now works correctly ([#22451](https://github.com/ethereum/go-ethereum/pull/22451))
For a full rundown of the changes please consult the Geth 1.10.2 [release milestone](https://github.com/ethereum/go-ethereum/milestone/114?closed=1).
### v1.10.1 2021-03-08
The Ethereum Foundation will have a dedicated blog post for Berlin. The essential parts from Geth's perspective is that v1.10.1 is ***required*** for Berlin on all testnets and the mainnet too. Below you can find the fork blocks for the different networks and their expected schedules. Please ensure you are upgraded well in advance of the forks to ensure a smooth transition.	
For a full rundown of the changes please consult the Geth 1.10.1 [release milestone](https://github.com/ethereum/go-ethereum/milestone/113?closed=1).
### v1.10.0 2021-03-03
In this release, the new snapshot mechanism is enabled by default. Snapshots provide O(1) access to state during EVM execution and also serve as the backbone of the snap sync and state pruning features. Note: should you run into any issues with snapshots, they can still be disabled using the `--snapshot=false` command-line flag. ([#22280](https://github.com/ethereum/go-ethereum/pull/22280), [#22177](https://github.com/ethereum/go-ethereum/pull/22177), [#22288](https://github.com/ethereum/go-ethereum/pull/22288))
### Snap sync
This is a new sync mode, which is a replacement for 'fast sync'. In snap sync, the node downloads Ethereum state data much more efficiently than fast sync ever could. With snap sync, we can also finally provide a progress indicator for the state download. Since this is a new feature, and few peers will support snap sync initially, snap sync is not yet enabled by default. We will make it the default in a couple of weeks. ([#21482](https://github.com/ethereum/go-ethereum/pull/21482), [#22171](https://github.com/ethereum/go-ethereum/pull/22171), [#22235](https://github.com/ethereum/go-ethereum/pull/22235), [#22272](https://github.com/ethereum/go-ethereum/pull/22272), [#22334](https://github.com/ethereum/go-ethereum/pull/22334))
### eth/66 protocol
We have also added a cross-client test suite for the new protocol version in the `devp2p` tool. ([#22363](https://github.com/ethereum/go-ethereum/pull/22363))
### les/4 protocol
Geth 1.10.0 updates the light client protocol to version 4. The new protocol version uses the eth2 Discovery v5 DHT, has better support for servers which can't serve old transactions, and adds support for EIP-2364 ForkID in the handshake. ([#21909](https://github.com/ethereum/go-ethereum/pull/21909), [#22321](https://github.com/ethereum/go-ethereum/pull/22321), [#22357](https://github.com/ethereum/go-ethereum/pull/22357), [#22343](https://github.com/ethereum/go-ethereum/pull/22343), [#22125](https://github.com/ethereum/go-ethereum/pull/22125), [#22347](https://github.com/ethereum/go-ethereum/pull/22347), [#21940](https://github.com/ethereum/go-ethereum/pull/21940), [#22349](https://github.com/ethereum/go-ethereum/pull/22349), [#21930](https://github.com/ethereum/go-ethereum/pull/21930))
- Whisper-related flags have been removed. ([#22421](https://github.com/ethereum/go-ethereum/pull/22421))
- Geth has a new flag `--light.nosyncserve` to enable serving light clients before sync completes. This is meant to be used for testing. ([#22250](https://github.com/ethereum/go-ethereum/pull/22250))
- cmd/devp2p: fix documentation for eth-test ([#22298](https://github.com/ethereum/go-ethereum/pull/22298))
- les: don't drop sentTo for normal cases ([#22048](https://github.com/ethereum/go-ethereum/pull/22048))
- tests/fuzzers/les: add fuzzer for les server handler ([#22282](https://github.com/ethereum/go-ethereum/pull/22282))
- trie: fix bloom crash on fast sync restart ([#22332](https://github.com/ethereum/go-ethereum/pull/22332))
For a full rundown of the changes please consult the Geth 1.10.0 [release milestone](https://github.com/ethereum/go-ethereum/milestone/112?closed=1)
### v1.9.25 2020-12-11
- The geth `--ws.origins` flag now supports more expressive origin rules ([#21481](https://github.com/ethereum/go-ethereum/pull/21481))
- The `devp2p nodeset filter` command can now find snap-enabled nodes ([#21950](https://github.com/ethereum/go-ethereum/pull/21950))
- A crash in LES server handling of the GetProofsV2 message is resolved. See [CVE-2020-26264 advisory](https://github.com/ethereum/go-ethereum/security/advisories/GHSA-r33q-22hv-j29q) for more information ([#21896](https://github.com/ethereum/go-ethereum/pull/21896))
- The LES server no longer locks up during geth shutdown ([#21927](https://github.com/ethereum/go-ethereum/pull/21927))
- Light client peer discovery now uses DNS ([#21906](https://github.com/ethereum/go-ethereum/pull/21906))
For a full rundown of the changes please consult the Geth 1.9.25 [release milestone](https://github.com/ethereum/go-ethereum/milestone/111?closed=1)
### v1.9.24 2020-11-12
- Prevent serving snap sync data while snapshot not fully generated ([#21682](https://github.com/ethereum/go-ethereum/pull/21682)).
- Fix ethash mining DAG generation for >4GB files ([#21793](https://github.com/ethereum/go-ethereum/pull/21793), [#21803](https://github.com/ethereum/go-ethereum/pull/21803)).
- Fix a peer disconnection issue between unsynced LES servers ([#21761](https://github.com/ethereum/go-ethereum/pull/21761)).
For a full rundown of the changes please consult the Geth 1.9.24 [release milestone](https://github.com/ethereum/go-ethereum/milestone/110?closed=1)
### v1.9.23 2020-10-15
- The cmd/faucet utility now uses DNS discovery to find LES servers ([#21636](https://github.com/ethereum/go-ethereum/pull/21636))
For a full rundown of the changes please consult the Geth 1.9.23 [release milestone](https://github.com/ethereum/go-ethereum/milestone/109?closed=1)
### v1.9.22 2020-09-28
- Support flexible range proofs for snap sync ([#21484](https://github.com/ethereum/go-ethereum/pull/21484). [#21199](https://github.com/ethereum/go-ethereum/pull/21199), [#21250](https://github.com/ethereum/go-ethereum/pull/21250)).
- Print warning if Whisper is present in the `config.toml` instead of rejecting ([#21544](https://github.com/ethereum/go-ethereum/pull/21544)).
- Fix a light client regression that crashed the node after a sync failure ([#21537](https://github.com/ethereum/go-ethereum/pull/21537)).
For a full rundown of the changes please consult the Geth 1.9.22 [release milestone](https://github.com/ethereum/go-ethereum/milestone/108?closed=1)
### v1.9.21 2020-09-09
Geth v1.9.21 is a regular maintenance release, the highlights being the removal of whisper, better call tracing and multiple memory stability fixes during fast sync to both stabilize usage as well as to fix a memory leak that lead to crashers before.
- Remove Whisper as promised a couple months ago ([#21487](https://github.com/ethereum/go-ethereum/pull/21487), [#21526](https://github.com/ethereum/go-ethereum/pull/21526), [#21527](https://github.com/ethereum/go-ethereum/pull/21527))!
- Cap the number of in-memory trie nodes during fast sync, fix crasher memory leak ([#21491](https://github.com/ethereum/go-ethereum/pull/21491)).
- Fix an ABI parser issue around tuples ([#21501](https://github.com/ethereum/go-ethereum/pull/21501)).
For a full rundown of the changes please consult the Geth 1.9.21 [release milestone](https://github.com/ethereum/go-ethereum/milestone/107?closed=1)
### v1.9.20 2020-08-25
- The `evm` command can now appends the TX hash to state transition output files ([#21406](https://github.com/ethereum/go-ethereum/pull/21406))
- Metrics collection is now lock-free, causing less lock contention among peer connections ([#21446](https://github.com/ethereum/go-ethereum/pull/21446), [#21470](https://github.com/ethereum/go-ethereum/pull/21470))
- The GetNodeData operation in the eth peer-to-peer protocol now uses the fast-sync bloom filter
- Importing block data during fast-sync now performs significantly fewer database reads. ([#21468](https://github.com/ethereum/go-ethereum/pull/21468))
For a full rundown of the changes please consult the Geth 1.9.20 [release milestone](https://github.com/ethereum/go-ethereum/milestone/106?closed=1)
### v1.9.19 2020-08-11
- Swap out the block fetcher of `les/x` to use the same mechanism as `eth/6x` ([#20692](https://github.com/ethereum/go-ethereum/pull/20692)).
- Print `enode` ID of a node too when doing an ENR dump via `devp2p` ([#21270](https://github.com/ethereum/go-ethereum/pull/21270)).
- Fix a hang in the initial fast-sync's state sync phase ([#21433](https://github.com/ethereum/go-ethereum/pull/21433)).
- Fix graceful LES server shutdown ([#21426](https://github.com/ethereum/go-ethereum/pull/21426)).
***Note, if you were using GraphQL previously, it was moved to the HTTP RPC endpoint. The old `--graphql.host` and `--graphql.port` flags will not work any more. You might need to adjust your TOML config files accordingly too.***
For a full rundown of the changes please consult the Geth 1.9.19 [release milestone](https://github.com/ethereum/go-ethereum/milestone/105?closed=1)
### v1.9.18 2020-07-27
Geth v1.9.18 is a bugfix release, fixing an occasional fast sync hang in the throttling mechanism (among other improvements):
For a full rundown of the changes please consult the Geth 1.9.18 [release milestone](https://github.com/ethereum/go-ethereum/milestone/104?closed=1)
### v1.9.17 2020-07-20
- Enable historical garbage collection for light clients ([#19570](https://github.com/ethereum/go-ethereum/pull/19570)).
For a full rundown of the changes please consult the Geth 1.9.17 [release milestone](https://github.com/ethereum/go-ethereum/milestone/103?closed=1)
### v1.9.16 2020-07-10
- cmd/devp2p: the devp2p tool now contains a test suite for Discovery v4 ([#21163](https://github.com/ethereum/go-ethereum/pull/21163))
- cmd/devp2p: the new `devp2p key` command family provides node key management tools ([#21202](https://github.com/ethereum/go-ethereum/pull/21202))
- The LES server no longer queries the checkpoint contract for every peer connection, reducing CPU usage. ([#21285](https://github.com/ethereum/go-ethereum/pull/21285))
- The gas price oracle now requires significantly less bandwidth when using the light client. ([#20409](https://github.com/ethereum/go-ethereum/pull/20409))
- The RLP encoder allocates a lot less, especially for `big.Int`, `[N]byte` and list-heavy data structures. ([#21291](https://github.com/ethereum/go-ethereum/pull/21291), [#21274](https://github.com/ethereum/go-ethereum/pull/21274))
- crypto, core/types: less allocations when hashing and tx handling ([#21265](https://github.com/ethereum/go-ethereum/pull/21265))
- A long standing bug related to internal fast sync restarts is resolved. ([#21260](https://github.com/ethereum/go-ethereum/pull/21260))
For a full rundown of the changes please consult the Geth 1.9.16 [release milestone](https://github.com/ethereum/go-ethereum/milestone/102?closed=1)
### v1.9.15 2020-06-08
- The LES 'server pool' was rewritten and can now use DNS discovery to find light servers ([#20758](https://github.com/ethereum/go-ethereum/pull/20758)).
For a full rundown of the changes please consult the Geth 1.9.15 [release milestone](https://github.com/ethereum/go-ethereum/milestone/101?closed=1).
### v1.9.14 2020-05-13
Deleting transaction indexes locally is fine since they are not used in consensus nor in synchronization, so network health is unaffected. Light servers for now do need to maintain the full index since light clients rely on them. Huge props to @rjl493456442 and @holiman for this work ([#20302](https://github.com/ethereum/go-ethereum/pull/20302)).
- Make light client chain selection logic similar to full nodes on Clique PoA ([#20931](https://github.com/ethereum/go-ethereum/pull/20931)).
- Remove legacy v5 discovery bootnodes used by LES ([#20949](https://github.com/ethereum/go-ethereum/pull/20949)).
- Fix a fast sync regression that didn't properly abort on premature shutdown ([#20988](https://github.com/ethereum/go-ethereum/pull/20988)).
- Fix startup parameters of Windows `.lnk` files ([#21055](https://github.com/ethereum/go-ethereum/pull/21055)).
For a full rundown of the changes please consult the Geth 1.9.14 [release milestone](https://github.com/ethereum/go-ethereum/milestone/100?closed=1).
### v1.9.13 2020-04-16
- Improve node shutdown, avoiding a crash in fast sync ([#20695](https://github.com/ethereum/go-ethereum/pull/20695)).
- Fix a crash in initial fast sync when also mining at the same time ([#20780](https://github.com/ethereum/go-ethereum/pull/20780)).
- Fix a light client deadlock that caused the testnet faucets to freeze up ([#20828](https://github.com/ethereum/go-ethereum/pull/20828)).
- Fix an iteration issue in `rawdb` tables that returned wrong keys (unused code) ([#20703](https://github.com/ethereum/go-ethereum/pull/20703)).
For a full rundown of the changes please consult the Geth 1.9.13 [release milestone](https://github.com/ethereum/go-ethereum/milestone/99?closed=1).
### v1.9.12 2020-03-16
For a full rundown of the changes please consult the Geth 1.9.12 [release milestone](https://github.com/ethereum/go-ethereum/milestone/98?closed=1).
### v1.9.11 2020-02-18
   DNS-based discovery is a centralized mechanism, but we have tried to make the operation of this mechanism as transparent and permissionless as possible. The public lists used by default are generated by crawling the discovery DHT. At this time, there are ~1150 publicly routed Ethereum mainnet nodes in the default list. Our public lists also serve the Ropsten, Goerli and Rinkeby test networks. Nodes running any Ethereum client which implements [EIP-868](https://eips.ethereum.org/EIPS/eip-868) and [EIP-2124](https://eips.ethereum.org/EIPS/eip-2124) will appear in the public lists automatically.
 * Transaction announcements via `eth/65` ([EIP 2464](https://eips.ethereum.org/EIPS/eip-2464)) is now implemented and Geth<->Geth connections should use significantly less bandwidth ([#20234](https://github.com/ethereum/go-ethereum/pull/20234)) for exchanging transactions. Final numbers are anybody's guess though, as we need to wait for widespread network deployment. This feature depends on the [`eth/64`](https://eips.ethereum.org/EIPS/eip-2364) and [`eth/65`](https://eips.ethereum.org/EIPS/eip-2464) protocol updates, which are not yet supported in all Ethereum client implementations. While connections between compatible clients will use the new protocol, geth will remain compatible with `eth/63` until the new protocol versions are sufficiently adopted by the public network.
For a full rundown of the changes please consult the Geth 1.9.11 [release milestone](https://github.com/ethereum/go-ethereum/milestone/97?closed=1).
### v1.9.10 2020-01-20
Geth v1.9.10 is one of our usual maintenance releases. To make the first release of 2020 a bit more special though, we've also [enabled the light client checkpoint oracle on mainnet](https://etherscan.io/address/0x9a9070028361f7aabeb3f2f2dc07f82c4a98a02a) (been running on all test nets for over 6 months now)! 
- Reorganize chain database writes to be less vulnerable to crashes ([#20287](https://github.com/ethereum/go-ethereum/pull/20287)).
- Fix a goroutine leak in whisper v6 implementation. ([#20520](https://github.com/ethereum/go-ethereum/pull/20520)).
For a full rundown of the changes please consult the Geth 1.9.10 [release milestone](https://github.com/ethereum/go-ethereum/milestone/96?closed=1).
### v1.9.9 2019-12-06
**Geth v1.9.9 is yet another hard fork release!** Don't worry, it's not a hotfix for Istanbul. v1.9.9 [ships and enables](https://github.com/ethereum/go-ethereum/pull/20347) the next hard fork, [Muir Glacier](https://eips.ethereum.org/EIPS/eip-2387), **scheduled for block #9200000, expected around the 6th of January, 2020** (and block #7117117 on Ropsten, expected more or less around the same time).
For a full rundown of the changes please consult the Geth 1.9.9 [release milestone](https://github.com/ethereum/go-ethereum/milestone/95?closed=1).
### v1.9.8 2019-11-26
Geth v1.9.8 is yet another biweekly maintenance release, but that does mean it only contains fixes! Two highlights of the release are switching the entire code base over to Go modules ([#20311](https://github.com/ethereum/go-ethereum/pull/20311)); and replacing the trie cacher, slashing memory consumption on mainnet - using default configs - by 1GB ([#19971](https://github.com/ethereum/go-ethereum/pull/19971)).
*Note: [Go modules](https://blog.golang.org/using-go-modules) were introduced in Go 1.11 and greatly polished throughout Go 1.13. Although Geth builds fine with Go 1.11 and Go 1.12 too, we recommend running at least Go 1.13 as it is more flexible in handling various circumstances. If you are using `go-ethereum` as a library, converting your project to Go modules via `go mod init` will make dependency management a lot less of a hassle than the vendor approach. Be aware, however, that Go modules require network access if the dependencies aren't yet cached locally.*
- Support loading transaction input from files in the `evm` utility ([#20273](https://github.com/ethereum/go-ethereum/pull/20273)).
For a full rundown of the changes please consult the Geth 1.9.8 [release milestone](https://github.com/ethereum/go-ethereum/milestone/94?closed=1).
### v1.9.7 2019-11-07
- Deploy `eth/64`, extending the protocol handshake with a `forkid` field ([#20140](https://github.com/ethereum/go-ethereum/pull/20140)).
- Various internal light client capacity accounting optimizations for fairer servicing ([#20077](https://github.com/ethereum/go-ethereum/pull/20077)).
- Fix the `evm` binary so that it gracefully ignores useless whitespace around code snippets ([#20211](https://github.com/ethereum/go-ethereum/pull/20211)).
For a full rundown of the changes please consult the Geth 1.9.7 [release milestone](https://github.com/ethereum/go-ethereum/milestone/93?closed=1).
### v1.9.6 2019-10-03
Geth v1.9.6 is a bug fix release, which improves light client sync to not start from zero when a CHT checkpoint is available ([#20120](https://github.com/ethereum/go-ethereum/pull/20120)).
- LES servers now advertise the les capability via ENR ([#20145](https://github.com/ethereum/go-ethereum/pull/20145))
For a full rundown of the changes please consult the Geth 1.9.6 [release milestone](https://github.com/ethereum/go-ethereum/milestone/92?closed=1).
### v1.9.4 2019-09-19
- Fix some RLP decoding issues around `nil`s for discv5 ([#20064](https://github.com/ethereum/go-ethereum/pull/20064)).
For a full rundown of the changes please consult the Geth 1.9.4 [release milestone](https://github.com/ethereum/go-ethereum/milestone/90?closed=1).
### v1.9.3 2019-09-03
- Reduce light client default peer count from 100 to 10 ([#19933](https://github.com/ethereum/go-ethereum/pull/19933)).
- Separate light client and light server P2P handlers internally ([#19639](https://github.com/ethereum/go-ethereum/pull/19639), [#20010](https://github.com/ethereum/go-ethereum/pull/20010)).
For a full rundown of the changes please consult the Geth 1.9.3 [release milestone](https://github.com/ethereum/go-ethereum/milestone/89?closed=1).
### v1.9.2 2019-08-13
- Avoid retrieving full blocks for GraphQL queries on light clients if the query relies on headers ([#19886](https://github.com/ethereum/go-ethereum/pull/19886)).
For a full rundown of the changes please consult the Geth 1.9.2 [release milestone](https://github.com/ethereum/go-ethereum/milestone/88?closed=1).
### v1.9.1 2019-07-24
For a full rundown of the changes please consult the Geth 1.9.1 [release milestone](https://github.com/ethereum/go-ethereum/milestone/86?closed=1).
### v1.8.27 2019-04-17
Geth v1.8.27 is a hotfix release to counter an active attack on mainnet, mounted against newly joining Geth nodes doing fast sync ([#19473](https://github.com/ethereum/go-ethereum/pull/19473)).
 * Archive nodes, light clients and full-sync full nodes **don't** need to update.
Fast sync is susceptible to a grieving version of an eclipse attack, where a malicious remote node attempts to get a new Geth node to fast sync to some small chain, before a real heavy chain is discovered in the network. This results in Geth falling back to full sync for the main chain, taking too much time.
This release repurposes the DAO challenge to do a checkpoint challenge based on the recently hard coded CHTs. It also makes the challenge stricter, in that while the node is doing a fast-sync, remote peers are not permitted to be synced below the checkpoint block. This should also help sync the chain faster, getting rid of stalling or useless peers.
### v1.8.26 2019-04-10
Geth v1.8.26 is a tiny light client DoS hotfix. We've dropped support for `les/1` on `master` (v1.9.0 unstable) and after some light servers updated, v1.8.x light clients started crashing. Turned out that `les/2` on the v1.8.x release family relied on some `les/1` throttling data ([#19437](https://github.com/ethereum/go-ethereum/pull/19437)).
*If you don't use the light client, you don't need to update. Light servers don't need to update either.*
### v1.8.25 2019-04-09
Geth v1.8.25 is a tiny hotfix on top of the recently released v1.8.24. During back-porting PRs into v1.8.24, one was merged incorrectly and resulted disabling 2 CLI flags (`--rpccorsdomain` and `--rpcvhosts`). You can see the fix in [#19416](https://github.com/ethereum/go-ethereum/pull/19416/files). If you are not using these flag, you're fine to remain on the v1.8.24 release.
To recap our original notes, Geth ~~v1.8.24~~ v1.8.25 is a small maintenance release aiming to be the final version of the 1.8.x family before rolling out our next major milestone (v1.9.0). As the previous release, ~~v1.8.24~~ v1.8.25 only back-ports stability fixes. A grab bag of the changes included are:
 * Updated light client CHTs for quicker sync times on all built-in networks.
### v1.8.24 2019-04-08
Geth v1.8.24 is a small maintenance release aiming to be the final version of the 1.8.x family before rolling out our next major milestone (v1.9.0). As the previous release too, v1.8.24 only back-ports stability fixes. A grab bag of the changes included are:
 * Updated light client CHTs for quicker sync times on all built-in networks.
### v1.8.23 2019-02-20
- PSS: Updated to whisper V6 ([#19023](https://github.com/ethereum/go-ethereum/pull/19023)).
### v1.8.22 2019-01-31
Geth v1.8.22 re-enables all Constantinople changes and contains an additional fork, Petersburg,
Note that the Petersburg change is set to activate simultaneously with Constantinople unless 
### v1.8.21 2019-01-15
Geth 1.8.21 is an **emergency hotfix release to [postpone](https://github.com/ethereum/go-ethereum/pull/18454) the mainnet Constantinople upgrade**! The reason is a last minute [reentrancy vulnerability](https://medium.com/chainsecurity/constantinople-enables-new-reentrancy-attack-ace4088297d9) dicovered by ChainSecurity.
For a full rundown of the changes please consult the [Geth 1.8.21](https://github.com/ethereum/go-ethereum/milestone/84?closed=1) release milestone.
### v1.8.20 2018-12-11
Geth v1.8.20 is a bit of a special release. On one hand it's the release that finally enables the Constantinople hard fork on mainnet at block 7080000 (and Rinkeby at block 3660663). It's also our last *planned* release of the 1.8 family (we'll still do hotfixes if need be), meaning that **we'll start merging backwards incompatible changes onto `master`** in preparation of Geth 1.9.0 (we don't have an ETA for it, but January the earliest).
 * Support standard-tracing transactions straight to the filesystem ([#17914](https://github.com/ethereum/go-ethereum/pull/17914)).
 * Warn when using deprecated config files ([#18199](https://github.com/ethereum/go-ethereum/pull/18199)).
For a full rundown of the changes please consult the [Geth 1.8.20](https://github.com/ethereum/go-ethereum/milestone/83?closed=1) release milestone.
### v1.8.19 2018-11-28
 * Limit the number of open file descriptors Whisper may consume ([#18142](https://github.com/ethereum/go-ethereum/pull/18142)).
 * Fix a light client fetcher issue that sometimes resulted in sync getting stuck ([#18072](https://github.com/ethereum/go-ethereum/pull/18072)).
 * Fix light client ancestor lookup issue surfaced by the downloader rework ([#18196](https://github.com/ethereum/go-ethereum/pull/18196)).
 * Fix a light client issue that stored invalid servers in its node database ([#18093](https://github.com/ethereum/go-ethereum/pull/18093)).
For a full rundown of the changes please consult the [Geth 1.8.19](https://github.com/ethereum/go-ethereum/milestone/82?closed=1) release milestone.
### v1.8.18 2018-11-14
For a full rundown of the changes please consult the [Geth 1.8.18](https://github.com/ethereum/go-ethereum/milestone/79?closed=1) release milestone.
### v1.8.17 2018-10-09
Geth v1.8.17 is our regular maintenance release, which among numerous bugfixes also features the full Constantinople feature set and enables it on the Ropsten testnet at block #4230000.
 * Optimize CREATE and CREATE2 to do a bit less Keccak256 hashing ([#17806](https://github.com/ethereum/go-ethereum/pull/17806)).
 * Fix an annoying 2-3 minute hang when completing initial fast sync ([#17825](https://github.com/ethereum/go-ethereum/pull/17825)).
 * Fix flag parsing to allow archive nodes serving light clients ([#17803](https://github.com/ethereum/go-ethereum/pull/17803)).
For a full rundown of the changes please consult the [Geth 1.8.17](https://github.com/ethereum/go-ethereum/milestone/78?closed=1) release milestone.
### v1.8.16 2018-09-24
 * Fix a light client deadlock causing the Rinkeby faucet hangs ([#17705](https://github.com/ethereum/go-ethereum/pull/17705), [#17727](https://github.com/ethereum/go-ethereum/pull/17727)).
 * Fix a rare panic in the light client on shutdown ([#17639](https://github.com/ethereum/go-ethereum/pull/17639)).
 * Reduce `les` overhead via internal caching on the Rinkeby faucet ([#17732](https://github.com/ethereum/go-ethereum/pull/17732)).
For a full rundown of the changes please consult the [Geth 1.8.16](https://github.com/ethereum/go-ethereum/milestone/77?closed=1) release milestone.
### v1.8.15 2018-08-29
 * Extend `ethash` to accept stale results for past mining tasks and track them as potential uncles ([#17506](https://github.com/ethereum/go-ethereum/pull/17506)).
 * Make uncle tracking stateless to permit correct inclusion even in the face or large-ish reorgs ([#17540](https://github.com/ethereum/go-ethereum/pull/17540)).
For a full rundown of the changes please consult the [Geth 1.8.15](https://github.com/ethereum/go-ethereum/milestone/76?closed=1) release milestone.
* Insert uncles instantly into active work packages instead of waiting till the next block ([#17320](https://github.com/ethereum/go-ethereum/pull/17320), [#17469](https://github.com/ethereum/go-ethereum/pull/17469)).
### v1.8.14 2018-08-22
* Insert uncles instantly into active work packages instead of waiting till the next block ([#17320](https://github.com/ethereum/go-ethereum/pull/17320), [#17469](https://github.com/ethereum/go-ethereum/pull/17469)).
* Light client checkpoint support for Rinkeby and Clique in general to avoid long sync times ([#17466](https://github.com/ethereum/go-ethereum/pull/17466)).
* Light client CHT and log bloom indexers are supported in light client mode too ([16534](https://github.com/ethereum/go-ethereum/pull/16534), [#17419](https://github.com/ethereum/go-ethereum/pull/17419), [17465](https://github.com/ethereum/go-ethereum/pull/17465)).
* Support specifying pubkey identity files into puppeth connection strings ([#17407](https://github.com/ethereum/go-ethereum/pull/17407)).
* Fix the `alltools` cross compiled bundles to properly build every binary ([#17288](https://github.com/ethereum/go-ethereum/pull/17288)).
For a full rundown of the changes please consult the [Geth 1.8.14](https://github.com/ethereum/go-ethereum/milestone/75?closed=1) release milestone.
### v1.8.13 2018-07-31
For a full rundown of the changes please consult the [Geth 1.8.13](https://github.com/ethereum/go-ethereum/milestone/74?closed=1) release milestone.
### v1.8.12 2018-07-05
- The intermediate trie GC buffer now uses less memory ([#16876](https://github.com/ethereum/go-ethereum/pull/16876))
- A crash in the LES header fetcher is resolved ([#17034](https://github.com/ethereum/go-ethereum/pull/17034))
- Discovery ping/pong logic uses less goroutines ([#17048](https://github.com/ethereum/go-ethereum/pull/17048))
For a full rundown of the changes please consult the [Geth 1.8.12](https://github.com/ethereum/go-ethereum/milestone/73?closed=1) release milestone.
### v1.8.11 2018-06-12
Not performance improvement, but nice nonetheless:
 * Fix a goroutine leak in light clients for cancelled requests ([#16861](https://github.com/ethereum/go-ethereum/pull/16861)).
 * Fix a goroutine leak in light clients for timed out requests ([#16776](https://github.com/ethereum/go-ethereum/pull/16776)).
 * Fix light server tracking regression in light clients ([#16947](https://github.com/ethereum/go-ethereum/pull/16947)).
For a full rundown of the changes please consult the [Geth 1.8.11](https://github.com/ethereum/go-ethereum/milestone/72?closed=1) release milestone.
### v1.8.10 2018-05-30
For a full rundown of the changes please consult the [Geth 1.8.9](https://github.com/ethereum/go-ethereum/milestone/70?closed=1) and [Geth 1.8.10](https://github.com/ethereum/go-ethereum/milestone/71?closed=1) release milestones.
### v1.8.9 2018-05-28
For a full rundown of the changes please consult the [Geth 1.8.9 release milestone](https://github.com/ethereum/go-ethereum/milestone/70?closed=1).
### v1.8.8 2018-05-14
Geth Coffice (v1.8.8) is a tiny biweekly release, containing countless code cleanup PRs from @kielbarry and:
For a full rundown of the changes please consult the [Geth 1.8.8 release milestone](https://github.com/ethereum/go-ethereum/milestone/69?closed=1).
### v1.8.7 2018-05-02
For a full rundown of the changes please consult the [Geth 1.8.7 release milestone](https://github.com/ethereum/go-ethereum/milestone/68?closed=1).
### v1.8.6 2018-04-23
Geth Third Derivative (v1.8.6) is a [tiny hotfix](https://github.com/ethereum/go-ethereum/milestone/67?closed=1) release for the original Dirty Derivative (v.1.8.4) release:
 * Handles downloader interruptions more gracefully ([#16280](https://github.com/ethereum/go-ethereum/pull/16280), [#16509](https://github.com/ethereum/go-ethereum/pull/16509)).
 * Fixes a rare light client deadlock ([#16360](https://github.com/ethereum/go-ethereum/pull/16360)).
For a full rundown of the changes please consult the [Geth 1.8.4 release milestone](https://github.com/ethereum/go-ethereum/milestone/65?closed=1).
### v1.8.5 2018-04-23
Geth Second Derivative (v1.8.5) is a [tiny hotfix](https://github.com/ethereum/go-ethereum/milestone/66?closed=1) release for the original Dirty Derivative (v.1.8.4) release. Shoutout to @reductionista for investigating and fixing the issue for us!
 * Handles downloader interruptions more gracefully ([#16280](https://github.com/ethereum/go-ethereum/pull/16280), [#16509](https://github.com/ethereum/go-ethereum/pull/16509)).
 * Fixes a rare light client deadlock ([#16360](https://github.com/ethereum/go-ethereum/pull/16360)).
For a full rundown of the changes please consult the [Geth 1.8.4 release milestone](https://github.com/ethereum/go-ethereum/milestone/65?closed=1).
### v1.8.4 2018-04-17
 * Handles downloader interruptions more gracefully ([#16280](https://github.com/ethereum/go-ethereum/pull/16280), [#16509](https://github.com/ethereum/go-ethereum/pull/16509)).
 * Fixes a rare light client deadlock ([#16360](https://github.com/ethereum/go-ethereum/pull/16360)).
For a full rundown of the changes please consult the [Geth 1.8.4 release milestone](https://github.com/ethereum/go-ethereum/milestone/65?closed=1).
### v1.8.3 2018-03-27
- `geth --shh` and the mobile frameworks use Whisper v6 ([#16371](https://github.com/ethereum/go-ethereum/pull/16371))
For a full rundown of the changes please consult the [Geth 1.8.3 release milestone](https://github.com/ethereum/go-ethereum/pulls?q=is%3Apr+milestone%3A1.8.3).
### v1.8.2 2018-03-05
 * Support creating Go mutex profiles via the debug RPC endpoint (https://github.com/ethereum/go-ethereum/pull/16230).
 * Fix missing receipt fields in light client mode (https://github.com/ethereum/go-ethereum/pull/16164).
 * Fix RPC vhosts to allow setting from config files (https://github.com/ethereum/go-ethereum/pull/16141).
 * Drop support for Whisper v2 (https://github.com/ethereum/go-ethereum/pull/16153).
For a full rundown of the changes please consult the [Geth 1.8.2 release milestone](https://github.com/ethereum/go-ethereum/pulls?q=is%3Apr+milestone%3A1.8.2).
### v1.8.1 2018-02-19
Geth Iceberg² (v1.8.1) is a [tiny hotfix](https://github.com/ethereum/go-ethereum/milestone/62?closed=1) release for the original Iceberg¹ (v.1.8.0) release:
 * Fix two light client data races resulting in crashes ([#16103](https://github.com/ethereum/go-ethereum/pull/16103), [16095](https://github.com/ethereum/go-ethereum/pull/16095)).
  - `ethkey`, a tool for handling keystore files has been added ([#15438](https://github.com/ethereum/go-ethereum/pull/15438), [#15807](https://github.com/ethereum/go-ethereum/pull/15807))
Note: State pruning is enabled on all `--syncmode` variations (including `--syncmode=full`). If you are running an archive node where you would like to retain all historical data, disable pruning via `--gcmode=archive`.
  - Geth now writes less state to disk, slowing down datadir growth ([#15857](https://github.com/ethereum/go-ethereum/pull/15857))
  - `admin_nodeInfo` returns the chain configuration in light client mode ([#15732](https://github.com/ethereum/go-ethereum/pull/15732))
### Light Client
Note: the experimental peer discovery v5 protocol has changed, breaking backwards compatibility with previous releases. Geth 1.8 will not discover LES servers running geth 1.7.
The peer discovery protocols now share the same UDP port (30303 by default). If you are doing manual peer management and using the light client, you may need to ensure your v1.8 clients are pointed to port 30303 and not 30304 as previously.
  - Light client peer count is now properly limited ([#16010](https://github.com/ethereum/go-ethereum/pull/16010))
  - The swarm command supports TOML config files like geth ([#15548](https://github.com/ethereum/go-ethereum/pull/15548))
### Whisper
  - Whisper protocol v6 as described in [EIP-627](https://github.com/ethereum/EIPs/pull/627) is implemented ([#15666](https://github.com/ethereum/go-ethereum/pull/15666), [#15701](https://github.com/ethereum/go-ethereum/pull/15701), [#15802](https://github.com/ethereum/go-ethereum/pull/15802), [#15578](https://github.com/ethereum/go-ethereum/pull/15578), [#15631](https://github.com/ethereum/go-ethereum/pull/15631), [#16046](https://github.com/ethereum/go-ethereum/pull/16046))
  - The `wnode` command speaks Whisper v6 ([#16051](https://github.com/ethereum/go-ethereum/pull/16051))
For a full rundown of the changes please consult the [Geth 1.8.0 release milestone](https://github.com/ethereum/go-ethereum/pulls?q=is%3Apr+milestone%3A1.8.0).
### v1.8.0 2018-02-14
  - `ethkey`, a tool for handling keystore files has been added ([#15438](https://github.com/ethereum/go-ethereum/pull/15438), [#15807](https://github.com/ethereum/go-ethereum/pull/15807))
Note: State pruning is enabled on all `--syncmode` variations (including `--syncmode=full`). If you are running an archive node where you would like to retain all historical data, disable pruning via `--gcmode=archive`.
  - Geth now writes less state to disk, slowing down datadir growth ([#15857](https://github.com/ethereum/go-ethereum/pull/15857))
  - `admin_nodeInfo` returns the chain configuration in light client mode ([#15732](https://github.com/ethereum/go-ethereum/pull/15732))
### Light Client
Note: the experimental peer discovery v5 protocol has changed, breaking backwards compatibility with previous releases. Geth 1.8 will not discover LES servers running geth 1.7.
The peer discovery protocols now share the same UDP port (30303 by default). If you are doing manual peer management and using the light client, you may need to ensure your v1.8 clients are pointed to port 30303 and not 30304 as previously.
  - Light client peer count is now properly limited ([#16010](https://github.com/ethereum/go-ethereum/pull/16010))
  - The swarm command supports TOML config files like geth ([#15548](https://github.com/ethereum/go-ethereum/pull/15548))
### Whisper
  - Whisper protocol v6 as described in [EIP-627](https://github.com/ethereum/EIPs/pull/627) is implemented ([#15666](https://github.com/ethereum/go-ethereum/pull/15666), [#15701](https://github.com/ethereum/go-ethereum/pull/15701), [#15802](https://github.com/ethereum/go-ethereum/pull/15802), [#15578](https://github.com/ethereum/go-ethereum/pull/15578), [#15631](https://github.com/ethereum/go-ethereum/pull/15631), [#16046](https://github.com/ethereum/go-ethereum/pull/16046))
  - The `wnode` command speaks Whisper v6 ([#16051](https://github.com/ethereum/go-ethereum/pull/16051))
For a full rundown of the changes please consult the [Geth 1.8.0 release milestone](https://github.com/ethereum/go-ethereum/pulls?q=is%3Apr+milestone%3A1.8.0).
### v1.7.3 2017-11-21
 * Roll out v2 of the `les` light client protocol (https://github.com/ethereum/go-ethereum/pull/14970, https://github.com/ethereum/go-ethereum/pull/15367, https://github.com/ethereum/go-ethereum/pull/15391).
 * Geth v1.7.3 ships with `les/2` light client support, which might have harder time finding light servers initially until the server providers upgrade to v1.7.3 too.
For a full rundown of changes, please see the [v1.7.3](https://github.com/ethereum/go-ethereum/milestone/59?closed=1) milestone.
### v1.7.1 2017-10-04
**This release enables the Byzantium hard fork transition at block number 4370000 (~17th October) on the mainnet and block number 1035301 (~9th October) on the Rinkeby test network. Please update well before these dates to ensure a smooth transition.**
For a full rundown of changes, please see the [v1.7.1 milestone](https://github.com/ethereum/go-ethereum/milestone/56?closed=1).
### v1.7.0 2017-09-14
The Go Ethereum team is proud to announce the next release family of Geth, the first incarnation of which focuses on laying the groundwork for the upcoming Metropolis hard forks (Byzantium and Constantinople) and consists of [125+ code contributions](https://github.com/ethereum/go-ethereum/milestone/47?closed=1) to various parts of the project.
* **[EIP 100](https://github.com/ethereum/EIPs/issues/100)**: Change difficulty adjustment to target mean block time including uncles ([#14733](https://github.com/ethereum/go-ethereum/pull/14733)).
* Transaction and receipt storage was completely reworked, cutting the data storage requirements of a fast synced node in half, from 26.3GB to 14.9GB at the time of the implementation ([#14801](https://github.com/ethereum/go-ethereum/pull/14801)).
* Upgrading the base peer-to-peer protocol used by all Ethereum sub-protocols, cutting the bandwidth needed for a fast sync from 33.6GB to 13.5GB ([#15106](https://github.com/ethereum/go-ethereum/pull/15106)). This upgrade will improve the general bandwidth requirement of the network as well as light clients too.
For a full rundown of the changes please consult the [Geth 1.7.0 release milestone](https://github.com/ethereum/go-ethereum/pulls?page=1&amp;q=is%3Apr+milestone%3A1.7.0+is%3Aclosed).
### v1.6.7 2017-07-12
 * Add Whisper v5 CLI flags to Geth and add a Whisper Go client library (https://github.com/ethereum/go-ethereum/pull/14540).
For other minor changes in this release, see the [1.6.7 milestone](https://github.com/ethereum/go-ethereum/milestone/54?closed=1).
### v1.6.6 2017-06-23
* Fast sync should be more reliable with magnetic disks (https://github.com/ethereum/go-ethereum/pull/14460)
For other minor changes in this release, see the [1.6.6 milestone](https://github.com/ethereum/go-ethereum/milestone/52?closed=1).
### v1.6.4 2017-06-01
 * Fix an account handling regression with badly encoded legacy keyfiles (https://github.com/ethereum/go-ethereum/pull/14565).
### v1.6.3 2017-06-01
 * Fix an account handling regression with badly encoded legacy keyfiles (https://github.com/ethereum/go-ethereum/pull/14565).
### v1.6.2 2017-05-31
For other minor changes in this release, see the [1.6.2 milestone](https://github.com/ethereum/go-ethereum/milestone/49?closed=1).
### v1.6.1 2017-05-04
Highlights of the release are the capability to iterate over a contract's storage entries via the RPC; transitioning [Whisper to protocol v5](https://github.com/ethereum/go-ethereum/wiki/Whisper) along with bundled diagnostics tools; and shorthand connectivity to the Rinkeby test network.
For a detailed rundown, please consult the [1.6.1 milestone](https://github.com/ethereum/go-ethereum/milestone/48?closed=1).
 * Switch Whisper to protocol v5 (https://github.com/ethereum/go-ethereum/pull/14387), ship diagnostic tool (https://github.com/ethereum/go-ethereum/pull/14414).
### v1.6.0 2017-04-14
 * The `--fast` and `--light` flags are deprecated (**still usable**) in favor of `--syncmode=fast` and `--syncmode=light`.
 * The default sync mode is `--syncmode=fast`, for full sync please use `--syncmode=full`.
* The `eth_compileSolidity` RPC method is removed (#3740). See ethereum/EIPs#209 for more information.
* Building go-ethereum now requires Go 1.7 or later (#3808). This enables use of the standard-library package "context", which is now used instead of "golang.org/x/net/context" (#3809).
* Fast sync auto-resumes after deep chain reorganisations (#3743)
* The gas price oracle is now less complicated (#13853).
* The light client answers RPC requests during sync (#3660).
* Light client servers will no longer refuse to talk to other light client servers (#13889).
### v1.5.9 2017-02-13
For a full rundown, please see the [v1.5.9 milestone](https://github.com/ethereum/go-ethereum/milestone/46?closed=1).
The first breaking change is that while previously the `accounts.Manager` (or `AccountManager` on mobile) was a glorified keystore, now it changed its scope to handle `Wallet` objects, which may contain multiple accounts, as well as may be backed by different backends (keystore or hardware). The previous keystore is kept intact, just renamed to `Keystore` within the `keystore` package (arguably a better name and location). If you used the account manager in your own code, a simple swap to the keystore should more or less just work™.
### v1.5.8 2017-02-01
Geth v1.5.8 is a patch release to address bugs and annoyances. For a full rundown of the changes please see the [1.5.8 milestone](https://github.com/ethereum/go-ethereum/milestone/45?closed=1).
- A new developer tool, `cmd/wnode`, allows testing the Whisper v5 protocol. (#3580)
### v1.5.7 2017-01-16
See the [1.5.7 milestone](https://github.com/ethereum/go-ethereum/milestone/44?closed=1) for more details.
- A hang in the light client is resolved (#3568)
### v1.5.6 2017-01-09
- `eth_compileSolidity` once again produces identical results for each compilation #3522 
- accounts/abi handles more Solidity types. #3403 #3464 #3533 
### v1.5.5 2016-12-14
A few data race issues were fixed in the transaction pool (#3412, #3429) that should help with some duplicate nonce allocations during heavy/parallel transaction publishes; and in the miner (#3431, #3430) that were harmless, just found and fixed. The tracking of mined but not yet conformed blocks was reworked to make it nicer and stabler (if by any chance you relied on these logs having a certain format, be advised that they have changed slightly).
The release fixes a bug in the Windows installer that occasionally corrupted the `PATH` environment variable (#3419); and contains a batch of tweaks and fixes for the light client (#3413) and swarm (3421).
As of 13th December, Canonical deprecated Ubuntu Wily and dropped support for building and distributing launchpad PPA packages for that version of their OS. As a result, we had to remove those PPA builds from out build service too (#3439). However, you can still download bundles binaries from our [downloads page](https://geth.ethereum.org/downloads/) which will work on any Linux distribution (based on libc).
Beside the above, a handful of minor patches were also included in theis release. For a full rundown, please see the [1.5.5 milestone](https://github.com/ethereum/go-ethereum/milestone/42?closed=1)  page.
### v1.5.4 2016-11-28
- For the full list of changes, [see the 1.5.4 milestone](https://github.com/ethereum/go-ethereum/milestone/41?closed=1).
### v1.5.2 2016-11-18
For other changes in this release, please see [the 1.5.1 milestone](https://github.com/ethereum/go-ethereum/pulls?q=is%3Apr+milestone%3A1.5.1+is%3Aclosed).
- Geth can now run in light client mode with the `--light` flag. Light client mode syncs
  recent block headers and fetches state values on demand. Note that very few light client
- Whisper v5 PoC code is included in the repository, but not enabled yet.
### v1.5.1 2016-11-17
For other changes in this release, please see [the 1.5.1 milestone](https://github.com/ethereum/go-ethereum/pulls?q=is%3Apr+milestone%3A1.5.1+is%3Aclosed).
- Geth can now run in light client mode with the `--light` flag. Light client mode syncs
  recent block headers and fetches state values on demand. Note that very few light client
- Whisper v5 PoC code is included in the repository, but not enabled yet.
### v1.5.0 2016-11-15
- Geth can now run in light client mode with the `--light` flag. Light client mode syncs
  recent block headers and fetches state values on demand. Note that very few light client
- Whisper v5 PoC code is included in the repository, but not enabled yet.
### v1.4.16 2016-10-06
This release improves block processing performance to work around recent DoS attacks. It also disables the --jitvm A/B test which previously enabled the experimental JIT VM for 10% of geth users.
### v1.4.14 2016-09-28
Note, initial attack blocks may process slower as cold data is loaded from the disk, but the longer Geth runs the less impact such transactions should have.
### v1.4.11 2016-08-18
- Removed eth/61 protocol #2842
### v1.4.10 2016-07-16
Geth 1.4.10 "Return of the ETH" is the `go-ethereum` team's DAO hard-fork implementation. It enables anyone to choose whether they would like to support the DAO hard-fork or oppose it, and take them to their blockchain of choice.
_Please note, fast sync and light clients do not verify state transitions, only perform header validations and PoW checks. As such, a fork unaware client (i.e. non-updated one) will always fast-sync to the longest chain, as it doesn't have the necessary information on what to look for in the headers. Even if you oppose the fork, please update so your client knows what chain to avoid._
### v1.4.8 2016-06-29
This release implements a **soft-fork**. A soft-fork is perfectly compatible with all protocol rules and requires only the consensus of the majority of miners to enact. It is temporary and can be removed/amended at any point in time upon miner consensus. It does not break protocol rules; it does not roll back any executed transactions/blocks; and it does not change any blockchain state outside of the original protocol capabilities.
### v1.4.6 2016-06-06
Geth 1.4.6 "EDGE" aims to solve the synchronization issues resulting from this newly found heterogeneity: it introduces a lot more download concurrency to avoid bottlenecks caused by badly connected remote machines, and also introduces adaptive quality-of-service tuning to make peer selection less aggressive for users with more restricted connectivity.
We'd like to shout out a big thanks to @ellis2323 for the tireless benchmarking and re-benchmarking of our polishes on high end machines and connectivity (reaching 3 hours full sync times and 20 minutes fast sync times) as well as to @JasonCoombs for verifying connectivity and sync stability on extremely high latency satellite links.
- Download state trie concurrently with blockchain during fast sync #2627
- Fast-sync critical-section download failure resiliency #2647
### v1.4.4 2016-05-17
- Skip transaction processing during fast sync (#2574)
### v1.4.3 2016-05-10
Release 1.4 is a major release in the history of Go Ethereum and brings you about roughly 6 months worth of work and less [crashes](http://www.vox.com/2016/5/8/11606554/nerc-rrs-david-attenborough-boaty-mcboatface-explained). This is the final release of the 1.4 series and marks the end of the release candidates.
This document will describe some of the major features included in this release and list most of the minor features. For a full rundown of features and fixes please refer to the [1.4.0 milestone](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A1.4.0+is%3Aclosed), [1.4.1 milestone](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A1.4.1+is%3Aclosed) and [1.4.2 milestone](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A1.4.2+is%3Aclosed).
Geth should be buildable for iOS and Android platforms. While it's certainly not anywhere near feasible to run Geth in a production environment on an iPhone or on an Android device with the current full node implementation, however this will serve as a foundation for future updates, which will include LES (Light Ethereum Subprotocol) capabilities.
- Many, many fixes [other](https://github.com/ethereum/go-ethereum/milestones/1.4) fixes
### v1.4.1 2016-05-04
This document will describe some of the major features included in this release and list most of the minor features. For a full rundown of features and fixes please refer to the [1.4.0 milestone](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A1.4.0+is%3Aclosed) and [1.4.1 milestone](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A1.4.1+is%3Aclosed).
Geth should be buildable for iOS and Android platforms. While it's certainly not anywhere near feasible to run Geth in a production environment on an iPhone or on an Android device with the current full node implementation, however this will serve as a foundation for future updates, which will include LES (Light Ethereum Subprotocol) capabilities.
- Many, many fixes [other](https://github.com/ethereum/go-ethereum/milestones/1.4) fixes
### v1.4.0 2016-04-20
This document will describe some of the major features included in this release and list most of the minor features. For a full rundown of features and fixes please refer to the [1.4 milestone](https://github.com/ethereum/go-ethereum/milestones/1.4.0).
Geth should be buildable for iOS and Android platforms. While it's certainly not anywhere near feasible to run Geth in a production environment on an iPhone or on an Android device with the current full node implementation, however this will serve as a foundation for future updates, which will include LES (Light Ethereum Subprotocol) capabilities.
- Many, many fixes [other](https://github.com/ethereum/go-ethereum/milestones/1.4) fixes
### v1.3.4 2016-02-29
- [EIP-2](https://github.com/ethereum/EIPs/blob/master/EIPS/eip-2.mediawiki): Consensus rules changes:
### v1.3.3 2016-01-05
- Fast sync downloader fix #2097
### v1.3.2 2015-11-25
Removed legalese #1993 
### v1.3.1 2015-11-03
This release is a preliminary release to our 2.0 release is already quite packed with new features, optimisations and fixes. For a full list of changes and fixes see the [1.3.0 milestone](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A1.3.0+is%3Aclosed).
- Ethereum fast sync, eth/63 #1889
More information about the next release can be found on the [milestone 1.3.2](https://github.com/ethereum/go-ethereum/milestones/1.3.2) page.
### v1.2.2 2015-10-02
This release also fixes an issue with clients syncing on eth/62 occasionally dropping older eth/61 peers, though healthy peers will never drop anyone #1866 
### 1.2.1 2015-10-01
This release includes mostly bug fixes, optimisations and improvements. For a full list of changes and fixes see the [1.2.0 milestone](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A1.2.0+is%3Aclosed). Here are the most notable changes:
¹ While we've been running eth/62 for the last month or so untouched and haven't notices issues, a small local environment is very different from the live network. If you experience any sync problems, you can force geth to sync on the previous eth/61 protocol via `--eth=61`.
### v1.0.0 2015-07-29
![Frontier](https://files.gitter.im/ethereum/go-ethereum/private/Yxkm/68747470733a2f2f66696c65732e6769747465722e696d2f657468657265756d2f676f2d657468657265756d2f707269766174652f336d43722f6d617872657364656661756c742e6a70673.jpg)
This is the first major and first live-net version of the go-ethereum client **geth** (1.0.0) and marks a major milestone in the history of Ethereum and the Go Ethereum codebase.
### v0.9.38 2015-07-09
For a list of changes included in this release please see [Frontier RC2](https://github.com/ethereum/go-ethereum/milestones/Frontier%20RC2).
### v0.9.36 2015-07-07
![Frozen](https://files.gitter.im/ethereum/go-ethereum/private/3mCr/maxresdefault.jpg)
For a list of changes included in this release please see [Milestone 0.9.36](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A0.9.36) and [Milestone Frontier](https://github.com/ethereum/go-ethereum/issues?q=milestone%3AFrontier).
### v0.9.34 2015-06-30
For a list of changes included in this release please see [Milestone 0.9.34](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A0.9.34). For the next release please see [Milestone 0.9.36](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A0.9.36)
### v0.9.32 2015-06-23
For a list of changes included in this release please see [Milestone 0.9.32](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A0.9.32). For the next release please see [Milestone 0.9.34](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A0.9.34)
### v0.9.30 2015-06-15
For a list of changes included in this release please see [Milestone 0.9.30](https://github.com/ethereum/go-ethereum/issues?q=milestone%3A0.9.30)
### v0.6.7 2014-09-26
- Messaging API. Previous version didn't follow the correct rules when filtering messages;

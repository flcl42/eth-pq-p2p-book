# Security measures of the `eth` wire protocol (specifications and five clients)

## 1. Scope

Every measure that protects a node speaking the execution-layer `eth` protocol (and the RLPx layer directly
under it) against denial of service, resource exhaustion, amplification, useless/lying/wrong-chain peers,
response mismatch, memory growth and privacy leaks. Sources: `ethereum/devp2p` (`caps/eth.md`, `rlpx.md`,
`caps/snap.md`), the EIPs that changed `eth`, and the code of go-ethereum, Nethermind, Reth, Erigon and Besu.
Research date: 2026-11-27. Raw excerpts: `sources/raw/eth-security/`.

### Commits read

| Repository | Commit | Commit date |
|---|---|---|
| ethereum/devp2p | 277ceb399c15df86efb17d51eb58200c26879784 | 2026-11-20 |
| ethereum/EIPs | 68db81b0a75edb0e16d8f181241f994875eba52d | 2026-11-27 |
| ethereum/go-ethereum | 6fe8b63d41be9218808adb9b25d6b21c55b37b54 | 2026-11-27 |
| NethermindEth/nethermind | 9f7193e51602998742c2dae5bdea6dfc464cfd1e | 2026-11-27 |
| paradigmxyz/reth | 856ba66e1478c880436355f80102a4c99a310180 | 2026-11-26 |
| erigontech/erigon | bb867db342292c231e43a2af319824eb348683a2 | 2026-11-27 |
| hyperledger/besu | b26bf7ff4a1e9158c89b7c2c511485095c2bc406 | 2026-11-27 |

Clones: `sources/_clones/<repo>` (shallow, sparse). Line numbers below refer to these commits.
Abbreviations: G = go-ethereum, N = Nethermind, R = Reth, E = Erigon, B = Besu. "Book" = where the book already
explains the measure (file:line), "not in book" otherwise.

Section order: 1 Scope; 2 Raw facts per client (collected first); 3 What the specifications require; 4 The
measures, grouped by threat (the main part); 5 Timeline; 6 Incidents and research; 7 All measures at a glance;
8 Contradictions with the book; 9 Sources; 10 Not verified.

## 2. Raw facts per client (collected first; the records in section 4 cite these)

### 2.1 go-ethereum (commit 6fe8b63d, 2026-11-27)

Excerpts: `sources/raw/eth-security/code/geth.md`. Paths relative to the repository root.

Handshake (`eth/protocols/eth/handshake.go`)
- `handshakeTimeout = 5 * time.Second` (l.33); on timeout returns `p2p.DiscReadTimeout` (l.124-126).
- `readStatus` (l.67-94) checks, in order: first message must be `StatusMsg` else `errNoStatusMsg` (l.102);
  `msg.Size > maxMessageSize` (10 MiB) -> `errMsgTooLarge` (l.105); `NetworkID` equal else `errNetworkIDMismatch`
  (l.71); `ProtocolVersion == p.version` else `errProtocolVersionMismatch` (l.74); `Genesis` equal else
  `errGenesisMismatch` (l.77); `forkFilter(status.ForkID)` else `errForkIDRejected` (l.80); block range
  `Validate()` else `errInvalidBlockRange` (l.89).
- `BlockRangeUpdatePacket.Validate()` (l.155-163) rejects `EarliestBlock > LatestBlock` and a zero
  `LatestBlockHash` (the second rule is geth-only).
- Disconnect reason for `eth` errors (`p2p/peer_error.go` l.105-122, `discReasonForError`): a returned `DiscReason`
  is used as is (e.g. `DiscReadTimeout` 0x0b on handshake timeout, `DiscTooManyPeers` 0x04, `DiscUselessPeer` 0x03);
  an unwrapped `*peerError` with code `errInvalidMsg` (returned by `p2p.Msg.Decode` on bad RLP and passed up
  unchanged by most `eth` handlers) or the p2p-level `errInvalidMsgCode` -> `DiscProtocolError` (0x02); every other
  error (fork ID rejected, genesis mismatch, the `eth` package's own `errInvalidMsgCode` for 0x01/0x07, tracker
  errors wrapped with `fmt.Errorf`) -> `DiscSubprotocolError` (0x10).
- Slot check after the handshake (`eth/handler.go` l.334-356): non-trusted peers refused with `p2p.DiscTooManyPeers`
  if `h.peers.len() >= h.maxPeers`; during snap sync, peers without a usable `snap` version are refused when
  `all-snp > snp+5` ("Reserve roughly half the slots for usable peers").
- Required-block challenge (`eth/handler.go` l.389-432; `syncChallengeTimeout = 15 * time.Second`, l.68): for each
  configured required block (`--eth.requiredblocks`) geth requests that header; wrong hash or more than one header ->
  drop; timeout -> `removePeer` = `Disconnect(DiscUselessPeer)` (l.461-467); an empty answer is accepted ("Required
  blocks are allowed to be missing if the remote node is not yet synced").

Message size and dispatch (`eth/protocols/eth/protocol.go`, `handler.go`)
- `maxMessageSize = 10 * 1024 * 1024` (protocol.go l.52), checked for every message (handler.go l.275) -> disconnect.
- Handler tables per version (handler.go l.204-264) contain no entry for `NewBlockHashesMsg` (0x01), `NewBlockMsg`
  (0x07) or a second `StatusMsg`: such a message hits `errInvalidMsgCode` (l.308) and the peer is disconnected. Geth
  applies EIP-3675's "remove the handlers" literally: one post-Merge `NewBlock` = disconnect.
- `maxTransactionAnnouncements = 5000` (protocol.go l.55): a `Transactions` (0x02) message with more than 5,000
  items -> "too many transactions" -> disconnect (handlers.go l.689-691). Despite its name it bounds `Transactions`.
- `NewPooledTransactionHashes`: the three lists must have equal length, else disconnect (handlers.go l.616-618,
  636-638). No count limit in the handler itself (only 10 MiB); the fetcher caps per peer (below).
- Transactions and announcements are ignored while the node is not synced (`AcceptTxs()` = `h.synced`,
  handler_eth.go l.55-57; handlers.go l.609, 629, 681, 697).

Serving limits (`eth/protocols/eth/handler.go` l.35-73)
- `softResponseLimit = 2 * 1024 * 1024`, `maxPacketSize = 10 * 1024 * 1024`, `receiptsEnvelopeReserve = 32`.
- `maxHeadersServe = 1024` ("to limit the number of disk lookups"), `maxBodiesServe = 1024`, `maxReceiptsServe =
  1024`, `maxBALsServe = 1024`.
- `maxPooledTxServe = 4096` ("Lookups for unknown hashes do not contribute to the response size, so this number is
  there to bound the work done on requests stuffed with junk hashes"); `maxCellsServe = 4096` lookups per `GetCells`
  and at most `softResponseLimit / 2048` = 1,024 cells per response (handlers.go l.747-749).
- "Soft": loops test `bytes >= softResponseLimit` before appending the next item, so a response may exceed 2 MiB by
  one item (handlers.go l.72, 238, 280, 314, 664, 827).
- Lookup caps: non-contiguous header queries stop after `2*maxHeadersServe` lookups (l.72-73); bodies and eth/69
  receipts after `2*maxBodiesServe` / `2*maxReceiptsServe` hashes (l.238-239, 280).
- `GetBlockHeaders` arithmetic guards: hash mode `next <= current` logs "GetBlockHeaders skip overflow attack"
  (l.116-119); number mode under/overflow checks (l.137, 146); `maxNonCanonical = 100` bounds ancestor walks (l.63).
- Bodies and receipts: serving stops at the first block not held ("stop serving", l.244, 286-291).
- eth/70: per-response limit `maxPacketSize - receiptsEnvelopeReserve - bytes`, sets `lastBlockIncomplete`
  (l.304-347). BALs: unavailable = `rlp.EmptyString` 0x80 (l.830-835).
- Pooled transactions are looked up in the pool only, unknown hashes skipped (l.668-671).

Request/response pairing (`p2p/tracker/tracker.go`, `eth/protocols/eth/dispatcher.go`, `peer.go`)
- Request IDs are random 64-bit: `id := rand.Uint64()` (peer.go l.289, 327, ...).
- Every outgoing request is tracked per peer with expected response code and item count; `tracker.New(cap, id,
  5*time.Minute)` (peer.go l.105): entries expire after 5 minutes.
- `maxTrackedPackets = 10000` per peer ("failsafe ... should never be hit unless an attacker figures out a way to
  spin requests", tracker.go l.37-40) -> `ErrLimitReached`.
- `Fulfil` (tracker.go l.204-228): unknown ID -> `ErrNoMatchingRequest`; wrong response code -> `ErrCodeMismatch`;
  more items than requested -> `ErrTooManyItems`. Every response handler returns these errors (handlers.go l.356,
  388, 534, 555, 711, 799, 851), so the peer is disconnected. Consequence: an unsolicited response, a duplicate
  response, or a response after the 5-minute expiry disconnects the peer.
- The dispatcher also rejects dangling responses (`errDanglingResponse`) and wrong types (dispatcher.go l.304-321); a
  response to a request the local side cancelled is discarded silently (l.204-214).
- `checkBodyItemCounts` rejects bodies whose claimed number of transactions or withdrawals cannot fit in their
  encoded size (`minTxEncodedSize = 1 + 9`, `minWithdrawalEncodedSize = 1 + 3 + 21`, handlers.go l.410-428);
  receipts likewise (`minReceiptEncodedSize = 1 + 4`, l.430-439). This blocks allocation driven by a lying count.
- eth/70 partial receipts (peer.go l.538-651): error on an empty response marked incomplete and on a single empty
  list marked incomplete; `validateBlockReceipts` checks (a) receipts `<= gasUsed/minTxGas`, `minTxGas` fork-dependent
  (`params.TxBaseCost2780` after Amsterdam, `params.TxGas` after Prague, `21000 - 21000/5` after London), and (b)
  accumulated log bytes `<= gasUsed/params.LogDataGas`. Geth uses the header's `gasUsed`, not the per-transaction gas
  limit named in EIP-7975 ("reject if it is larger than gaslimit/8"), and has no per-receipt check.

Transaction propagation (`eth/handler.go`, `eth/protocols/eth/peer.go`, `broadcast.go`)
- `maxKnownTxs = 32768` hashes per peer, random eviction (peer.go l.41).
- `maxQueuedTxs = 4096`, `maxQueuedTxAnns = 4096` per peer; on overflow the oldest are dropped (broadcast.go
  l.81-83, 185-187). `maxTxPacketSize = 100 * 1024` target size of a pack (broadcast.go l.28).
- `txMaxBroadcastSize = 4096`: blob and larger transactions are only announced (handler.go l.62-65, 569-581).
- Push set `ceil(sqrt(len(peers)))` by siphash(self ID, peer ID, sender) with a random 16-byte key (l.750-806). No
  hysteresis is visible in `choosePeers` at this commit.
- Receiving (handler_eth.go l.121-160): a blob transaction pushed in `Transactions` -> "disallowed broadcast blob
  transaction" -> disconnect; in `PooledTransactions`: no sidecar, commitments not matching versioned hashes, blobs
  present on eth/72, or wrong blob count before eth/72 -> disconnect; the same hash twice in one message ->
  "multiple copies of the same hash" -> disconnect.
- `Cells`: more than `params.BlobTxMaxBlobs*kzg4844.CellsPerBlob` = 6 x 128 = 768 cells per transaction ->
  disconnect (handler_eth.go l.105-107).

Transaction fetcher (`eth/fetcher/tx_fetcher.go`)
- `maxTxAnnounces = 4096` unique hashes queued per peer; excess is cut and counted on `txAnnounceDOSMeter`, no
  disconnect (l.40-43, 575-594).
- `maxTxRetrievals = 256`, `maxTxRetrievalSize = 128 * 1024` (by announced sizes), `txArriveTimeout = 500ms`,
  `txGatherSlack = 100ms`, `txFetchTimeout = 5s`, `addTxsBatchSize = 128`, `maxTxUnderpricedSetSize = 32768`,
  `maxTxUnderpricedTimeout = 5min`, `txOnChainCacheLimit = 32768` (l.40-89).
- Blob transactions skip the 500 ms wait: `f.waittime[hash] = f.clock.Now() - mclock.AbsTime(txArriveTimeout)` "for
  blob transactions, skip the wait time since they are only announced" (l.683-690).
- A repeated announcement of the same hash by the same peer is ignored "to prevent malicious peers flip-flopping
  good/bad values" (l.657-662). Announced types the pool does not support are skipped silently (eth/handler.go
  l.240-247; fetcher l.296-298).
- Delivery checks (l.798-850): delivered type != announced type -> `dropPeer`; delivered size differs from the
  announced size by more than 8 bytes -> `dropPeer` ("a few bytes of wiggle-room are tolerated").
- Timeout (l.751-790): undelivered hashes go to other announcers; the peer is not dropped ("We could also penalize
  (Drop), but there's nothing to gain"); its request stays "dangling, but never expire", so with one request in flight
  per peer it is never asked again.
- KZG verification failure or sidecar format error -> `violation` -> rest of the batch discarded, peer dropped
  ("Since KZG verification is computationally expensive, this acts as a defensive measure against potential DoS
  attacks", l.424-429, 933-937).
- Throttle: more than 25 % of a 128-transaction batch refused -> `time.Sleep(200 * time.Millisecond)` in that peer's
  handler (l.458-468), which stalls reading from the peer.
- Underpriced cache filled on `ErrUnderpriced`, `ErrReplaceUnderpriced`, `ErrTxGasPriceTooLow`; `ErrOutOfCapacity` is
  not cached (l.495-506). Other invalid transactions cause no disconnect.

Blob (eth/72) fetching (`eth/fetcher/blob_fetcher.go`, `core/txpool/blobpool/`)
- `blobFetchTimeout = 5s`, `blobAvailabilityTimeout = 2s`, `DefaultFetchProbability = 15` (%),
  `availabilityThreshold = 2`, `maxPayloadRetrievals = 128`, `maxPayloadAnnounces = 4096`, `maxCellRequests = 256`
  per-peer burst refilled every `time.Second / 9` ("Worst case 256 * 6 = 1536 cells (~3 MB)") (l.43-62).
- Unrequested cells are ignored (l.574-576); a conflicting re-delivery -> `DropPeer` (l.588-592).
- Blob buffer (`buffer.go` l.50-62): `bufferLifetime = 2min`, `maxBufferedBytes = 128 MiB`, `maxBufferedPeerBytes =
  16 MiB`; unverifiable extension proofs -> `DropPeer` (l.264-274).
- Blob pool (`blobpool.go` l.66-112): `txMaxSize = 1024 * 1024` incl. blobs; `maxBlobsPerTx = params.BlobTxMaxBlobs`
  = 6; `maxTxsPerAccount = 16` ("to minimize the DoS potential of a private tx cancelling publicly propagated
  blobs"); `getRLPCacheSize = 16 MiB`; `gappedLifetime = 1min`; `maxGapped = 128`.
- Legacy pool: `txSlotSize = 32 * 1024`, `txMaxSize = 4 * txSlotSize` = 128 KiB (legacypool.go l.50-56).

Peer churn (`eth/dropper.go`): `peerDropIntervalMin = 3min`, `peerDropIntervalMax = 7min`, `doNotDropBefore =
10min`, `peerDropThreshold = 0`, `inclusionProtectionFrac = 0.1`, protection categories `RecentFinalized`,
`RecentIncluded`.

Sync (`eth/downloader/`)
- `MaxBlockFetch = 128`, `MaxHeaderFetch = 192`, `MaxReceiptFetch = 256`, `MaxBALFetch = 128`, `maxQueuedHeaders =
  32 * 1024` ("DOS protection") (downloader.go l.44-49).
- `timeoutGracePeriod = 2 * time.Minute`: request in flight longer -> "Peer stalling, dropping"
  (fetchers_concurrent.go l.34, 210-218).
- Adaptive per-peer timeouts (`p2p/msgrate/msgrate.go`): `rttMinEstimate = 2s`, `rttMaxEstimate = 20s`, `ttlScaling
  = 3`, `ttlLimit = 1min`.
- Skeleton sync: header request timeout -> "Header request timed out, dropping peer" (skeleton.go l.846-862);
  headers that do not link by hash to the subchain anchored at the consensus-layer head -> "Invalid skeleton headers"
  -> drop (l.1040-1064).

p2p / RLPx (`p2p/`)
- 16 MiB limit `maxUint24` = 16,777,215 B: `snappy.DecodedLen` is checked before decoding -> `errPlainMessageTooLarge`
  (rlpx.go l.149-155). Header MAC and frame MAC are verified before use (l.170-197).
- `baseProtocolMaxMsgSize = 2 * 1024` for `Hello` (peer.go l.44; transport.go l.204).
- `handshakeTimeout = 5s` for RLPx + Hello (transport.go l.41); `discWriteTimeout = 1s`.
- `pingInterval = 15s`, `frameReadTimeout = 30s`, `frameWriteTimeout = 20s` (server.go l.45-63; peer.go l.48).
- `defaultDialRatio = 3`: `MaxDialedConns = MaxPeers / 3`, `MaxInboundConns = MaxPeers - MaxDialedConns`
  (server.go l.539-556). Default `MaxPeers = 50` (`node/defaults.go` l.74, fetched raw at the same commit) -> 16
  dialed, 34 inbound. `defaultMaxPendingPeers = 50`.
- `inboundThrottleTime = 30s`: one inbound attempt per non-LAN IP per 30 s; `NetRestrict` CIDR allow-list
  (server.go l.945-964).
- `postHandshakeChecks` (l.826-848): `DiscTooManyPeers` (trusted exempt), `DiscAlreadyConnected`, `DiscSelf`.
- New in 2026: browser peers over QUIC/WebTransport with their own budget, `MaxBrowserPeers = 100`,
  `MaxBrowserPeersPerIP = 8` (node/defaults.go l.75-76), and `browserInvalidThrottleTime = 5 * time.Minute`
  reconnection cooldown after an invalid message (server.go l.53-56).
- `p2p.Msg.Decode` uses `rlp.NewStream(msg.Payload, uint64(msg.Size))` (message.go l.55): every declared length is
  checked against the remaining input (`ErrValueTooLarge`); non-canonical sizes and integers are rejected
  (`ErrCanonSize`, `ErrCanonInt`) (rlp/decode.go l.42-53). Lists are kept as `rlp.RawList` (lazy decoding)
  until count checks pass (protocol.go l.110-350).

snap (`eth/protocols/snap/handler.go`): `softResponseLimit = 2 MiB`, and a requested `Bytes` above it is clamped
(handlers.go l.57 etc.); `maxCodeLookups = 1024`, `maxTrieNodeLookups = 1024`, `maxAccessListLookups = 1024`,
`maxTrieNodeTimeSpent = 5s`, `stateLookupSlack = 0.1`; `maxMessageSize = 10 MiB`.

### 2.2 Nethermind (commit 9f7193e5, 2026-11-27)

Excerpts: `sources/raw/eth-security/code/nethermind.md`. Paths below are relative to `src/Nethermind/`.

Timeouts (`Nethermind.Network/Timeouts.cs`, `Nethermind.Synchronization/Timeouts.cs` l.10)
- `Timeouts.Eth = 10 s` (request timeout), `Cleanup = Eth * 1.5` = 15 s, `P2PPing = 3 s`, `P2PHello = 3 s`,
  `Eth62Status = 3 s` (Status must arrive within 3 s: `InitTimeout => Timeouts.Eth62Status`, Eth62ProtocolHandler.cs
  l.85), `Handshake = 3 s`, `Disconnection = 1 s`.

Status validation (`Nethermind.Network/ProtocolValidator.cs` l.81-133)
- Checks network ID (`DisconnectReason.InvalidNetworkId`), genesis (`InvalidGenesis`), then fork ID: missing ->
  `MissingForkId`, invalid -> `InvalidForkId`. All four map to wire reason `BreachOfProtocol` 0x02 ("Chain-identity
  mismatches are protocol breaches so that even static nodes are disconnected from a wrong network",
  `Nethermind.Network.Stats/Model/DisconnectReason.cs`). The node is marked `FailedCompatibilityValidation` and
  `PeerManager` skips it as a dial candidate afterwards (`PeerManager.cs` l.635-640).
- The `vsn` field of Status is *not* compared with the negotiated version: "The negotiated version, not the one the
  peer put in its status - that field is unvalidated, so gating on it would let a peer opt out of fork ID validation
  by claiming an older version" (l.90-91). Difference from geth (which requires equality).
- Optional `ClientIdMatcher` regex on the `Hello` client ID (250 ms regex timeout) -> `ClientFiltered` (l.57-79).
- Any message before Status -> `SubprotocolException` "No StatusMessage received prior to communication"; a second
  Status -> `SubprotocolException` (Eth62ProtocolHandler.cs l.204-219; eth/69 l.99 of Eth69ProtocolHandler.cs).
- `BlockRangeUpdate`: `EarliestBlock > LatestBlock` or zero `LatestBlockHash` -> `InvalidBlockRangeUpdate`
  (-> 0x02) (Eth69ProtocolHandler.cs l.125-136).

Post-Merge block messages (Eth62ProtocolHandler.cs l.117-135)
- After TTD: `NewBlock`/`NewBlockHashes` ignored ("Ignoring Message"); after `FIRST_FINALIZED_BLOCK`
  (`ShouldDisconnectGossipingNodes`): disconnect with `GossipingInPoS` (-> 0x02). This follows EIP-3675 in two
  steps, exactly like the EIP; geth disconnects at once.

Size and decode limits
- RLPx: `SnappyParameters.MaxSnappyLength = 16 MiB` (Rlpx/SnappyParameters.cs l.10); the compressed size and the
  declared Snappy uncompressed length are both checked before decompression, else `BreachOfProtocol` "Max message
  size exceeded" (P2P/ProtocolHandlers/ZeroNettyP2PHandler.cs l.42-57). `Frame.DefaultMaxFrameSize = BlockSize * 64`
  for outgoing chunking.
- No separate 10 MiB inbound `eth` message limit was found; the inbound cap is 16 MiB. Outgoing:
  `SoftOutgoingMessageSizeLimit = 2 MiB`, `HardOutgoingReceiptsMessageSizeLimit = 10 MiB`,
  `HardOutgoingBodiesMessageSizeLimit = 15 MiB` (SyncPeerProtocolHandlerBase.cs l.38-40). (A 15 MiB bodies response
  would exceed geth's and Erigon's 10 MiB inbound limit; whether Nethermind ever sends one depends on the 2 MiB soft
  limit being exceeded by a single huge body.)
- `Hello` limit `BaseProtocolMaxMsgSize = 2 KiB`, at most `MaxCapabilityCount = 64` capabilities ->
  `MessageLimitsBreached` (P2PProtocolHandler.cs l.38-42, 212, 241).
- RLP allocation guard: `RlpLimit.DefaultLimit` = 4 MiB per array ("We shouldn't allocate any single array bigger
  than 4M", Nethermind.Serialization.Rlp/RlpLimit.cs). Per-message item limits via `RlpLimit.For<...>`:
  `NethermindSyncLimits.MaxHashesFetch = 16384` for `Transactions`, `GetPooledTransactions`, eth/68
  `NewPooledTransactionHashes`, `GetReceipts`, `GetCells`, `NewBlockHashes`; `MaxHeaderFetch = 512` for incoming
  `BlockHeaders`; `MaxBodyFetch = 256` for incoming `BlockBodies`; `MaxBodyHashesPerRequest = 1024` for
  `GetBlockBodies`; eth/72 announcements `NewPooledTransactionHashesMessage72.MaxCount = 4096`; transactions per body
  `MaxBlockGas / GasCostOf.TransactionEip2780 + 1` (MaxBlockGas default 1,000,000,000); uncles 2; withdrawals 64,000
  (BlockBodyDecoder.cs l.21-30); logs per receipt bounded by `MaxBlockGas / GasCostOf.Log + 1`.
- A violated `RlpLimit` throws `RlpLimitException` -> `DisconnectReason.MessageLimitsBreached` (-> 0x02, 15 min
  reconnect delay, reputation -10000) (ProtocolHandlerBase.cs l.80-84; ZeroNettyP2PHandler.cs l.193;
  BackgroundTaskSchedulerWrapper.cs l.162). Other RLP decode errors -> `BreachOfProtocol`.
- Unknown message code -> `BreachOfProtocol` "Unknown message type" (ZeroProtocolHandlerBase.cs l.30-38).
- Static and trusted peers are *not* disconnected on exceptions caught in the Netty pipeline (ZeroNettyP2PHandler.cs
  l.186-197).

Request/response pairing
- Request IDs: random 64-bit (`MessageConstants.Random.NextLong()`, V66/Messages/Eth66Message.cs l.12).
- `MessageDictionary` per message type (P2P/MessageDictionary.cs l.22-90): `MaxConcurrentRequest = 32` outstanding
  requests per type ("largely to prevent unexpected OOM"), requests older than `Timeouts.Cleanup` (15 s) expire,
  `ExpiredRequestCacheCapacity = 128` tombstones so that a late response to an expired request is ignored ("we
  don't want to do too much as that decrease number of peers"), the request ID is peeked before decoding and an
  unknown ID -> `SubprotocolException` "Received a response to ... that has not been requested" -> disconnect
  (reason `Exception`, wire 0x10).
- A request waits `Timeouts.Eth` = 10 s; on timeout the request is cancelled and a transfer speed of 0 is recorded
  in node stats (ZeroProtocolHandlerBase.cs l.79-118); no direct disconnect.
- Uncorrelated `PooledTransactions` (unknown request ID) is ignored, not punished ("Uncorrelated
  PooledTransactionsMessage response ignored", V66/Eth66ProtocolHandler.cs l.103-106).
- More bodies than requested -> `BreachOfProtocol` "more block bodies than requested"; header with a hash that does
  not match the request -> `UnexpectedHeaderHash` (SyncPeerProtocolHandlerBase.cs).

Serving limits
- `GetBlockHeaders` asking for more than 1024 headers -> `EthSyncException` "Incoming headers request for more than
  1024 headers" -> `DisconnectReason.EthSyncException` (-> 0x02) (SyncPeerProtocolHandlerBase.cs l.345-348). Skip
  above `int.MaxValue` serves only the first header (l.352-355).
- Bodies: stop at 2 MiB soft or 15 MiB hard; receipts: `MaxReceiptsLookups = 2 * MaxReceiptFetch` = 512 hashes,
  stop at 2 MiB soft or 10 MiB hard; eth/71 `BalResponseSoftLimit = 2 MiB`.
- `GetPooledTransactions`: at most `MaxNumberOfTxsInOneMsg = 256` transactions in a reply, deduplicated, and
  `PooledTransactionsResponseSoftLimit = 2 MiB` for eth/68+ (V65/Eth65ProtocolHandler.cs l.52-66, 139-170).
- `TransactionsMessage.MaxPacketSize = 102400` (100 KiB) target for outgoing transaction packs.
- Serving is skipped when the peer's outbound buffer is full (BackgroundTaskSchedulerWrapper.cs l.142-155).

eth/70 (V70/Eth70ProtocolHandler.cs)
- Requester-side checks on partial receipts: response above `HardOutgoingReceiptsMessageSizeLimit` (10 MiB), more
  receipts than requested, a partial response smaller than `SoftOutgoingMessageSizeLimit / 4` = 512 KiB ("below
  minimum size"), no progress, receipt count vs block transaction count, "Receipt size exceeds transaction gas limit
  allowance" (per-receipt gaslimit/8 as in EIP-7975), "Block receipts size exceeds block gas limit allowance",
  cumulative gas decreasing, gas used mismatches -> all `SubprotocolException` -> disconnect (l.315-840).
  Nethermind is the only client seen that implements all three EIP-7975 checks plus a minimum page size.

Transaction exchange
- `TxFloodController` (V62/TxFloodController.cs), 60 s windows (`_checkInterval`, l.34):
  - a transaction the pool rejects as `AcceptTxResult.Invalid` ("Transaction format is invalid") -> disconnect with
    `InvalidTxReceived` (wire 0x10 `Other`) on the first occurrence in a window (l.92-100);
  - more than 10 rejected transactions per second (averaged over the window) -> "downgraded": about 89 % of later
    `Transactions` and announcement messages from that peer are ignored (`10 < _random.Next(0, 99)`, l.113, 278);
  - more than 100 rejected per second (excluding locally deferred frame transactions) -> disconnect `TxFlooding`
    (-> 0x03 UselessPeer, 15 min delay, -10000) (l.123-130);
  - `InvalidBlobProofs` -> immediate downgrade;
  - pooled-transaction productivity: a sample of `PooledTransactionRequestSampleCapacity = 128` request messages;
    once at least `MinimumPooledTransactionRequests = 4096` hashes were requested, if the share of request messages
    that returned any requested transaction is below `UnproductivePooledTransactionReturnPercent = 8` % minus 3
    standard deviations, the peer is downgraded; after `UnproductivePooledTransactionWindowLimit = 2` such windows in
    a row -> disconnect `TxFlooding` "unproductive pooled transaction announcements" (l.21-25, 200-248). This is the
    only client measure found that punishes a peer for announcing transactions it does not deliver.
- `InboundTransactionBudget` (InboundTransactionBudget.cs l.22-25): decoded-but-not-yet-processed transactions are
  charged per peer `PeerLimit = 16 MiB` and globally `GlobalLimit = 64 MiB`, charge = max(wire bytes, 768 B per
  transaction, 4096 B minimum); over budget -> the message is dropped unprocessed ("inbound byte budget exhausted").
- Blob transaction inside `Transactions` -> disconnect `InvalidTxOrUncle` (-> 0x02) (Eth62ProtocolHandler.cs
  l.309-315).
- eth/68 announcements: the three lists must have equal length else `SubprotocolException`; entries with size <= 0
  or an undecodable type are skipped; announced size above `MaxTxSize` (default 131072) or, for blob types,
  `MaxBlobTxSize` (default 1048576) plus the maximum blob gas per block is not requested (Eth68ProtocolHandler.cs
  l.44-55, 230-250). Requests are split into at most `MaxPooledTransactionHashesPerRequest = 256` hashes.
- Announcement shape cache per peer: "A fixed 8192 entries, allocated on the first announcement. Lossy"
  (`TxShapeAnnouncementsSetsBits = 12`); a delivered transaction whose type or size differs from the announcement -> `SubprotocolException`
  "invalid pooled tx type or size" -> disconnect. Exact size match required (a geth-style blob size estimate is also
  accepted), no 8-byte slack (l.449-495).
- `RetryCache` (Nethermind.TxPool/RetryCache.cs l.23-31): `DefaultTimeoutMs = 3500` before another announcer is
  asked, `DefaultMaxRetryRequests = 4`, `DefaultMaxPendingResourcesPerHandler = 4096`.
- Known-hash cache per peer: `TransactionHashCache` with process-wide capacity `4 * MemoryAllowance.MemPoolSize`
  (SyncPeerProtocolHandlerBase.cs); pool `HashCacheSize = 131072` (ITxPoolConfig.cs).
- Propagation policy (Nethermind.TxPool/TxBroadcaster.cs): transactions received from peers are *announced only*,
  to all peers, in batches every 1 s (`NotifyAllPeers(_txsToSend, false)`, l.377; timer 1000 ms l.98). Locally
  submitted transactions are pushed in full to every peer (`NotifyPeersAboutLocalTx`, l.133, 456-474) if
  `CanBeBroadcast()`: not a blob transaction and at most `MaxSizeOfTxForBroadcast = 4.KiB` (TransactionExtensions.cs
  l.20, 148); otherwise announced. Persistent local transactions are re-broadcast on each new head
  (`PeerNotificationThreshold = 5` %).
- eth/72: `MaxCellsRequestHashes = 64` (requests beyond are truncated when serving), `SoftCellsResponseBytes = 2 MiB`,
  `MaxCellsMessageBytes = 10 MiB`; free-rider rule: cell requests above `RequestToAnnouncementRatioThreshold = 5` x
  announcements plus a burst of 64 (refill 16/s), after a 60 s warm-up -> disconnect `UselessPeer` (V72/
  Eth72ProtocolHandler.cs l.76-96, 700-733); `CellServeTokenBucket` limits serving work (burst 8 x max cells per tx,
  refill 1/4 of that per second).

Reputation and connection policy (`Nethermind.Network.Stats/StatsParameters.cs`, `NodeStatsLight.cs`)
- Local disconnect reasons -> (reconnect delay, reputation): `ReceiveMessageTimeout` (5 min, 0), `PeerRefreshFailed`
  (5 min, -500), `Other` (0, -200), `UnexpectedIdentity`, `IncompatibleP2PVersion`, `UselessPeer`, `TxFlooding`,
  `BreachOfProtocol`, `MessageLimitsBreached` (15 min, -10000 each). Remote reasons: `ClientQuitting` (5 min, -1000),
  `TooManyPeers` (1 min, -300), `AlreadyConnected` (0, -10000), and the "very bad" ones as above. Events:
  `ConnectionFailed` (5 min, -1000), `SyncInitFailed` (-300), `SyncFailed` (-500); positive: `HandshakeCompleted` +10,
  `P2PInitialized` +10, `Eth62Initialized` +20, `SyncStarted` +1000, discovery ping/neighbours in +500.
- Escalating delays after repeated failed connections or disconnects: 100, 200, 500 ms, 1, 2, 5, 10, 15, 30, 60 s,
  5 min.
- Reputation is "mostly based on EthereumJ impl" (NodeStatsLight.cs l.18); current = persisted/2 + session score.
- Fine-grained local reasons that are not in the table (e.g. `InvalidForkId`, `GossipingInPoS`) get no reconnect delay
  from it and the `Other` score (-200); chain mismatches are handled by `FailedCompatibilityValidation` instead.
- Peer limits: `MaxActivePeers = 50` (INetworkConfig.cs l.75); inbound sessions above `MaxActivePeers +
  MaxActivePeerMargin` (margin 10) -> `HardLimitTooManyPeers`; after Hello, peers above `MaxActivePeers` ->
  `TooManyPeers` (static/trusted exempt) (PeerManager.cs l.126, 975-1012, 1335-1350). No inbound/outbound ratio was
  found.
- Recent-IP filter (`Nethermind.Network.Core/NodeFilter.cs` l.20, 53; `RlpxHost.cs` l.457): one inbound connection
  per IP *bucket* per 5 minutes (`DefaultTimeoutMs = 5 min`), buckets IPv4 /24 and IPv6 /64 by default
  (`FilterPeersBySameSubnet = true`), cache size `max(4, 4 x MaxActivePeers)`; static and trusted peers bypass it.
- Sync peer pool (`Nethermind.Synchronization/Peers/SyncPeerPool.cs`): `ReportBreachOfProtocol` records
  `SyncFailed` and disconnects (l.110-121); weak peers are put to sleep after `PeerInfo.SleepThreshold = 2`; every
  30 s, if the pool is full, `DropWorstPeer` disconnects one peer chosen by lowest head number, then lowest TD, then
  highest latency (`DisconnectReason.DropWorstPeer` -> 0x04) (l.525-622).
- Sync punishments: invalid headers (`InvalidHeader`, `InconsistentHeaderBatch`, `HeaderResponseTooLong`,
  `UnexpectedParentHeader`), invalid bodies (`InvalidTxOrUncle`), invalid receipts root, "withheld block access list"
  -> disconnect via `ReportBreachOfProtocol` (Blocks/BlockDownloader.cs, FastBlocks/*.cs).

### 2.3 Erigon (commit bb867db3, 2026-11-27)

Excerpts: `sources/raw/eth-security/code/erigon.md`. Erigon runs devp2p in a "sentry" component (a geth fork of
`p2p/`) that forwards raw `eth` messages over gRPC to the execution core and the txpool.

- Versions: `ETH68`-`ETH71` (`p2p/protocols/eth/protocol.go` l.36-47); no eth/72 at this commit.
  `maxMessageSize = 10 * 1024 * 1024` (l.55-57).
- Handshake (`p2p/sentry/eth_handshake.go`): first message must be Status, size <= 10 MiB, decodable (else
  `DiscProtocolError`); `checkCompatibility`: network ID equal, `protocolVersion` between `minVersion` and the sentry's
  version (a range, not equality), genesis equal, fork filter; eth/69 block range validated; any mismatch ->
  `DiscUselessPeer` (0x03) (l.33-95). `handshakeTimeout = 5 * time.Second` -> `DiscReadTimeout`
  (sentry_grpc_server.go l.64).
- Message loop (`p2p/sentry/sentry_grpc_server.go` l.460-665): `msg.Size > 10 MiB` -> `DiscSubprotocolError`; a second
  Status -> `DiscSubprotocolError`; on eth/69+ any `NewBlockHashes`/`NewBlock` -> `DiscSubprotocolError` ("deprecated
  block announcement"); unknown code -> `DiscSubprotocolError`.
- Rate limits per peer (l.387-451): `blockAnnouncementsRate = 10`/s, burst 30 for `NewBlock`, `NewBlockHashes` and
  `BlockRangeUpdate` ("sustained block announcement floods disconnect the peer, excess range updates are dropped");
  `NewBlockHashes` capped at `maxBlockHashesPerMsg = 4096` entries and `maxNewBlockHashesBytes = 4096 * 48`;
  `headerRequestsRate = 10`/s burst 30 for incoming `GetBlockHeaders` (the read loop waits; no disconnect).
- `maxPermitsPerPeer = 4` outstanding requests per peer, tracked by deadlines (l.70, 1099-1139).
- Outbound queue per peer: `peerTasksQueueSize = 32`, `peerTasksByteLimit = 16 MiB`; oldest tasks dropped when full
  (l.71-75, 300-325).
- Serving (`p2p/protocols/eth/handler.go` l.30-73): `softResponseLimit = 2 MiB` ("soft, per-block-boundary limit:
  once the running total exceeds this threshold the server stops adding more blocks, but the current block is still
  included in full"), `Eth70ResponseSizeLimit = maxMessageSize - 512`, `MaxHeadersServe = 1024`, `MaxBodiesServe =
  1024`, `maxReceiptsServe = 1024`, `MaxBlockAccessListsServe = 1024`, and `MaxBlockAccessListsRegenerate = 32`:
  Erigon re-executes blocks to regenerate BALs it does not store, at most 32 per request ("the response is truncated
  at the budget"). Header loop identical to geth (`2*MaxHeadersServe` lookups, `maxNonCanonical = 100`).
- Penalties: only one kind, `PenaltyKind_Kick` -> `removePeer(..., DiscRequested)` (sentry_grpc_server.go l.1052-1057;
  multi-client "TODO: Extend penalty kinds"). No reputation score or ban list was found.
- Sync fetcher (`execution/p2p/`): random request IDs (`rand.Uint64`), responses filtered by peer and request ID
  (non-matching responses are ignored, not punished), `responseTimeout = 10s`, `maxRetries = 1`
  (fetcher_config.go l.23-29). `PenalizingFetcher` kicks for `ErrTooManyHeaders`, non-sequential header numbers or
  hashes, `ErrUnexpectedHeaderHash`, `ErrTooManyBodies`, `ErrMissingBodies`, body not matching header, invalid body RLP.
- Transaction pool fetch (`txnprovider/txpool/fetch.go`): `txFetchTimeout = 5s`, `maxAlternatesPerPeer = 4096` ("as
  geth's maxTxAnnounces does"), `maxFetchRequests = 64 * 1024`, `maxRetryRequestsPerPeer = 8`, retry request IDs
  start at `initialRequestID = 1` (sequential, not random) (l.50-85). An announcement with more than 4096 hashes
  (`maxHashesPerMsg`) -> kick; malformed announcement/request/response -> kick; blob transaction in `Transactions` ->
  kick; delivered type differs or size differs by more than `announcedSizeSlack = 8` bytes -> kick (one-shot check,
  "so the same announcement can't be replayed"); sidecar commitments not matching versioned hashes -> kick
  (l.695-760, 1020-1215). No request-ID check on the `PooledTransactions` path was found: a response is processed like
  a broadcast (only retry slots are freed by matching IDs).
- `GetPooledTransactions` serving: "limit to max 256 transactions in a reply", reply truncated at `p2pTxPacketLimit
  = 100 * 1024` (fetch.go l.1096-1115; send.go l.54).
- Propagation (`txnprovider/txpool/pool.go` l.3090-3140): remote transactions without blobs and smaller than
  `txMaxBroadcastSize = 4 * 1024` are pushed to `remoteTxnsBroadcastMaxPeers = 3` random peers and announced to 6;
  local transactions without blobs (no size limit) are pushed to `localTxnsBroadcastMaxPeers = 10` and announced to
  20. Erigon does not announce to all peers. No per-peer known-transaction cache was found in sentry or txpool
  (`SendMessageToRandomPeers`).
- p2p server (`p2p/server.go`, geth fork): `defaultDialRatio = 3`, `inboundThrottleTime = 30s`, `NetRestrict`,
  `frameReadTimeout = 30s`, `frameWriteTimeout = 20s`, `pingInterval = 15s`, `baseProtocolMaxMsgSize = 2 KiB`,
  RLPx `handshakeTimeout = 5s`. Defaults (`node/nodecfg/defaults.go` l.52-53 at the same commit, fetched raw):
  `MaxPeers = 64`, `MaxPendingPeers = 1000`.

### 2.4 Reth (commit 856ba66e, 2026-11-26)

Excerpts: `sources/raw/eth-security/code/reth.md`. Paths relative to `crates/net/` unless noted.

Message and frame limits
- `MAX_MESSAGE_SIZE = 10 * 1024 * 1024` (eth-wire-types/src/message.rs l.30), checked on every `eth` message
  (`EthStreamError::MessageTooBig`, eth-wire/src/ethstream.rs l.163-164) and on the Status message
  (eth-wire/src/handshake.rs l.110).
- `MAX_PAYLOAD_SIZE = 16 * 1024 * 1024` uncompressed for any p2p message; the Snappy length
  (`snap::raw::decompress_len`) is read before decompression (eth-wire/src/p2pstream.rs l.37, 147-153, 661).
  ECIES: `MAX_INITIAL_HANDSHAKE_SIZE = 2048`, `MAX_FRAME_SIZE = (1 << 24) - 1` (ecies/src/codec.rs l.11-14).
- `TX_MEMORY_BUDGET_MULTIPLIER = 2`: decoding of `Transactions` and `PooledTransactions` stops once the in-memory
  size of decoded transactions exceeds 2 x 10 MiB; the rest is "silently dropped" (message.rs l.32-39;
  ethstream.rs l.179).
- p2p keep-alive: `PING_INTERVAL = 60s`, `PING_TIMEOUT = 15s`, `HANDSHAKE_TIMEOUT = 10s` (used for Hello and Status),
  and an incoming-ping token bucket `PING_TOKEN_BUCKET_CAPACITY = 5`, refilled 1 per second; more pings ->
  `P2PStreamError::TooManyPings` (p2pstream.rs l.65-76, 444-470, 638-639). Only Reth rate-limits `Ping`.
- eth/snap multiplexer: `MAX_MUX_IN_BUFFER_BYTES = 32 MiB`, `MAX_HANDSHAKE_SATELLITE_BYTES = 256 KiB`,
  `MAX_HANDSHAKE_SATELLITE_MESSAGES = 64`, `MAX_INBOUND_MESSAGES_PER_POLL = 32` (eth-wire/src/multiplex.rs
  l.1069-1087).

Handshake (eth-wire/src/handshake.rs l.100-200)
- Checks genesis (`MismatchedGenesis`), protocol version equality (`MismatchedProtocolVersion`), chain/network ID
  (`MismatchedChain`), for pre-eth/69 Status a total difficulty of at most 160 bits
  (`TotalDifficultyBitLenTooLarge`), the fork filter (`InvalidFork`), and for eth/69 `earliest > latest`
  (`EarliestBlockGreaterThanLatestBlock`) and a zero block hash (`BlockhashZero`).
- Consequences (network/src/error.rs l.108-245): every handshake error except `NoResponse` and `InvalidFork` "merits
  discovery ban" and is a fatal protocol error; `InvalidFork` is not fatal ("the node can come back online with an
  updated version any time") and gets `BackoffKind::Medium`.

Session (network/src/session/active.rs, network-types/src/session/config.rs)
- Request IDs are matched against `inflight_requests`; an unsolicited or mismatched response is a bad message ->
  disconnect `DisconnectReason::ProtocolBreach` (0x02) (test `test_unsolicited_response_disconnects_with_protocol_
  breach`, active.rs l.1653-1670; handling l.970-995). A second Status -> `BadMessage` (l.321).
- Adaptive request timeout: starts at `INITIAL_REQUEST_TIMEOUT = 20s`, adapts to 3 x RTT (`TIMEOUT_SCALING = 3`,
  `SAMPLE_IMPACT = 0.1`) within `MINIMUM_TIMEOUT = 2s` .. `MAXIMUM_TIMEOUT = 20s` (active.rs l.61-71). A timed-out
  request is failed internally (`RequestError::Timeout`, reputation `Timeout`); if no response arrives within
  `PROTOCOL_BREACH_REQUEST_TIMEOUT = 2 min` the session is closed as a protocol violation (l.740-760).
- `PENDING_SESSION_TIMEOUT = 20s` for an unauthenticated session.
- Backpressure: `MAX_QUEUED_OUTGOING_RESPONSES = 4` ("this targets 10MB (4+1 * 2MB) of outgoing response data ...
  the session should prioritize message flushing before reading any more messages from the remote peer, throttling
  the peer"); `RECEIVE_MESSAGE_BUDGET = 16` messages per poll; `MAX_QUEUED_BROADCAST_ITEMS = 4096` (l.73-104).
- `BlockRangeUpdate`: `earliest > latest` or zero hash -> `BadMessage` -> `ProtocolBreach` (l.413-433).
- Invalid `Cells` responses (`validate_response`) -> bad message (l.398-410).
- `NewBlock`/`NewBlockHashes` are decoded and forwarded; the default `ProofOfStakeBlockImport` ignores them (empty
  `on_new_block`, network/src/import.rs l.89-92). No disconnect for post-Merge block messages was found.

Serving (network/src/eth_requests.rs l.50-120)
- `MAX_HEADERS_SERVE = 1024`, `MAX_BODIES_SERVE = 1024`, `MAX_RECEIPTS_SERVE = 1024`, `MAX_BLOCK_ACCESS_LISTS_SERVE
  = 1024`, `MAX_CELLS_SERVE = 1024`, `SOFT_RESPONSE_LIMIT = 2 MiB`; snap/2 range requests limited to
  `MAX_CONCURRENT_STATE_RANGE_REQUESTS = 2` with a queue of 16 and a 500 ms queue timeout. Header loop uses
  `checked_add`/`checked_sub` against skip overflow (l.200-216). Receipts: whole blocks until the soft limit, the
  crossing block may be cut with `lastBlockIncomplete` only if it would overflow the message (l.326-390).
- `GetPooledTransactions` requests are truncated to `SOFT_LIMIT_COUNT_HASHES_IN_GET_POOLED_TRANSACTIONS_REQUEST = 256`
  hashes, response soft limit 2 MiB; no pooled transactions are served to peers the propagation policy excludes
  (transactions/mod.rs l.1150-1172).

Transactions (network/src/transactions/)
- `DEFAULT_MAX_COUNT_TRANSACTIONS_SEEN_BY_PEER = 10 * 1024 / 32` = 320 hashes per peer (constants.rs l.37) - far
  smaller than geth's 32,768.
- `DEFAULT_MAX_COUNT_BAD_IMPORTS = 3200` hashes (100 KiB) remembered as bad; `DEFAULT_MAX_COUNT_PENDING_POOL_IMPORTS =
  4096`; `DEFAULT_MAX_BYTE_SIZE_PENDING_POOL_IMPORTS = 256 MiB`; `DEFAULT_TX_MANAGER_CHANNEL_MEMORY_LIMIT_BYTES =
  1 GiB` (events dropped when exhausted) (constants.rs l.34-64).
- Fetcher (constants.rs l.67-150; fetcher.rs l.1-50): `SOFT_LIMIT_COUNT_HASHES_IN_GET_POOLED_TRANSACTIONS_REQUEST =
  256`; request packing limit 128 KiB ("fetches at most about one blob transaction and doesn't hog the connection");
  `DEFAULT_MAX_COUNT_CONCURRENT_REQUESTS = 130` (30 + 100 peers); `DEFAULT_MAX_COUNT_CONCURRENT_REQUESTS_PER_PEER = 1`;
  `DEFAULT_MAX_CAPACITY_CACHE_PENDING_FETCH = 25,600` hashes ("the peer tracking the most hashes gives up its oldest
  pending hash, so a group of peers flooding the fetcher evicts its own hashes rather than everyone else's");
  `DEFAULT_MAX_COUNT_ANNOUNCED_HASHES_PER_PEER = 4096`; `MAX_COUNT_CANDIDATE_PEERS_PER_HASH = 8`;
  `MAX_FETCH_ATTEMPTS_PER_HASH = 16`; 4 eager candidates. No arrival wait: "the fetcher does not run any timers";
  timeouts come from the session. Skipped hashes before the last delivered one drop the peer as candidate; a peer
  that delivered less than half of a request loses the tail.
- Unsolicited transactions inside a `PooledTransactions` response -> `report_peer` `BadTransactions` (fetcher.rs
  l.835-852).
- No check of delivered type/size against the eth/68 announcement was found in the fetcher.
- Announcement handling (mod.rs l.700-810): empty announcement -> `BadAnnouncement`; malformed (list length
  mismatch) -> `BadAnnouncement`; duplicates inside one message -> `BadAnnouncement`; hashes already seen from this
  peer -> `AlreadySeenTransaction` (weight 0 by default); default filter `StrictEthAnnouncementFilter` =
  `TypedStrictFilter`: an unknown type byte -> reject and penalize (config.rs l.329-356).
- Bad imports (mod.rs l.595-640): consensus-invalid transactions (chain ID mismatch, unsupported type, blob errors,
  ...) -> `BadTransactions` and the hash cached in `bad_imports`; ignored while syncing; bad blob sidecars penalize
  but are not cached ("The transaction may be valid - only the sidecar from this peer was wrong").
- Blob transaction in a `Transactions` broadcast -> `BadTransactions` (mod.rs l.1340-1356). On eth/72, blob
  transactions in `PooledTransactions` are dropped because Reth has not implemented cell fetching (l.1448-1465).
- Propagation: `TransactionPropagationMode::Sqrt` = `round(sqrt(peers))` full, the rest hashes (config.rs l.85-105);
  `is_broadcastable_in_full()` excludes only EIP-4844 transactions (reth-core `primitives-traits/src/transaction/
  signed.rs` l.53-56 at rev 15c627da). Reth has no 4 KiB size rule: transactions up to the pool limit
  (`DEFAULT_MAX_TX_INPUT_BYTES = 4 * TX_SLOT_BYTE_SIZE` = 128 KB, transaction-pool/src/validate/constants.rs l.12)
  are pushed in full. Pack size `DEFAULT_SOFT_LIMIT_BYTE_SIZE_TRANSACTIONS_BROADCAST_MESSAGE = 128 KiB`.

Reputation and peers (network-types/src/peers/reputation.rs, config.rs; network/src/peers.rs)
- `REPUTATION_UNIT = -1024`; `BANNED_REPUTATION = 50 * REPUTATION_UNIT` = -51,200; default weights: `BadMessage`,
  `BadBlock`, `BadTransactions` = -16,384; `Timeout` = -4,096; `Dropped` (remote disconnect) = -4,096;
  `FailedToConnect` = -25,600; `BadAnnouncement` = -1,024 ("todo: current value is a hint"); `AlreadySeenTransaction`
  = 0; `BadProtocol` = `i32::MIN` (instant ban). Four bad-transaction reports (-65,536) cross the ban threshold.
- Trusted and static peers: exempt from `Dropped`, `BadAnnouncement`, `Timeout`, `AlreadySeenTransaction`; other
  changes capped at `MAX_TRUSTED_PEER_REPUTATION_CHANGE = 2 * REPUTATION_UNIT` (peers.rs l.612-668).
- Ban: `ban_duration = 12 h` (config.rs l.203); a ban disconnects with `DisconnectRequested` and bans the peer ID
  (and IP for some cases) until expiry.
- Backoff: low 30 s, medium 3 min, high 15 min, max 1 h, `max_backoff_count = 5` (config.rs l.78-90, 152, 210).
- Connections: `DEFAULT_MAX_COUNT_PEERS_OUTBOUND = 100`, `DEFAULT_MAX_COUNT_PEERS_INBOUND = 30`,
  `DEFAULT_MAX_COUNT_CONCURRENT_OUTBOUND_DIALS = 30`, `INBOUND_IP_THROTTLE_DURATION = 30s` (one inbound attempt
  per IP per 30 s, `MAX_INCOMING_IP_THROTTLE_ENTRIES = 16,384`), `ip_filter` (netrestrict), ban list checked on
  every inbound connection (config.rs l.14-25; peers.rs l.49, 355-415). Note the inverted ratio: Reth allows more
  outbound than inbound peers by default.
- Rotation: `DEFAULT_PEER_ROTATION_INTERVAL = 5 min` (jitter 3-7 min, "matching geth's peer dropper"),
  `PEER_ROTATION_MIN_UPTIME = 10 min` (config.rs l.118-125).
- `enforce_enr_fork_id` (default false): optionally require a verified ENR fork ID before adding discovered peers.
- `budget.rs` constants (`DEFAULT_BUDGET_TRY_DRAIN_STREAM = 10` etc.) are task-scheduling fairness budgets inside
  the node, not per-peer rate limits.

### 2.5 Besu (commit b26bf7ff, 2026-11-27)

Excerpts: `sources/raw/eth-security/code/besu.md`. `E` = `ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/
eth`, `P` = `ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p`.

Configuration (`E/EthProtocolConfiguration.java` l.24-34)
- `DEFAULT_MAX_MESSAGE_SIZE = 10 MiB`; `DEFAULT_MAX_TRANSACTIONS_MESSAGE_SIZE = 1 MiB`; serving caps
  `DEFAULT_MAX_GET_BLOCK_HEADERS = 512`, `DEFAULT_MAX_GET_BLOCK_BODIES = 128`, `DEFAULT_MAX_GET_BLOCK_ACCESS_LISTS =
  128`, `DEFAULT_MAX_GET_RECEIPTS = 256`, `DEFAULT_MAX_GET_POOLED_TRANSACTIONS = 256`; `DEFAULT_MAX_TRANSACTIONS_PER_
  MESSAGE = 4096`; `DEFAULT_MAX_ANNOUNCEMENTS_PER_MESSAGE = 4096`; the maximum `NewPooledTransactionHashes` size is
  derived from the count limit "so the size and count limits can never disagree" (l.49-57).

RLPx (`P/`)
- `LENGTH_MAX_MESSAGE_FRAME = 0xFFFFFF`; Snappy uncompressed length read before decompression, `>= 0xFFFFFF` ->
  `FramingException` (rlpx/framing/Framer.java l.325-337; RlpxFrameConstants.java l.21).
- After Hello, any message above `maxMessageSize` (10 MiB, `RlpxConfiguration.DEFAULT_MAX_MESSAGE_SIZE`) -> disconnect;
  Hello limited to `MAX_HELLO_MESSAGE_SIZE = 2 KiB` (rlpx/connections/netty/DeFramer.java l.66, 133-162).
- Keep-alive: `IdleStateHandler(15, 0, 0)`; after 15 s without inbound data a `Ping` is sent; if the next idle event
  comes while a pong is outstanding -> disconnect `TIMEOUT` (DeFramer.java l.247; WireKeepAlive.java l.44-70).
- `PendingInboundConnectionLimiter`: at most one pending inbound handshake per source (IPv4 address or IPv6 /64;
  local addresses exempt) and a global pending maximum (l.35-110). Connect timeout `TIMEOUT_SECONDS = 10`.
- Denylist (`P/network/PeerDenylistManager.java`, `DefaultP2PNetwork.java` l.654): peers disconnected locally for any
  0x02 breach reason, `INCOMPATIBLE_P2P_PROTOCOL_VERSION`, mismatched network ID or genesis, null/local/unexpected
  ID are added to a 500-entry LRU denylist (no time expiry; "maintained" static peers exempt). A fork-ID mismatch is
  not denylisted.
- Disconnect reasons (`P/rlpx/wire/messages/DisconnectMessage.java` l.111-156): fine-grained names mapped to wire
  codes, e.g. `BREACH_OF_PROTOCOL_UNSOLICITED_MESSAGE_RECEIVED`, `..._MALFORMED_MESSAGE_RECEIVED`,
  `..._NON_SEQUENTIAL_HEADERS`, `..._INVALID_BLOCK`, `..._INVALID_HEADERS` (0x02); `USELESS_PEER_*` (0x03);
  `TIMEOUT` (0x0b); `SUBPROTOCOL_TRIGGERED_MISMATCHED_NETWORK/FORKID/GENESIS_HASH/UNPARSABLE_STATUS/POW_DIFFICULTY/
  POW_BLOCKS/INVALID_STATUS_MESSAGE/INVALID_BLOCK_RANGE` (0x10); and the non-standard **0x0f**
  `INVALID_RECEIPT_RECEIVED` / `INVALID_FIRST_BLOCK_RECEIPT_INDEX` (code 0x0f is not in `rlpx.md`).

Status and message dispatch (`E/manager/EthProtocolManager.java`)
- Any message before Status -> `BREACH_OF_PROTOCOL_RECEIVED_OTHER_MESSAGE_BEFORE_STATUS` (l.258-273).
- Status checks (l.418-482): network ID, fork ID (`forkIdManager.peerCheck`), genesis, `MergePeerFilter.disconnectIfPoW`
  (a peer whose Status TD exceeds the terminal total difficulty -> `SUBPROTOCOL_TRIGGERED_POW_DIFFICULTY`), eth/69
  block range valid with the best hash (`isValidEth69Status`); unparsable Status -> `..._UNPARSABLE_STATUS` ("Parsing
  errors can happen when clients broadcast network ids outside the int range"). No check of `vsn` against the
  negotiated version was seen.
- Status must arrive within 20 s: pre-Status connections sit in an `incompleteConnections` cache
  (`expireAfterWrite(Duration.ofSeconds(20L))`, maximum `max(2 x peerUpperBound, 10)`); eviction closes the
  connection with `TIMEOUT` (EthPeers.java l.96-108, 163-170, 815-835).
- Post-Merge: once a finalized block is known, any `NewBlock`/`NewBlockHashes` -> `SUBPROTOCOL_TRIGGERED_POW_BLOCKS`
  (0x10) (MergePeerFilter.java; EthProtocolManager.java l.276-285).
- A response message when no request of that type is outstanding -> `BREACH_OF_PROTOCOL_UNSOLICITED_MESSAGE_RECEIVED`
  (EthPeer.java l.411-415; EthProtocolManager.java l.289-296). RLP errors -> `..._MALFORMED_MESSAGE_RECEIVED`;
  decompression failure -> the same (l.309-336).
- Request IDs: sequential per peer and message type, starting at 1 ("some clients have issues encoding zero",
  RequestManager.java l.40-41, 64). A response with a request ID not in `responseStreams` (while some request is
  outstanding) is recorded as a useless response ("Consider incorrect requestIds to be a useless response; too many of
  these and we will disconnect", l.80-82).

Reputation (`E/manager/PeerReputation.java` l.36-49)
- Initial score 100, maximum 150; `TIMEOUT_THRESHOLD = 5` timeouts per (protocol, request code) -> disconnect
  `TIMEOUT` (score -10), otherwise -1 per timeout; `USELESS_RESPONSE_THRESHOLD = 5` useless responses within
  `USELESS_RESPONSE_WINDOW_IN_MILLIS` = 1 min -> disconnect `USELESS_PEER_USELESS_RESPONSES` (score -10), else -1;
  useful response +1. Peers above `USEFULL_PEER_SCORE_THRESHOLD = 102` are logged as useful; `MOST_USEFUL_PEER` orders
  by score then chain height, used to pick which peer to replace (EthPeers.java l.79-90, 858-905).
- Peer task timeout `DEFAULT_P2P_PEER_TASK_TIMEOUT = 5s` (`P/config/NetworkingConfiguration.java` l.28).
- Validation results (`E/manager/peertask/PeerTaskValidationResponse.java` l.22-28): `TOO_MANY_RESULTS_RETURNED`,
  `RESULTS_DO_NOT_MATCH_QUERY` (useless response), `NON_SEQUENTIAL_HEADERS_RETURNED` (disconnect 0x02),
  `INVALID_RECEIPT_RETURNED` (disconnect 0x0f). `MalformedRlpFromPeerException` -> disconnect
  `BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED` (PeerTaskExecutor.java l.215-222).

Serving (`E/manager/EthServer.java` l.75-200)
- Responses are bounded by `maxMessageSize` (10 MiB), not by a 2 MiB soft limit, and by the count caps above; the
  requested count is clamped (`Math.min(requestLimit, getHeaders.maxHeaders())`), not punished.

eth/70 (`E/manager/peertask/task/GetSyncReceiptsFromPeerTask.java` l.205-262)
- Receipts per block must not exceed the block's transaction count; complete lists must match `receipts-root`;
  partial list: each receipt at most `txGasLimitUpperBound / 8` bytes and the cumulative size at most `gasLimit / 8`
  of the block -> else `INVALID_RECEIPT_RETURNED` (disconnect, code 0x0f). (Besu uses an upper bound of the
  transaction gas limit, not each transaction's own limit.)

Transactions (`E/transactions/`)
- `Transactions` message above `maxTransactionsMessageSize` (1 MiB) -> disconnect
  `BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED` (TransactionsMessageHandler.java l.55-65); oversized or malformed
  `NewPooledTransactionHashes` likewise (NewPooledTransactionHashesMessageHandler.java l.60-88); more than 4096
  announcements per message is rejected when decoding (`pendingTransactionAnnouncements(maxAnnouncementsPerMessage)`).
- Queued transaction messages older than `DEFAULT_TX_MSG_KEEP_ALIVE = 60` s are dropped unprocessed
  (NewPooledTransactionHashesMessageProcessor.java l.75-100; TransactionPoolConfiguration.java l.42).
- `DEFAULT_MAX_TRACKED_SEEN_TXS = 300,000`, `DEFAULT_MAX_SEND_QUEUE_SIZE_PER_PEER = 100,000`, pool
  `DEFAULT_TX_POOL_MAX_TX_BYTES = 128 * 1024`, `DEFAULT_MAX_FUTURE_BY_SENDER = 200`, layered pool capacity 75 MB,
  `DEFAULT_BLOB_PRICE_BUMP = 100` % (TransactionPoolConfiguration.java l.42-114).
- Fetching: `MAX_HASHES = 256` per `GetPooledTransactions` request, bounded by `maxTransactionsMessageSize`
  (BufferedGetPooledTransactionsFromPeerFetcher.java l.45, 71). Delivered type or size different from the
  announcement (exact match; eth/72 uses the blob-elided size) -> `MalformedRlpFromPeerException` -> disconnect;
  responses that do not preserve request order -> `RESULTS_DO_NOT_MATCH_QUERY` (GetPooledTransactionsFromPeerTask.java
  l.136-185).
- Propagation (`TransactionBroadcaster.java` l.44, 93-132): full transactions to `round(sqrt(peerCount))` randomly
  shuffled peers, hashes to the rest; only `BLOB` is hash-only (`ANNOUNCE_HASH_ONLY_TX_TYPES`). No size threshold.

Peers (`E/manager/EthPeers.java`; Besu CLI defaults fetched raw from `app/.../cli/DefaultCommandValues.java` l.96,
117 at the same commit)
- `DEFAULT_MAX_PEERS = 25`; remote (inbound) connections at most `DEFAULT_FRACTION_REMOTE_CONNECTIONS_ALLOWED = 0.6`
  of max peers (`P/config/RlpxConfiguration.java` l.29); excess inbound -> `TOO_MANY_PEERS` (EthPeers.java
  l.735-790).
- When full, a new peer can replace the least useful existing peer (by reputation, then height) if it is a needed snap
  server, a privileged peer, or an outbound peer while inbound is over its share (l.858-905).
- After Status, Besu requests the peer's head header; failure -> `USELESS_PEER_FAILED_TO_RETRIEVE_CHAIN_HEAD`;
  too many trailing (behind) peers -> `USELESS_PEER_EXCEEDS_TRAILING_PEERS` (l.610-650).

## 3. What the specifications require (normative sentences)

Copies: `sources/raw/eth-security/spec/` (devp2p at 277ceb39), `sources/raw/eth-security/eips/`.

`caps/eth.md` (devp2p master, 2026-11-20)
- "Client implementations should enforce limits on protocol message sizes. The underlying RLPx transport limits the
  size of a single message to 16.7 MiB. The practical limits for the eth protocol are lower, typically 10 MiB. If a
  received message is larger than the limit, the peer should be disconnected." (Basic Operation)
- "clients should also impose 'soft' limits on the requests and responses which they send. The recommended soft
  limit varies per message type." (Basic Operation)
- Status: "This message should be sent just after the connection is established and prior to any other eth protocol
  messages." The spec does not list the Status checks (book ch10 l.145-147 already says so).
- NewBlockHashes/NewBlock: "This message is deprecated since The Merge. Per EIP-3675, nodes should no longer send it on
  PoS networks and must discard it when it is received. Peers that keep sending it should be disconnected." Older
  NewBlockHashes text: announcing hashes the peer knows, or that the sender "later refuses to honour", "is considered
  bad form, and may reduce the reputation of the sending node". Block propagation: "A node should never send a block
  announcement back to a peer which previously announced the same block."
- Transactions: "Transactions messages must contain at least one (new) transaction, empty Transactions messages are
  discouraged and may lead to disconnection. Nodes must not resend the same transaction to a peer in the same session
  and must not relay transactions to a peer they received that transaction from."
- Transaction Exchange: "A node should never send a transaction back to a peer that it can determine already knows of
  it".
- Validity: "Implementations should disconnect peers sending transactions of unknown type."; "it is common practice
  to reject encoded transactions larger than 128 kB."; "Unless noted otherwise, implementations must not disconnect
  peers for sending invalid transactions, and should simply discard them instead. This is because the peer might be
  operating under slightly different validation rules."
- Blocks: "Implementations should disconnect peers sending invalid blocks." New since devp2p PR #292 (merged
  2026-11-20): "The `gas-limit` of each transaction must not exceed the `gas-limit` of the block. Their sum may exceed
  it" - the old text demanded that the sum be bounded, which would have made a node reject a valid block and
  disconnect an honest peer (PR #292 description).
- Receipts: complete lists verified against `receipts-root`; "If the server does not have the receipts of a certain
  block in its storage, it should end the response at that block."
- Soft limits: `BlockHeaders`, `BlockBodies`, `Receipts`, `BlockAccessLists`, `Cells` 2 MiB;
  `NewPooledTransactionHashes` 4096 items (~150 KiB); `GetPooledTransactions` 256 hashes (8 KiB) with "The recipient
  may enforce an arbitrary limit on the response (size or serving time), which must not be considered a protocol
  violation."; `GetCells` 64 hashes (same sentence).
- PooledTransactions: "The transactions must be in same order as in the request, but it is OK to skip transactions
  which are not available."; "It is permissible to first announce a transaction ... but then to refuse serving it";
  "A peer may respond with an empty list iff none of the hashes match transactions in its pool."
- NewPooledTransactionHashes: "All three payload elements must contain an equal number of items."; "nodes should
  only announce hashes of transactions that the remote peer could reasonably be considered not to know".
- BlockRangeUpdate: "Clients should validate received updates. If `earliest > latest`, the peer should be
  disconnected." and "must take care to not disconnect all syncing peers purely on the basis of their
  BlockRangeUpdate." Frequency "about once every two minutes".
- BlockAccessLists: "The BAL must be validated by computing `keccak256(rlp.encode(bal))`"; `0x80` for unavailable.
- GetCells: "To manage uplink bandwidth usage, a node may rate-limit GetCells requests. The node can also observe
  whether peers respect `MIN_P` and select peers to disconnect based on that information." Cells: "The `cells` bitmap
  must be a subset of the corresponding request's bitmap. Peers sending invalid or not requested element must be
  disconnected."

`rlpx.md`
- "implementations should check for the uncompressed size of the data before decoding the message ... Messages
  carrying uncompressed data larger than 16 MiB should be rejected by closing the connection."
- MAC: "Verifying the MAC on ingress frames ... should be done before decrypting `header-ciphertext` and
  `frame-ciphertext`." "Either side may disconnect if authentication of the first framed packet fails."
- Disconnect: "if received, a peer should disconnect immediately"; reason table 0x00-0x0b and 0x10 (book ch09
  l.909-925).

`caps/snap.md`: responses capped by the requester's `responseBytes` soft limit; "The responding node is allowed to
return less data than requested (own QoS limits)"; BAL soft limit 2 MiB; a peer serving a BAL that contradicts its
commitment "is misbehaving; the syncing node should disconnect from or deprioritize" it.

EIPs (copies in `sources/raw/eth-security/eips/`)
- EIP-2124: "If a hard fork passes, upgraded nodes should reject non-upgraded ones, but NOT before."
- EIP-2364: "each peer must validate the remote `forkid`, disconnecting at a detected incompatibility."
- EIP-2464: "There is no protocol violating hard cap on the number of hashes a node may announce ... but 4096 seems a
  sane chunk (128KB) to avoid a single packet hogging a network connection."; "the recipient may enforce an arbitrary
  cap on the reply (size or serving time), which must not be considered a protocol violation. To keep wasted bandwidth
  down (unanswered hashes), 256 seems like a sane upper limit."; serving from disk "would expose costly database reads
  into the network"; announcement dedup ignores the disk "to avoid a DoS griefing by remote transaction announces".
- EIP-2481: "Peers can always throttle or disconnect if they don't feel treated well."
- EIP-2976: "If a client receives a `TransactionType` it doesn't recognize via any message, it SHOULD disconnect the
  peer that sent it."; "If a client receives a `TransactionPayload` that isn't valid for the `TransactionType`, it
  SHOULD disconnect the peer that sent it."; "Clients MUST NOT send transactions of a new `TransactionType` until that
  transaction type's introductory fork block."; "Clients MAY disconnect peers who send transactions of a new
  `TransactionType` significantly before that transaction type's introductory fork block."; Security Considerations:
  ignoring the SHOULD "may be susceptible to DoS attacks ... should be limited to trusted peers only". (Conflict with
  eth.md's discard rule for invalid payloads: devp2p issue #311, opened 2026-11-22, open.)
- EIP-3675 (devp2p section): "SHOULD NOT send" `NewBlockHashes (0x01)`/`NewBlock (0x07)`; "Beginning with receiving the
  FIRST_FINALIZED_BLOCK, the networking stack MUST discard" them; "MUST remove the handlers" from the next finalized
  block; "Peers that keep sending these messages after the handlers have been removed SHOULD be disconnected."
- EIP-4844: "The node MUST validate `tx_payload_body` and verify the wrapped data against it" (equal counts,
  commitments hash to versioned hashes, KZG proofs); "Nodes MUST NOT automatically broadcast blob transactions to their
  peers."; rationale: "Blob transactions have a large data size at the mempool layer, which poses a mempool DoS risk
  ... By only broadcasting announcements for blob transactions, receiving nodes will have control over which and how
  many transactions to receive, allowing them to throttle throughput".
- EIP-5793: type and size "allow them to load balance or throttle peers based on past behavior" and enable rules
  that keep blob or "128KB+" transactions "from being blindly broadcast to many peers", "limiting the amplification
  effect of transaction propagation DoS attack".
- EIP-4938, EIP-7642: Security Considerations "None".
- EIP-7975: "Downloading block receipts across multiple messages creates new attack surface. Partial receipt lists
  cannot be verified against the block header, so ... the last receipts list must be validated in a different way:
  Verify the total number of delivered receipts matches the count of transactions. Verify the size of each receipt
  against the gas limit of the corresponding transaction, i.e. reject if it is larger than gaslimit/8. Verify the
  total downloaded receipts size is no larger than allowed by the block gas limit."; "Clients typically reject
  messages above this size because their validity can only be determined after fetching the complete message."
- EIP-7825: the 2^24 per-transaction gas cap bounds one transaction's log data to 2 MiB (used by EIP-7975); it does not
  bound messages itself. EIP-7623: no wire limit.
- EIP-8159: "Implementations SHOULD apply rate limiting and respect the soft response size limit to prevent
  amplification attacks."; "Responses containing a single BAL that exceeds 2 MiB are still valid, as the soft limit
  governs when to stop appending additional items, not the maximum size of an individual item." (the clearest
  definition of "soft" in any spec); "A peer returning empty entries for available blocks may be misbehaving but could
  also have pruned the data legitimately."
- EIP-8070: free riders - "Nodes MAY elect to disconnect peers who exceed some locally-determined fairness
  heuristic"; sampling noise - "it must also request at least ONE randomly selected column. A failure to serve this
  extra column can be interpreted as a strong sign of misbehavior"; a builder switching to eager mode only before
  building "compromises its privacy, increasing the risk of DoS attacks against it"; normative peer scoring was
  "deemed ... brittle and dropped".
- EIP-8408 (eth/73, Draft): 1-64 hashes "as a mandatory validity limit" for indexed messages; "MUST validate the
  transaction count, mask count, identifiers, and canonical mask-table ordering before allocating cell-response
  storage"; "Indexed and shared requests MUST be charged against the same peer request and response quotas".
- EIP-8512 (eth/74, Draft, created 2026-11-22): `DependencyProofs` soft limit 2 MiB; "Implementations SHOULD rate limit
  `GetDependencyProofs` requests per peer"; more elements than requested, an entry above `MAX_DEPENDENCY_PROOF_BYTES`
  or a hash mismatch makes the response invalid ("MUST discard ... SHOULD disconnect"); empty entries mean
  "unavailable, not invalid".
- EIP-8437 (retitled "eth/75 - Proof Wrapper Propagation", merged as Draft 2026-11-23): `MAX_WRAPPER_BYTES = 2**21`;
  announcements 1-64, requests 1-32 previously announced hashes; responders "MUST treat hashes they have not announced
  as unavailable and MUST NOT penalize the request"; "Transport item-count, hard byte-length and response-order
  violations SHOULD cause disconnection"; proof failures "MUST cause the wrapper to be discarded without peer
  penalties"; data in "bounded request-scoped storage"; "SHOULD bound served ProofWrappers bytes globally and divide
  the budget fairly between peers, for example 32 MiB/s in total and at most 8 MiB/s per peer"; standing "SHOULD" be
  retained "by node identity across reconnections". This is the first `eth` text that specifies a numeric serving
  rate budget.
- EIP-8479 (PR #12604 head 25542ad, updated 2026-11-26): now "provisionally introduces `eth/76`"; "Clients must bind
  each proof to the signed roots, enforce fixed-width deserialization and list bounds before allocating or hashing";
  "Merkle authentication paths increase bandwidth and denial-of-service exposure relative to KZG proofs".

## 4. The measures, grouped by threat

Format: **Threat / Measure / Specified / Implemented (G N R E B) / Without it / Since / Book.** Paths and line numbers
for each client are in section 2 and the excerpt files; here they are repeated only where needed. "not found" = I
looked in the files listed in section 2 and did not find it; it may exist elsewhere.

### A. Handshake: wrong-chain, stale and silent peers

**A1. Status first, exactly once**
- Threat: a peer skips Status and sends requests or floods at once, or sends a second Status to change its claimed
  chain/head mid-session; the victim serves a peer whose chain it never checked.
- Measure: the first `eth` message must be Status; any other message before it, or a second Status, ends the session.
- Specified: eth.md Status "should be sent just after the connection is established and prior to any other eth
  protocol messages"; no rule for a second Status.
- Implemented: G `errNoStatusMsg` (handshake.go l.102); a later Status has no handler -> `errInvalidMsgCode`
  (0x10). N `SubprotocolException` for any message before Status and for a second Status (Eth62ProtocolHandler.cs
  l.204-219). R second Status -> `BadMessage` -> `ProtocolBreach` 0x02 (active.rs l.321). E first message must be Status
  (`DiscProtocolError`), later Status -> `DiscSubprotocolError` ("Status messages should never arrive after the
  handshake"). B `BREACH_OF_PROTOCOL_RECEIVED_OTHER_MESSAGE_BEFORE_STATUS` (0x02) (EthProtocolManager.java l.262-273);
  second Status: not checked explicitly (not found).
- Without it: the fork ID filter could be bypassed by speaking before Status.
- Since: first versions. Book: ch10 l.123-124 (rule), not the enforcement.

**A2. Network ID and genesis must match**
- Threat: a peer from another network (testnet, ETC, private chain) occupies a slot and sends useless data.
- Measure: compare `networkid` and `genesis`; disconnect on mismatch.
- Specified: implied (eth.md does not list the checks); EIP-2124 motivation.
- Implemented: G `errNetworkIDMismatch`, `errGenesisMismatch` -> 0x10. N `InvalidNetworkId`, `InvalidGenesis` -> 0x02
  and node marked incompatible (not redialled). R `MismatchedChain`, `MismatchedGenesis` -> fatal, "merits discovery
  ban". E `DiscUselessPeer` 0x03. B `SUBPROTOCOL_TRIGGERED_MISMATCHED_NETWORK/_GENESIS_HASH` (0x10) and the peer is put on
  the 500-entry denylist.
- Since: eth/60. Book: ch10 l.149-150.

**A3. Fork ID filter (EIP-2124)**
- Threat: a node that missed a hard fork stays connected to upgraded nodes, holds slots, and its data fails
  validation only later.
- Measure: validate the remote `forkid` with the EIP-2124 rules; reject incompatible peers.
- Specified: EIP-2364 "must validate ... disconnecting at a detected incompatibility"; EIP-2124 rules.
- Implemented: G `forkFilter(status.ForkID)` -> `errForkIDRejected` (0x10). N `InvalidForkId`/`MissingForkId` (0x02),
  validated against the *negotiated* version so that a peer cannot "opt out of fork ID validation by claiming an older
  version" (ProtocolValidator.cs l.90-103). R `InvalidFork`: deliberately *not* fatal, backoff medium (3 min), "the
  node can come back online with an updated version any time". E `forkFilter` in `checkCompatibility` -> 0x03. B
  `SUBPROTOCOL_TRIGGERED_MISMATCHED_FORKID` (0x10), not denylisted.
- Without it: EIP-2124 "stale nodes ... latch on to good nodes, but don't accept upgraded blocks"; ch10 l.157-163 has
  the Fusaka example.
- Since: eth/64 (Nov 2019). Book: ch10 l.151-195; ch08 l.415-480.

**A4. Protocol version field**
- Threat: a peer announces a Status `vsn` different from the version negotiated in Hello, e.g. to be treated under
  older rules.
- Measure: require `vsn` equal to the negotiated version.
- Specified: not stated explicitly.
- Implemented: G equality (`errProtocolVersionMismatch`). R equality (`MismatchedProtocolVersion`). E range check
  `minVersion <= vsn <= version` only. N does not check the field at all, by design. B not found.
- Book: ch10 l.149 ("vsn differs from the negotiated version") - presented as universal practice; only G and R do it.

**A5. Status timeout**
- Threat: a peer completes RLPx and Hello, then never sends Status, holding a connection (and in Besu's case, before
  2026, not counted against max peers).
- Measure: drop the connection if Status does not arrive in time.
- Specified: no.
- Implemented: G `handshakeTimeout = 5s` -> `DiscReadTimeout`. N `Eth62Status = 3s` -> `ProtocolInitTimeout` (wire
  0x0b; local reconnect delay 5 min). R `HANDSHAKE_TIMEOUT = 10s`. E `handshakeTimeout = 5s`. B 20 s expiry of the
  `incompleteConnections` cache (max `max(2 x peers, 10)`), close with `TIMEOUT`.
- Without it: Besu GHSA-6r9q-wjp4-34gh (published 2026-10-02, CertiK HYB-06, fixed 26.8.0): pre-Status connections
  were invisible to `--max-peers`, "A single peer using distinct node identities per connection can therefore hold far
  more connections than --max-peers permits, consuming file descriptors and heap unbounded"
  (`sources/raw/eth-security/besu-security-advisories.md`).
- Book: not in book.

**A6. eth/69 block range validity**
- Threat: a peer announces an impossible range (earliest > latest, zero hash), confusing peer selection for history.
- Measure: validate in Status and in each `BlockRangeUpdate`; disconnect.
- Specified: eth.md "If `earliest > latest`, the peer should be disconnected."
- Implemented: G `Validate()` also rejects a zero hash; N `InvalidBlockRangeUpdate` (0x02) for both; R both
  (`EarliestBlockGreaterThanLatestBlock`, `BlockhashZero`); E `blockRange.Validate()` in handshake; invalid update ->
  kick (multi-client); B `isValidEth69Status`, `SUBPROTOCOL_TRIGGERED_INVALID_BLOCK_RANGE`.
- Since: eth/69 (2025). Book: ch10 l.580-582.

**A7. Total difficulty sanity (legacy Status)**
- Threat: a PoW-fork peer or a liar announces a huge TD.
- Implemented: B `disconnectIfPoW`: TD above the terminal TD -> `SUBPROTOCOL_TRIGGERED_POW_DIFFICULTY`; R TD bit
  length above 160 -> error. Others: not found (eth/69 removed TD).
- Book: ch10 l.197-201 (td history only).

**A8. Required-block challenge / known-good checkpoint**
- Threat: a peer on a fork with the same fork ID (e.g. after a contentious split) is accepted.
- Measure: ask each new peer for configured block numbers and compare hashes.
- Implemented: G `requiredBlocks`, 15 s timeout, mismatch -> drop (handler.go l.389-432). R `required_block_filter.rs`
  exists (not read in detail). N, E, B not found.
- Book: not in book.

**A9. Peer usefulness right after the handshake**
- Implemented: B requests the peer's head header; failure -> `USELESS_PEER_FAILED_TO_RETRIEVE_CHAIN_HEAD`; too many
  trailing peers -> `USELESS_PEER_EXCEEDS_TRAILING_PEERS`. G during snap sync: non-snap peers limited to "up to 5 more
  non-usable peers ... than usable ones" -> `DiscTooManyPeers`. Others not found.
- Book: not in book.

### B. Size, allocation and decoding

**B1. 16 MiB RLPx limit with the Snappy length checked first (decompression bomb)**
- Threat: a few kilobytes of Snappy data that claim gigabytes of output.
- Measure: read the varint length header and reject above 16 MiB before allocating.
- Specified: rlpx.md / EIP-706 "should be rejected by closing the connection".
- Implemented: G `snappy.DecodedLen` > `maxUint24` -> `errPlainMessageTooLarge`. N `MaxSnappyLength = 16 MiB`, compressed
  and declared length checked -> `BreachOfProtocol`. R `MAX_PAYLOAD_SIZE = 16 MiB`, `snap::raw::decompress_len` first.
  E geth fork (same code path, `p2p/rlpx`, not re-read line by line). B `uncompressedLength >= 0xFFFFFF` ->
  `FramingException` -> disconnect.
- Since: 2017 (p2p v5). Book: ch09 l.862-867.

**B2. Authenticate before processing (frame MACs, handshake key validation)**
- Threat: injected or corrupted frames; malformed handshake keys crash the node.
- Measure: verify header MAC and frame MAC before decrypting/decoding; validate the remote ephemeral public key.
- Specified: rlpx.md (MAC before decryption).
- Implemented: G `hmac.Equal` on header and frame MAC (rlpx.go l.170-197); B `Framer` checks both MACs. Others:
  standard RLPx, not re-read.
- Without it: geth CVE-2025-24883 (GHSA-q26p-9cq4-7fc2, fixed 1.14.13): no on-curve check of the remote EC key; "By
  simply sending an all-zero public key, a crash could be induced"; geth CVE-2026-26315 (GHSA-m6j8-rg6r-7mv8, fixed
  1.16.9/1.17.0): "an attacker may be able to extract bits of the p2p node key" through ECIES; Besu GHSA-v5gq-r843-8f73
  "RLPx AES CTR keystream reusage" (the known RLPx design flaw, book ch09 l.620-650).
- Book: ch09 l.555-650 (MAC design); CVEs not in book.

**B3. Hello limits**
- Measure: Hello at most 2 KiB; capability count bounded.
- Implemented: G/E `baseProtocolMaxMsgSize = 2 * 1024`; N 2 KiB and `MaxCapabilityCount = 64` -> `MessageLimitsBreached`;
  R `MAX_INITIAL_HANDSHAKE_SIZE = 2048` (ECIES), Hello inside 16 MiB; B `MAX_HELLO_MESSAGE_SIZE = 2 KiB`.
- Book: not in book.

**B4. `eth` message hard limit**
- Threat: a 16 MiB message must be buffered and decoded before it can be judged.
- Measure: reject any `eth` message above ~10 MiB and disconnect.
- Specified: eth.md ("typically 10 MiB ... should be disconnected").
- Implemented: G 10 MiB (every message, and Status). N no 10 MiB inbound limit found: 16 MiB cap only. R 10 MiB
  (`MessageTooBig`). E 10 MiB (`DiscSubprotocolError`). B 10 MiB in `DeFramer` after Hello; plus a 1 MiB limit for
  `Transactions` and a count-derived limit for `NewPooledTransactionHashes`.
- Since: client practice since the early geth (`maxMessageSize`); written into eth.md later. Book: ch10 l.669-670,
  l.1011-1013.

**B5. Item-count limits per inbound message**
- Threat: a single message with hundreds of thousands of small items forces many lookups, allocations and fetch
  scheduling.
- Implemented (inbound limit -> reaction):
  - `Transactions`: G 5,000 (`maxTransactionAnnouncements`) -> disconnect; N 16,384 (`MaxHashesFetch`) ->
    `MessageLimitsBreached`; R no count limit, decode stops at 20 MiB of decoded size; E not found; B 4,096 and 1 MiB.
  - `NewPooledTransactionHashes`: G none in handler (fetcher keeps at most 4,096 per peer, excess dropped silently);
    N 16,384 (eth/68), 4,096 (eth/72) -> disconnect; R none in decoder (fetcher 4,096 per peer); E 4,096 -> kick;
    B 4,096 -> disconnect.
  - `GetPooledTransactions`: G any count, serving loop bounded at 4,096 lookups; N 16,384 -> disconnect, serves 256;
    R truncated to 256; E serves at most 256; B serves at most 256.
  - `GetBlockHeaders` amount: G clamps to 1,024; N >1,024 -> disconnect (`EthSyncException`); R clamps 1,024; E
    clamps 1,024; B clamps 512.
  - `GetBlockBodies` hashes: G serving stops at 1,024 / 2,048 lookups; N 1,024 (RLP limit -> disconnect); R 1,024; E
    1,024; B 128.
  - Incoming responses: N `BlockHeaders` <= 512, `BlockBodies` <= 256 (RLP limits); G `ErrTooManyItems` if more than
    requested; others check against the request (section C4).
  - `NewBlockHashes` (pre-Merge): E 4,096 -> disconnect; N 16,384.
- Specified: only soft recommendations (4096 announcements; 256 GetPooledTransactions; 64 GetCells) and "must not be
  considered a protocol violation" for responders that serve fewer. Treating a larger request as a violation (N for
  >1,024 headers, >16,384 hashes; E/B for >4,096 announcements) is implementation policy beyond the spec.
- Book: ch10 l.262-266, l.1027-1036 (soft limits); ch11 l.375-379 (geth fetcher). Inbound disconnect thresholds not
  in book.

**B6. Count-versus-bytes plausibility before allocation**
- Threat: an RLP list header claims N items; a naive decoder preallocates N objects.
- Implemented: G `checkBodyItemCounts` / `checkReceiptItemCounts` reject lists whose item count cannot fit in their byte
  length (`minTxEncodedSize = 10`, `minWithdrawalEncodedSize = 25`, `minReceiptEncodedSize = 5`), lists kept as
  `rlp.RawList` until checked. N `RlpLimit` per field and a 4 MiB default per array; counts bounded by
  `MaxBlockGas / TransactionEip2780 + 1` for transactions, `MaxBlockGas / Log + 1` for logs. R: decode memory budget
  (B8). E, B: not found beyond library length checks.
- Specified: EIP-8408 and EIP-8479 drafts require "list bounds before allocating"; earlier specs silent.
- Book: not in book.

**B7. Length prefixes checked against the remaining input; canonical RLP**
- Threat: a length prefix larger than the message forces a large read/allocation; non-canonical encodings create
  two encodings for one value (hash confusion).
- Implemented: G `rlp.Stream` with `inputLimit = msg.Size`: `ErrValueTooLarge`, `ErrCanonSize`, `ErrCanonInt`,
  `ErrElemTooLarge`; E same library (geth fork); R `alloy_rlp` (not read); N `RlpReader` with limit checks
  (`ThrowCountOverLimit`); B `RLPException` -> disconnect `MALFORMED_MESSAGE_RECEIVED`.
- Without it: Besu GHSA-mp5j-q856-vvx7 (2026-11-18): eth/69 receipt decoders "did not close the receipt list" and data
  appended to a receipt "was not covered by the root check and still reached storage", making historical receipts
  unreadable (decoding must consume exactly the bytes that were verified).
- Book: ch03 (RLP canonical form; not checked here); not in ch10.

**B8. Decode-time memory budgets**
- Threat: many peers send maximal transaction messages at once; decoded objects are larger than their encoding.
- Implemented: R `TX_MEMORY_BUDGET_MULTIPLIER = 2` (stop decoding after 20 MiB decoded per message); R tx-manager
  channel 1 GiB, pending pool imports 4,096 / 256 MiB. N `InboundTransactionBudget` 16 MiB per peer, 64 MiB global.
  G blob buffer 16 MiB per peer, 128 MiB global (eth/72). E outbound per-peer queue 16 MiB. B queued tx messages older
  than 60 s dropped.
- Specified: no. Book: not in book.

**B9. Transaction envelope type checks**
- Threat: a peer sends undefined types to avoid "invalid transaction" disconnect rules, or a known type with a payload
  that does not decode.
- Measure: unknown type -> disconnect (SHOULD); invalid payload for the type -> disconnect (SHOULD, EIP-2976) vs discard
  (eth.md) - unresolved (devp2p #311).
- Implemented: G full transactions decode or fail -> message error -> disconnect; announced unknown types skipped
  silently. N unknown types in announcements skipped; `AcceptTxResult.Invalid` ("Transaction format is invalid") ->
  disconnect `InvalidTxReceived`. R announcement with unknown type byte -> `BadAnnouncement` (strict filter); decode
  failure -> protocol breach. E malformed -> kick. B `RLPException` -> disconnect.
- Since: April 2021 (EIP-2976). Book: ch10 l.317-321; ch11 l.80.

**B10. Unknown message codes**
- Implemented: G 0x01/0x07 and unassigned codes -> disconnect (0x10); N "Unknown message type" -> 0x02; E unknown ->
  `DiscSubprotocolError`; R decode error `MessageError::Invalid(version, id)` for messages not in the negotiated
  version (message.rs l.201-214); B not found. Book: not in book.

### C. Request and response pairing, timeouts, stalling peers

**C1. Request IDs**
- Threat: ambiguous responses, especially empty ones; spoofed or replayed responses matched to the wrong request.
- Measure: 64-bit ID chosen by the requester, echoed by the responder.
- Specified: EIP-2481 / eth.md ("The responding peer must mirror the value").
- Implemented: G random `rand.Uint64()`; N random `NextLong()`; R tracked per session (generation not checked); E
  random for sync fetches, sequential from 1 for txpool retries; B sequential per peer from 1 ("some clients have issues
  encoding zero"). Random IDs make guessing a pending ID hard; sequential IDs do not matter for security on an
  authenticated connection, since only the peer itself can answer.
- Since: eth/66 (April 2021). Book: ch10 l.372-418.

**C2. Unsolicited and mismatched responses**
- Threat: a peer pushes "responses" nobody asked for to inject data or waste processing.
- Implemented: G unknown ID, wrong response code, or more items than requested -> disconnect (tracker); R unsolicited
  or mismatched -> `ProtocolBreach`; B response type with no outstanding request -> `BREACH_OF_PROTOCOL_UNSOLICITED_
  MESSAGE_RECEIVED`; with a wrong ID while requests are outstanding -> useless response (5 per minute -> disconnect);
  N unknown ID for headers/bodies/receipts -> `SubprotocolException` -> disconnect, but an uncorrelated
  `PooledTransactions` is ignored; E sync responses filtered by (peer, ID), others dropped silently; `PooledTransactions`
  processed without ID check (treated like a broadcast). R also penalizes unsolicited *transactions* inside a matched
  `PooledTransactions` (`BadTransactions`).
- Specified: not explicitly (only "must mirror"). Book: not in book.

**C3. Late responses**
- Threat: an honest but slow peer answers after the requester gave up; punishing it costs peers.
- Implemented: G the tracker keeps requests 5 minutes; a response after that has no matching entry -> disconnect;
  cancelled requests stay tracked and late answers are silently discarded. N expired request IDs kept in a 128-entry
  tombstone cache; a late response is "Ignored late ... response" ("we don't want to do too much as that decrease
  number of peers"). R internal timeout fails the request locally but keeps it until `PROTOCOL_BREACH_REQUEST_TIMEOUT
  = 2 min`. E late answers are filtered out. B late answer counts as useless if no stream matches.
- Book: not in book.

**C4. Response item count and order**
- Measure: a response must not contain more items than requested and must keep request order (PooledTransactions).
- Implemented: G `ErrTooManyItems` (all tracked responses); N more bodies than requested -> `BreachOfProtocol`, more
  receipts -> disconnect; R validated per request kind; E `ErrTooManyHeaders`/`ErrTooManyBodies` -> kick; B
  `TOO_MANY_RESULTS_RETURNED`, order check `RESULTS_DO_NOT_MATCH_QUERY` for pooled transactions.
- Specified: order: eth.md PooledTransactions; counts implied. Book: ch10 l.282-284 (order).

**C5. Outstanding requests per peer**
- Threat (local): unbounded tracking memory; (remote) a peer that receives too many requests.
- Implemented: G failsafe `maxTrackedPackets = 10000`; fetcher 1 transaction request per peer. N
  `MaxConcurrentRequest = 32` per message type. R 1 `GetPooledTransactions` per peer, 130 globally. E
  `maxPermitsPerPeer = 4`; txpool retries `maxRetryRequestsPerPeer = 8`. B per-peer request managers (limit not
  found).
- Book: ch11 l.377 (one in flight, geth fetcher).

**C6. Timeouts and stalling peers**
- Threat: a peer accepts requests and never answers (or answers slowly), holding sync or fetch slots.
- Implemented:
  - G: tx fetch 5 s -> reschedule, peer starved (never asked again), not dropped; downloader adaptive TTL
    (`rttMinEstimate = 2s` .. `ttlLimit = 1min`) and `timeoutGracePeriod = 2min` -> "Peer stalling, dropping"; skeleton
    header timeout -> drop.
  - N: `Timeouts.Eth = 10s`, request cancelled, speed 0 recorded; weak peers sleep after 2 failures; retry cache 3.5 s.
  - R: adaptive 2-20 s (3 x RTT), `Timeout` reputation -4096; 2 min -> session closed as protocol violation.
  - E: sync `responseTimeout = 10s`, 1 retry; txpool `txFetchTimeout = 5s`.
  - B: peer task timeout 5 s; 5 timeouts per request type -> disconnect `TIMEOUT` (score -10), else -1.
- Specified: no. Book: ch11 l.367, l.380 (5 s fetch timeout), ch11 l.409-423 (churn).

### D. Serving: amplification and disk load

**D1. Soft response limit (2 MiB) and what "soft" means**
- Threat: a small request makes the server read and send megabytes (amplification) or block the connection
  (head-of-line).
- Measure: stop appending items once the response reaches about 2 MiB; a single item may exceed it.
- Specified: eth.md per message; EIP-8159 gives the definition ("governs when to stop appending additional items, not
  the maximum size of an individual item").
- Implemented: G checks `bytes >= softResponseLimit` before each append (overshoot by one item). E "soft,
  per-block-boundary limit". R `SOFT_RESPONSE_LIMIT = 2 MiB`; receipts: crossing block may be cut only if it would
  overflow the message. N 2 MiB soft, hard 10 MiB (receipts) / 15 MiB (bodies). B serves up to `maxMessageSize` = 10 MiB
  (no 2 MiB soft limit found in `EthServer`).
- Since: geth practice (2015+), specified with eth/66-era spec rewrite. Book: ch10 l.1011-1037 (table) but not the
  meaning of "soft".

**D2. Count and lookup caps when serving**
- Threat: requests stuffed with unknown hashes cost disk lookups but produce no bytes, so a byte limit never triggers.
- Implemented: G `maxPooledTxServe = 4096` ("to bound the work done on requests stuffed with junk hashes"),
  `2*max` lookup caps for headers/bodies/receipts, bodies and receipts stop at the first missing block,
  `maxCellsServe = 4096`; E same as geth; R `MAX_*_SERVE = 1024`; N headers 1024, receipts 512 lookups, 256 pooled
  transactions; B 512/128/256/128/256.
- Book: not in book.

**D3. GetBlockHeaders arithmetic guards**
- Threat: `skip`/`count` overflow walks the whole chain.
- Implemented: G `query.Amount == 0` returns nothing; skip overflow detected ("GetBlockHeaders skip overflow attack");
  R `checked_add`/`checked_sub`; N skip > `int.MaxValue` serves one header; E geth code; B clamps count, checks
  genesis bound.
- Without it: geth CVE-2024-32972 (GHSA-4xc9-8hmq-j652, fixed 1.13.15): `count = 0` made `count-1` overflow to
  `UINT64_MAX`, bypassing `maxHeadersServe` and returning "all headers from the latest block back to the genesis
  block" -> very large memory use.
- Book: not in book.

**D4. Serve transactions from the pool only**
- Threat: `GetPooledTransactions` for included transactions would force random database reads.
- Specified: EIP-2464 rationale ("would expose costly database reads into the network").
- Implemented: all five serve from the pool; G/R/N skip unknown hashes; N/R serve none to peers excluded by gossip
  policy (R) or while syncing.
- Book: ch10 l.285-286.

**D5. Outbound backpressure**
- Threat: a peer sends requests faster than it reads responses; the server's write queue grows.
- Implemented: R `MAX_QUEUED_OUTGOING_RESPONSES = 4` (stops reading from the peer); N skips serving when the outbound
  buffer is full; E per-peer queue 32 tasks / 16 MiB, oldest dropped; G write timeout 20 s, broadcast queues 4096 with
  oldest dropped; B per-peer send queue 100,000 transactions.
- Book: not in book.

**D6. BAL serving (eth/71) and regeneration cost**
- Threat: `GetBlockAccessLists` asks for 1,024 BALs of ~70 KiB each; a client that regenerates missing BALs re-executes
  blocks.
- Specified: EIP-8159 "SHOULD apply rate limiting and respect the soft response size limit to prevent amplification
  attacks".
- Implemented: G 1,024 and 2 MiB; R 1,024 and 2 MiB; N 2 MiB; B 128; E 1,024, 2 MiB and `MaxBlockAccessListsRegenerate =
  32` block re-executions per request. No client-wide BAL rate limiter was found in any client.
- Book: ch10 l.753-798 (eth/71, not the DoS aspect).

**D7. Cell serving (eth/72)**
- Threat: a peer fetches full blobs from everyone (free rider), consuming upload.
- Specified: eth.md "may rate-limit GetCells requests"; EIP-8070 MAY disconnect above a fairness heuristic.
- Implemented: G at most 1,024 cells per response, request token bucket for its own requests; N `CellServeTokenBucket`,
  request/announcement ratio > 5 plus burst 64 -> `UselessPeer`; R `MAX_CELLS_SERVE = 1024` (cell fetching not
  implemented as client); E no eth/72; B eth/72 supported (serving limits not read).
- Book: ch11 l.700-727 (attack list), ch10 l.833-841.

**D8. snap serving limits**
- Implemented: G clamps `responseBytes` to 2 MiB, 1,024 lookups, 5 s trie-node time budget; R state range requests 2
  concurrent, queue 16, 500 ms; N `SnapMessageLimits` RLP limits; B advisory GHSA-pcv4-pxhv-99m7 (unbounded native
  thread per snap/1 request, fixed 2026).
- Without it: geth CVE-2021-41173 (snap/1 `GetTrieNodes` crash).
- Book: ch12 (snap) - limits not in book.

**D9. What a node may refuse: history, state, BALs**
- Measure: serve only what is held; stop at the first missing block; announce the range (eth/69); `GetNodeData` removed
  (eth/67) so no hash-keyed state lookups can be demanded; empty BAL entries mean "unavailable".
- Specified: eth.md Chain Synchronization, Receipts ("should end the response at that block"), BlockRangeUpdate,
  EIP-4938, EIP-8159.
- Security angle: a serving node is never obliged to perform work proportional to an attacker's choice of old data;
  the requester must tolerate refusals ("must take care to not disconnect all syncing peers").
- Book: ch10 l.449-496 (GetNodeData), l.566-610 (range), ch12 l.665+ (expiry).

### E. Propagation loops and amplification

**E1. Known-transaction cache per peer**
- Threat: transactions bounce back and forth between peers; each node re-sends what the peer already has.
- Measure: remember per peer the hashes sent to or received from it; never send those.
- Specified: eth.md "Nodes must not resend the same transaction to a peer in the same session and must not relay
  transactions to a peer they received that transaction from".
- Implemented: G `maxKnownTxs = 32768` per peer, random eviction; R `DEFAULT_MAX_COUNT_TRANSACTIONS_SEEN_BY_PEER = 320`
  per peer (re-sent hashes from a peer cost reputation weight 0 by default); N process-wide `TransactionHashCache` of
  `4 x MemPoolSize` with per-peer views; B `DEFAULT_MAX_TRACKED_SEEN_TXS = 300,000`; E not found (random peers via
  sentry).
- Without it: each transaction crosses each link in both directions (EIP-2464 "N times").
- Book: ch11 l.299-302 (rule), sizes not in book.

**E2. Push to a few, announce to the rest**
- Threat: full broadcast multiplies bandwidth by the peer count; an attacker's transactions get amplified N-fold.
- Implemented: G `ceil(sqrt(n))` chosen per sender by keyed siphash; R `round(sqrt(n))` (map iteration order); B
  `round(sqrt(n))` random shuffle; N remote transactions *announced only* to all peers (1 s batches), local
  transactions pushed in full to *all* peers; E remote pushed to 3 random peers and announced to 6, local pushed to 10
  and announced to 20 (does not announce to every peer).
- Specified: eth.md "small, random fraction"; EIP-2464.
- Since: eth/65 (2020). Book: ch10 l.253-309, ch11 l.243-339 (geth only).

**E3. Size threshold for pushing**
- Measure: transactions above 4 KiB are only announced.
- Implemented: G `txMaxBroadcastSize = 4096`; N `MaxSizeOfTxForBroadcast = 4.KiB` ("as in Geth"); E
  `txMaxBroadcastSize = 4 * 1024` for remote transactions only (local: no size limit); R none (only blob type
  excluded); B none (only `BLOB`).
- Specified: no (EIP-5793 only enables it).
- Since: geth PR #27618 (June 2023). Book: ch10 l.308, l.353; ch11 l.341-352 (presented for geth only).

**E4. Blob transactions are never pushed, and pushing one is punished**
- Specified: EIP-4844 "MUST NOT automatically broadcast".
- Implemented (receiving side): G disconnect ("disallowed broadcast blob transaction"); N disconnect
  `InvalidTxOrUncle`; R `BadTransactions` (-16384); E kick; B decodes `Transactions` in block-body form, no explicit
  disconnect found.
- Book: ch10 l.348-354; ch11 l.477-505 (sending side only).

**E5. Bounded outgoing queues**
- Implemented: G `maxQueuedTxs = 4096`, `maxQueuedTxAnns = 4096` per peer (oldest dropped), packs of 100 KiB; R
  `MAX_QUEUED_BROADCAST_ITEMS = 4096`; N packs of 100 KiB / 4096 hashes; E 32 tasks / 16 MiB per peer; B
  `DEFAULT_MAX_SEND_QUEUE_SIZE_PER_PEER = 100,000`.
- Book: not in book.

**E6. Pool admission size cap (what is accepted from peers)**
- Specified: "it is common practice to reject encoded transactions larger than 128 kB".
- Implemented: G legacy 128 KiB (`txMaxSize`), blob pool 1 MiB incl. blobs, max 6 blobs, 16 blob txs per account;
  N `MaxTxSize = 131072`, `MaxBlobTxSize = 1048576` (excl. blobs); R `DEFAULT_MAX_TX_INPUT_BYTES` 128 KB; B
  `DEFAULT_TX_POOL_MAX_TX_BYTES = 128 KiB`; E not read.
- Without it: Besu GHSA-rw6m-h55m-hggm (2026-10-02, fixed 26.8.1): Besu had no encoded-size cap, so it relayed
  >128 KiB transactions; "Reth records a bad-import strike per delivery and bans the relaying peer for 12 hours ...
  erigon disconnects the relaying peer on first delivery", so an attacker could make a Besu node "lose connectivity to
  all of its reth and erigon peers". A concrete case of the spec's warning about peers with "slightly different
  validation rules".
- Book: ch11 l.99-124.

### F. Announcements and fetching

**F1. eth/68 metadata, consistent lists**
- Measure: announcements carry type and size; the three lists must have equal length (else disconnect); sizes let
  the fetcher bound bytes per request and skip types it does not support.
- Implemented: G/N/R/E/B all check the equal-length rule (G and N disconnect; R `BadAnnouncement`; E kick; B
  `MALFORMED_MESSAGE_RECEIVED`). N also skips entries with size <= 0 and does not fetch transactions announced larger
  than its pool limits.
- Since: eth/68 (Oct 2022). Book: ch10 l.328-370.

**F2. Per-peer cap on tracked announcements**
- Threat: a peer announces millions of hashes to fill the fetcher's memory.
- Implemented: G `maxTxAnnounces = 4096` (excess dropped, counted on a DoS meter); R 4,096 per peer and 25,600 globally
  (the peer with most entries evicts its own); E `maxAlternatesPerPeer = 4096`; N retry cache 4,096 per handler; B
  `DEFAULT_MAX_ANNOUNCEMENTS_PER_MESSAGE = 4096` per message.
- Book: ch11 l.375.

**F3. Hashes and bytes per fetch request**
- Implemented: G 256 hashes / 128 KiB (by announced size); R 256 / 128 KiB; N 256 hashes per request, 2 MiB response
  budget for eth/68+; E 256 hashes per message chunk, 100 KiB packet target; B `MAX_HASHES = 256` bounded by 1 MiB.
- Specified: eth.md 256 hashes soft limit.
- Book: ch11 l.366, l.378-379.

**F4. Wait before fetching**
- Implemented: G 500 ms (`txArriveTimeout`) except for blob transactions, which skip the wait; R no wait timer; N
  announcements processed in 1 s batches (fetch timing not studied); E, B not determined.
- Book: ch11 l.361-362, l.401-404 (states that the blob shortcut "is not visible"; it is - see section 8).

**F5. Delivered transaction must match its announcement**
- Threat: a peer announces a small or cheap-looking transaction and delivers a large or different type, defeating
  the byte budget and type filters.
- Implemented: G type mismatch -> drop; size difference > 8 bytes -> drop. E same 8-byte slack ("Matches go-ethereum's
  inline threshold of 8"), one-shot check -> kick. N exact match (also accepts geth's blob size estimate) -> disconnect.
  B exact match (eth/72 uses blob-elided size) -> disconnect. R no check found.
- Specified: no (eth.md defines `txsize` but no penalty).
- Book: ch11 l.383-386 (geth only, without the 8-byte slack).

**F6. Peers that announce but never deliver**
- Threat: a peer announces many hashes and serves nothing, wasting the victim's request slots and delaying
  propagation.
- Implemented: G after 5 s the request is abandoned and the peer is never asked again (no disconnect); CHAMP/induced
  churn is the long-term remedy. N pooled-transaction productivity monitor -> disconnect `TxFlooding` after two
  unproductive 60 s windows. R peer dropped as candidate for skipped hashes; timeouts cost -4,096 reputation each. E
  per-peer retry slots; no penalty found. B timeouts per request type (5 -> disconnect) and useless responses.
- Book: ch11 l.409-423 (geth churn and CHAMP only).

**F7. Caches of refused hashes**
- Threat: repeated announcements of underpriced or already-included transactions trigger re-downloads.
- Implemented: G underpriced 32,768 for 5 min; on-chain 32,768; R `bad_imports` 3,200 hashes; N `HashCacheSize =
  131072`; E `FilterKnownIdHashes` (pool lookup; size not read); B seen-transactions tracker 300,000.
- Book: ch11 l.164-172 (geth).

**F8. Invalid transactions: discard, do not disconnect - and where clients deviate**
- Specified: eth.md "must not disconnect peers for sending invalid transactions".
- Implemented: G no disconnect except for blob sidecar/KZG failures; R consensus-invalid transactions cost -16,384
  each (ban after four) - not a disconnect per transaction but contrary to the spirit of the rule; N disconnects for
  `AcceptTxResult.Invalid` (format errors) and for flooding; E kicks for malformed messages and oversized transactions
  (per Besu's advisory); B only malformed RLP.
- Without it / with it: GHSA-rw6m-h55m-hggm shows how one client's stricter rule disconnects honest relayers.
- Book: ch11 l.92-97.

**F9. Blob sidecar and KZG verification (EIP-4844)**
- Implemented: G sidecar missing, commitment-hash mismatch, wrong blob count -> disconnect; KZG failure -> violation
  -> drop; N `InvalidBlobProofs` -> flood-controller downgrade; R bad sidecar -> `BadTransactions` but hash not cached
  as bad; E commitments vs versioned hashes -> kick; B pool validation (not read).
- Book: ch11 l.454-476 (format).

**F10. eth/72 cells**
- Measure: response mask subset of request; cells of all blobs per index; inconsistent cells -> disconnect;
  unrequested cells ignored (G) or disconnect (N `Unrequested or duplicate CellsMessage72 response ID`); sampling noise
  column (EIP-8070); free-rider limits.
- Implemented: G max 768 cells per transaction in a response, per-peer request token bucket, blob buffer per-peer cap
  16 MiB, conflicting re-delivery or bad extension proofs -> drop; N see D7; R validates responses, otherwise drops
  blob txs on eth/72; E none; B not read.
- Book: ch10 l.833-841; ch11 l.700-727.

### G. Rate limits, budgets and flood controllers

**G1. Nethermind `TxFloodController`** - >10 rejected transactions/s over 60 s -> ignore ~89 % of the peer's
transaction messages; >100/s -> disconnect `TxFlooding` (0x03, 15 min delay); first format-invalid transaction ->
disconnect; unproductive announcements -> disconnect. Only client with a per-peer transaction rate controller.
Book: not in book.

**G2. Erigon token buckets** - `NewBlock`, `NewBlockHashes`: 10/s burst 30 -> disconnect when exceeded;
`BlockRangeUpdate` same bucket size, excess dropped; incoming `GetBlockHeaders` 10/s burst 30 -> the read loop waits
(slows the peer, no disconnect). Book: not in book.

**G3. Reth ping limiter** - `PING_TOKEN_BUCKET_CAPACITY = 5`, refill 1/s -> `TooManyPings`. Without it: geth
CVE-2023-40591 (fixed 1.12.1) - "The p2p handler spawned a new goroutine to respond to ping requests. By flooding a node
with ping requests, an unbounded number of goroutines can be created". Book: ch09 l.889-902 (keep-alive only).

**G4. Geth reject-ratio throttle** - more than 25 % of a 128-transaction batch refused -> sleep 200 ms in that peer's
handler. Book: not in book.

**G5. Besu message keep-alive** - queued transaction/announcement messages older than 60 s are dropped unprocessed.
Book: not in book.

**G6. Cell budgets** - G `maxCellRequests = 256` per peer, refill every 1/9 s; N `CellServeTokenBucket`. Book: no.

**G7. BlockRangeUpdate frequency** - spec ~2 min (EIP-7642: at most once per epoch); G sends after 32 new blocks; R
`RANGE_UPDATE_INTERVAL = EPOCH_DURATION`; E drops excess inbound updates. Book: ch10 l.584-588.

**G8. Fairness budgets inside the node** - R `budget.rs` (task polling budgets), `RECEIVE_MESSAGE_BUDGET = 16`; R
eth/snap mux `MAX_INBOUND_MESSAGES_PER_POLL = 32`. These protect the event loop from one busy peer. Book: no.

**G9. Spec-level budgets proposed** - EIP-8437 (eth/75 draft): 32 MiB/s global and 8 MiB/s per peer for served
`ProofWrappers`; EIP-8512/8159 "SHOULD rate limit". Book: ch10 l.907-919 (formats only).

### H. Reputation, scoring, banning, disconnect reasons

**H1. Disconnect reasons used for `eth` violations**

| Situation | G | N | R | E | B |
|---|---|---|---|---|---|
| network/genesis/fork mismatch | 0x10 | 0x02 | (fatal error; reason not traced) | 0x03 | 0x10 |
| Status timeout | 0x0b | 0x0b | timeout | 0x0b | 0x0b |
| message too large | 0x10 | 0x02 | (`MessageTooBig`) | 0x10 | 0x02 (oversized tx msg) |
| bad RLP | 0x02 | 0x02 / limits 0x02 | 0x02 `ProtocolBreach` | 0x02 | 0x02 |
| unsolicited response | 0x10 | 0x10 (`Other`) | 0x02 | ignored | 0x02 |
| post-Merge NewBlock | 0x10 | 0x02 | none | 0x10 | 0x10 |
| invalid receipts (eth/70) | 0x10 | 0x10 (`SubprotocolException` -> `Exception` -> `Other`) | (bad response) | kick 0x00 | **0x0f** (non-standard) |
| tx flooding / useless | 0x03 (removePeer) | 0x03 | ban -> 0x00 | kick 0x00 | 0x03 |
| peer slots full | 0x04 | 0x04 | 0x04 | 0x04 | 0x04 |

(N: for `SubprotocolException` I infer the path Netty `ExceptionCaught` -> `DisconnectReason.Exception` -> default
`Other` 0x10 from ZeroNettyP2PHandler.cs l.186-197 and the mapping table; not traced at runtime.)
N maps 40+ internal reasons onto wire codes (DisconnectReason.cs); B uses fine-grained names on the same codes; E
sends `DiscRequested` (0x00) for every txpool/sync kick. Reasons are hints only (devp2p issue #221, open since
2023-01-27; book ch09 l.927-929). Book: ch09 l.904-933 (table), client usage not in book.

**H2. Reputation systems**
- G: no numeric score; drops on violations; churn with inclusion-based protection (dropper.go). R: integer reputation,
  weights above, ban at -51,200 for 12 h. N: EthereumJ-style reputation (events, disconnect reasons) used for dial
  selection and reconnect delays; `FailedCompatibilityValidation` excludes wrong-chain nodes. B: score 100..150,
  +1/-1/-10, used to choose which peer to replace; denylist. E: no score, kick only.
- Book: ch11 l.409-423 (geth churn/CHAMP); others not in book.

**H3. Bans and reconnect delays**
- G: inbound throttle 30 s per IP (no ban list for `eth` violations found). N: 15 min reconnect delay for breach,
  flooding, message limits; escalating delays 100 ms .. 5 min; recent-IP filter 5 min per /24. R: ban 12 h; backoff 30 s
  / 3 min / 15 min, max 1 h; IP throttle 30 s. E: none beyond 30 s inbound throttle. B: 500-entry LRU denylist for
  breach/mismatch, no expiry.
- Book: not in book (ch08 covers discovery-level limits).

**H4. Trusted and static peers**
- G trusted peers bypass `MaxPeers`; N static/trusted not disconnected on pipeline exceptions and bypass the IP filter
  and peer caps; R trusted/static exempt from `Dropped`, `BadAnnouncement`, `Timeout`, `AlreadySeenTransaction`,
  other penalties capped at -2,048; B "maintained" peers never denylisted, may exceed limits. EIP-2976: ignoring the
  disconnect rule "should be limited to trusted peers only".
- Book: not in book.

**H5. Churn and slot protection** - G drop a random peer every 3-7 min when full, protect top 10 % by inclusion,
10 min grace; R rotation 3-7 min, 10 min minimum uptime; N `DropWorstPeer` every 30 s when full (lowest head, then
TD, then latency); B replace least useful peer when a better one connects. Book: ch11 l.415-423 (geth).

### I. Rules after the Merge

**I1. NewBlock / NewBlockHashes after the Merge**
- Threat: execution clients cannot validate PoS blocks alone; block gossip would be unvalidated forwarding and a DoS
  vector (each announcement can trigger fetches).
- Implemented: G no handlers at all on eth/69+ -> disconnect on first message. N discard after TTD; after first
  finalized block -> disconnect `GossipingInPoS`. B after a finalized block is known -> `SUBPROTOCOL_TRIGGERED_POW_BLOCKS`.
  E eth/69+ -> disconnect; eth/68 -> rate limited (10/s burst 30), 4,096 hashes max. R decoded, ignored by
  `ProofOfStakeBlockImport`, no disconnect found.
- Specified: EIP-3675, eth.md (SHOULD disconnect, devp2p PR #280, 2026-08-27).
- Without it: Besu GHSA-j2j5-x2rr-cv75 (2026-08-14, CertiK HYB-01/HYB-04, fixed 26.7.1): "A peer that completes the
  eth/68 handshake could drive uncontrolled scheduled block-fetch work (memory and threads) ... by sending many
  different hashes for the same block number".
- Book: ch10 l.509-537 (rules; says devp2p since PR #280 recommends disconnect). Note: ch10 l.531 says the eth/69
  removal of these messages was dropped; correct.

### J. Sync protections

**J1. Header chain anchored at the consensus-layer head**
- Threat: a peer feeds a long fake header chain (the eth/60 problem; book ch10 l.209-214).
- Measure: post-Merge, the target head comes from the consensus client; headers are fetched backwards and each batch
  must link by parent hash to the trusted head, so a fake chain fails at its first header.
- Implemented: G skeleton sync: "Invalid skeleton headers" -> drop; header timeout -> drop. N `InconsistentHeaderBatch`,
  `UnexpectedParentHeader`, `HeaderResponseTooLong` -> disconnect. E `ErrNonSequentialHeaderHashes`,
  `ErrUnexpectedHeaderHash` -> kick. B `BREACH_OF_PROTOCOL_NON_SEQUENTIAL_HEADERS`. R not read (downloaders crate).
- Book: ch12 l.563-656 (backward sync). Penalties not in book.

**J2. Bodies, receipts, BALs verified against the header**
- Measure: tx root, withdrawals root, ommers hash, receipts root (with blooms recomputed for eth/69), BAL hash.
- Implemented: G computes roots in `hashBodyParts`/`dispatchReceipts` metadata; N invalid bodies/receipts/BAL ->
  `ReportBreachOfProtocol`, "withheld block access list" -> disconnect; E `ErrBodyDoesNotMatchHeader` -> kick; B
  `RESULTS_DO_NOT_MATCH_QUERY` (useless) / invalid receipts -> 0x0f.
- Specified: eth.md validity sections; EIP-8159. Book: ch10 l.216-221, l.637-638, l.773-774.

**J3. eth/70 partial receipt sanity checks** (see section 3 for the EIP text)
- G: count <= `gasUsed/minTxGas`, log bytes <= `gasUsed/8`; no per-receipt check. N: all three EIP checks plus minimum
  page 512 KiB, no-progress detection. B: count <= tx count, each receipt <= `txGasLimitUpperBound/8`, cumulative <=
  block gas limit/8 -> 0x0f. R, E: not read in detail (E serves eth/70 with `Eth70ResponseSizeLimit`).
- Book: ch10 l.705-708 (EIP checks), implementations not in book.

**J4. Bounded sync queues** - G `maxQueuedHeaders = 32 * 1024` ("DOS protection"), `MaxHeaderFetch = 192`, etc.;
N `MaxHeaderFetch = 512`, `MaxBodyFetch = 256`. Book: no.

**J5. Peer selection during sync** - N `DropWorstPeer`, sleep weak peers; B trailing-peer cap, head check; G snap-peer
reservation. Book: no.

### K. Connection-level measures the `eth` handler relies on

**K1. Peer limits and inbound share** - G `MaxPeers = 50`, dialed `MaxPeers/3` = 16, inbound 34; N `MaxActivePeers =
50` (+10 margin before Hello), no inbound share found; R outbound 100, inbound 30; E `MaxPeers = 64`; B 25, inbound at
most 60 %. Why an inbound cap matters: Marcus et al. 2018 eclipse (book ch08, el-networking note l.538).

**K2. Inbound throttling per address** - G 30 s per IP (non-LAN); E same; R 30 s per IP (LRU 16,384); N 5 min per /24
(IPv4) or /64 (IPv6) bucket; B one pending handshake per IP or /64. Book: ch08 (discovery-level /24 limits); the
False-Friends origin of the 30 s throttle is in the el-networking note (l.31).

**K3. Pending handshake limits** - G `defaultMaxPendingPeers = 50`; E `MaxPendingPeers = 1000`; R 30 concurrent
outbound dials, pending-in capacity; N inbound awaiting Hello capped at `MaxActivePeers + 10`; B global pending limit.

**K4. Address filters** - G/E `NetRestrict`; R `ip_filter`; N `ClientIdMatcher` (client-name regex), static-only mode;
B permissioning (allow/deny lists).

**K5. Keep-alive and idle timeouts** - G/E ping 15 s, read deadline 30 s; R ping 60 s, pong timeout 15 s; N
`P2PPing = 3s` timeout; B idle 15 s -> ping, no answer by next idle -> `TIMEOUT`. Book: ch09 l.889-902 (geth).

**K6. Too many peers** - all five complete the handshake and then send `Disconnect(TooManyPeers)` (or drop pending
handshakes). Book: ch09 l.928-929.

**K7. Browser (QUIC/WebTransport) peers** - G 2026: separate budget 100, 8 per IP, 5 min cooldown after an invalid
message. Book: ch09 l.981 mentions the QUIC draft; this budget not in book.

### L. Privacy

**L1. No origin protection in the protocol**
- Fact: nothing in `eth` hides which node first offered a transaction; first-spy estimation works (book ch11
  l.791-810).
- Client behaviour that leaks origin (my analysis from code, not a published study):
  - N pushes full transactions *only* for locally submitted ones and pushes them to *all* peers, while relaying others
    by announcement only. A peer that receives a full `Transactions` message from a Nethermind node learns that the
    transaction was most likely submitted to that node (or is a persistent local re-broadcast).
  - E pushes local transactions to 10 peers (no size limit) and remote ones to 3 (<4 KiB): local transactions are
    distinguishable by fan-out and by size.
  - G uses one set of push peers per sender (keyed by a random per-node key): all transactions of one sender leave a
    node on the same links (book ch11 l.336-338 notes this).
- Other leaks: Hello `clientId` (version strings let attackers find vulnerable nodes; N `ClientIdMatcher` uses it the
  other way); Status reveals head hash and served range; EIP-8408 notes per-transaction cell masks "reveal more
  information about a requester's missing data"; EIP-8070 notes builder eager mode is a fingerprint.
- Book: ch11 l.791-810 (general), client-specific leaks not in book.

### M. Measures that differ, single-client measures, gaps

- Only G: deterministic per-sender push set; required-block challenge; inclusion-protected churn (CHAMP); 200 ms
  reject throttle; tracker that disconnects late responses after 5 min.
- Only N: transaction flood controller; unproductive-announcement detection; disconnect on >1,024 headers requested;
  eth/70 minimum page size; 5-minute per-/24 inbound filter; client-ID regex filter.
- Only R: ping rate limit; 12 h bans; inverted outbound/inbound default (100/30); no 4 KiB push rule; 320-entry
  known-tx cache.
- Only E: token-bucket limits on block announcements and header requests; BAL regeneration cap; announce to 6 peers
  only.
- Only B: 1 MiB `Transactions` limit; denylist without expiry; 60 s message expiry; serves up to 10 MiB per response;
  non-standard disconnect code 0x0f; chain-head check after handshake.
- Open spec gaps (Nov 2026): devp2p #311 (EIP-2976 vs eth.md on invalid payloads), #221 (disconnect reasons
  inconsistent), no normative inbound item limits (clients disagree: 4,096 vs 16,384 vs none for announcements), no
  normative timeout, the soft limit defined only in EIP-8159/8512, eth.md's backwards range text (`earliest >= b >=
  latest`, book ch10 l.586-587), EIP-7975's per-transaction gas-limit check implemented differently (G uses `gasUsed`).

Count: 78 records (A1-A9, B1-B10, C1-C6, D1-D9, E1-E6, F1-F10, G1-G9, H1-H5, I1, J1-J5, K1-K7, L1).

## 5. Timeline

| Date | Event | Source |
|---|---|---|
| 2015 | eth/62 headers-first: headers checkable before bodies (fake hash chains of eth/60-61) | eth.md change log |
| 2016 (Sept-Oct) | "Shanghai" DoS attacks - EVM gas mispricing (EXTCODESIZE etc.), fixed by EIP-150; *not* a wire-protocol attack | EIP-150 (not re-read here; see Not verified) |
| 2017-09 | EIP-706 Snappy, 16 MiB decompressed limit | EIP-706 |
| 2018-02 | geth 1.8.0 inbound cap after Marcus et al. eclipse paper | el-networking note l.27 |
| 2019-07 | geth 1.9.0 30 s inbound throttle (False Friends) | el-networking note l.31 |
| 2019-11 | eth/64 fork ID in Status (EIP-2364) | EIP-2364 |
| 2020-01 | eth/65 announce-and-fetch (EIP-2464), 4096/256 soft numbers | EIP-2464 |
| 2021-04 | eth/66 request IDs; EIP-2976 unknown-type disconnect | EIPs |
| 2021-10-25 | geth CVE-2021-41173 snap/1 GetTrieNodes crash | GHSA-59hh-656j-3p7v |
| 2021-11 | DETER txpool DoS paper (CCS 2021) | Li, Wang, Tang |
| 2022 | eth/67 removes GetNodeData; Merge rules for block messages (EIP-3675, Sept 2022); eth/68 metadata | EIPs |
| 2022-05-11 | geth CVE-2022-29177 (crash with verbose logging) | GHSA-wjxw-gh3m-7pm5 |
| 2023-06 | geth PR #27618: no push above 4 KiB | book ch11 l.343 |
| 2023-09-06 | geth CVE-2023-40591 ping goroutine flood | GHSA-ppjg-v974-84cm |
| 2024-05-06 | geth CVE-2024-32972 GetBlockHeaders count=0 overflow | GHSA-4xc9-8hmq-j652 |
| 2025-01-30 | geth CVE-2025-24883 invalid ECIES curve point crash | GHSA-q26p-9cq4-7fc2 |
| 2025 | eth/69 range validation; eth/70 partial receipts with sanity checks | EIP-7642, EIP-7975 |
| 2026-01-13 | geth CVE-2026-22862 (crash), CVE-2026-22868 (CPU) "DoS via malicious p2p message", details withheld | GHSA-mr7q-c9w9-wh4h, GHSA-mq3p-rrmp-79jg |
| 2026-02-17 | geth CVE-2026-26314 (crash), CVE-2026-26313 (memory), CVE-2026-26315 (ECIES key bits) | geth advisories |
| 2026-08-14 | Besu GHSA-j2j5-x2rr-cv75 (NewBlockHashes fan-out), CertiK audit findings | besu advisories |
| 2026-08-27 | devp2p PR #280: disconnect peers that keep sending NewBlock(Hashes) | book ch10 l.518 |
| 2026-10-02 | Besu GHSA-6r9q (pre-Status connections), GHSA-rw6m (no 128 KiB cap), GHSA-pcv4 (snap threads) | besu advisories |
| 2026-11-18 | Besu GHSA-mp5j (receipt bytes outside the root check) | besu advisories |
| 2026-11-20 | devp2p PR #292: per-transaction gas limit within block gas limit (not the sum) | devp2p |
| 2026-11-22 | devp2p issue #311 opened (EIP-2976 vs eth.md); EIP-8512 (eth/74) created | devp2p, EIPs |
| 2026-11-23 | EIP-8437 merged as "eth/75"; devp2p PRs #322-#324 (eth/74-76) opened 2026-11-26 | EIPs, devp2p |

## 6. Incidents, advisories and research

Advisories (full texts of the p2p ones: `sources/raw/eth-security/geth-security-advisories.md`,
`sources/raw/eth-security/besu-security-advisories.md`):
- geth CVE-2024-32972 (high): `GetBlockHeaders` with `count = 0` -> integer overflow -> all headers to genesis ->
  memory exhaustion. Motivates D3 and the `Amount == 0` early return.
- geth CVE-2023-40591 (high): ping flood spawned unbounded goroutines. Motivates G3.
- geth CVE-2025-24883 (high): all-zero ECIES public key crashed the handshake. Motivates B2.
- geth CVE-2026-26315 (medium): ECIES flaw could leak bits of the node key; operators told to rotate node keys.
- geth CVE-2026-22862, -22868, -26313, -26314: "DoS via malicious p2p message" (crash, CPU, memory); "More details to be
  released later" - the triggering messages are not public as of 2026-11-27.
- geth CVE-2022-29177 (low), CVE-2021-41173 (medium, snap/1), CVE-2020-26264 (LES `GetProofsV2`).
- Besu (2026, many from a CertiK audit, IDs "HYB-xx"): GHSA-j2j5-x2rr-cv75 (NewBlockHashes/NewBlock fan-out, fixed by
  keying requested blocks by number), GHSA-6r9q-wjp4-34gh (pre-Status connections not counted), GHSA-rw6m-h55m-hggm (no
  128 KiB cap -> other clients disconnect the Besu node), GHSA-pcv4-pxhv-99m7 (unbounded threads per snap request),
  GHSA-mp5j-q856-vvx7 (receipt bytes outside the verified encoding), GHSA-hmg2-5mmq-gv7c (EIP-7825 cap compared as a
  signed long: `gas = 2^63` transactions passed pool validation and were gossiped), GHSA-v5gq-r843-8f73 (RLPx AES-CTR
  keystream reuse, private networks).
- Nethermind, Reth: no published GitHub security advisories returned by `gh api .../security-advisories`
  (2026-11-27). Erigon: one (data race), not wire-related.

Research:
- Li, Wang, Tang, "DETER: Denial of Ethereum Txpool sERvices", ACM CCS 2021, pp. 1645-1667
  (https://tristartom.github.io/docs/ccs21.pdf): low- or zero-cost attacks that evict or block txpool content in all
  clients by exploiting admission/eviction rules (e.g. future/gapped transactions); search-result summary only, paper
  not re-read here.
- "Towards Automated Discovery of Asymmetric Mempool DoS in Blockchains" (MPFUZZ), arXiv 2312.02642; "Defining and
  Preventing Asymmetric Mempool DoS in Ethereum with saferAd", arXiv 2309.11721 - follow-ups reporting that geth
  v1.11.4, patched for DETER, was still vulnerable to other asymmetric mempool DoS (from search snippet).
- Marcus, Heilman, Goldberg 2018 (ePrint 2018/236) and Henningsen et al. 2019 (arXiv 1908.10141): eclipse attacks that
  motivated inbound caps and per-IP throttles (details in `sources/notes/el-networking.md` l.536-540 and
  `sources/notes/p2p-foundations-attacks-alternatives.md`).

## 7. All measures at a glance

| # | Measure | Threat | Specified in | G | N | R | E | B |
|---|---|---|---|---|---|---|---|---|
| A1 | Status first / once | unchecked peers | eth.md (first only) | yes | yes | 2nd Status breach | yes | first only |
| A2 | network ID + genesis | wrong network | implied | 0x10 | 0x02 + no redial | fatal + ban | 0x03 | 0x10 + denylist |
| A3 | fork ID filter | stale fork | EIP-2364/2124 | yes | yes (negotiated vsn) | yes, not fatal | yes | yes |
| A4 | vsn = negotiated | rule confusion | no | equal | not checked | equal | range | not found |
| A5 | Status timeout | slot holding | no | 5 s | 3 s | 10 s | 5 s | 20 s |
| A6 | range valid | bad history info | eth.md | + zero hash | + zero hash | + zero hash | yes | yes |
| A7 | TD sanity | PoW/liar peers | no | - | - | <=160 bits | - | TD > TTD |
| A8 | required blocks | split chain | no | yes, 15 s | not found | filter exists | not found | not found |
| B1 | Snappy length first | decompression bomb | rlpx.md, EIP-706 | 16 MiB | 16 MiB | 16 MiB | 16 MiB (geth code) | 16 MiB |
| B2 | MAC/key validation | injection, crash | rlpx.md | yes (CVE fixes) | std | std | std | yes |
| B3 | Hello limit | memory | no | 2 KiB | 2 KiB, 64 caps | 2 KiB (ECIES) | 2 KiB | 2 KiB |
| B4 | eth message limit | buffering | eth.md "typically 10 MiB" | 10 MiB | 16 MiB only | 10 MiB | 10 MiB | 10 MiB (Transactions 1 MiB) |
| B5 | inbound item counts | lookup/alloc floods | soft only | Txs 5,000 | 16,384 / 4,096 | memory budget | anns 4,096 | 4,096 |
| B6 | count vs bytes | prealloc | drafts only | yes | RlpLimit 4 MiB | budget | not found | not found |
| B8 | decode budgets | memory | no | blob 16/128 MiB | 16/64 MiB | 20 MiB/msg | 16 MiB queue | 60 s expiry |
| B9 | unknown tx type | spam evasion | EIP-2976, eth.md | decode fail | skip / Invalid->disc | BadAnnouncement | kick | disc |
| C1 | request IDs | ambiguity | EIP-2481 | random | random | tracked | random/seq | sequential |
| C2 | unsolicited response | injection | no | disconnect | disc (pooled: ignore) | disconnect | ignore | disconnect |
| C3 | late response | false penalties | no | disc after 5 min | ignored (128 tombstones) | 2 min breach | ignored | useless |
| C5 | outstanding requests | memory | no | 10,000 | 32/type | 1 tx req | 4 permits | not found |
| C6 | request timeout | stalling | no | 5 s tx / 2 min sync | 10 s | 2-20 s, 2 min | 10 s | 5 s, 5x -> disc |
| D1 | soft limit 2 MiB | amplification | eth.md, EIP-8159 | yes | yes (+10/15 MiB hard) | yes | yes | 10 MiB |
| D2 | serve count caps | disk load | "implementation-defined" | 1,024 | 1,024 hdr | 1,024 | 1,024 | 512/128/256 |
| D3 | header arithmetic | chain walk | no | yes (CVE-2024-32972) | >1,024 -> disc | checked ops | geth code | clamp |
| D4 | pool-only serving | disk reads | EIP-2464 | yes | yes | yes | yes | yes |
| D5 | outbound backpressure | queue growth | no | 4,096 queues | skip if full | 4 responses | 32/16 MiB | 100,000 |
| D6 | BAL serving | amplification | EIP-8159 SHOULD | 1,024/2 MiB | 2 MiB | 1,024 | regenerate <=32 | 128 |
| E1 | known-tx cache | loops | eth.md | 32,768/peer | shared cache | 320/peer | not found | 300,000 |
| E2 | push set | amplification | eth.md | ceil sqrt, per sender | announce only (local: all) | round sqrt | 3 / 10 | round sqrt |
| E3 | 4 KiB push limit | bandwidth | no | yes | yes | no | remote only | no |
| E4 | blob push punished | bandwidth | EIP-4844 | disconnect | disconnect | -16,384 | kick | not found |
| E6 | 128 KiB tx cap | big tx spam | "common practice" | 128 KiB | 128 KiB | 128 KB | not read | 128 KiB (2026) |
| F2 | announcements/peer | memory | no | 4,096 | 4,096 | 4,096 (25,600 total) | 4,096 | 4,096/msg |
| F3 | per-request caps | hogging | 256 soft | 256/128 KiB | 256 | 256/128 KiB | 256 | 256/1 MiB |
| F4 | arrival wait | double download | no | 500 ms (not blobs) | batched 1 s | none | n/d | n/d |
| F5 | announce = deliver | budget evasion | no | +-8 B drop | exact | not found | +-8 B kick | exact |
| F6 | non-delivering peers | slot waste | no | starve | disconnect (productivity) | reputation | not found | timeouts |
| F7 | refused-hash caches | re-download | no | 32,768 x2 | 131,072 | 3,200 | pool lookup | 300,000 |
| F8 | no disconnect for invalid tx | split rules | eth.md must not | yes | Invalid -> disc | -16,384 each | kick (malformed/oversize) | yes |
| G1 | flood controller | tx spam | no | 200 ms throttle | 10/s, 100/s | - | - | 60 s expiry |
| G2 | announcement rate limits | block spam | no | - | - | ping 5/s | 10/s burst 30 | - |
| H2 | reputation | repeat abuse | no | none (churn) | EthereumJ-style | -51,200 ban | none | 100..150 |
| H3 | ban/delay | reconnect abuse | no | 30 s IP | 15 min, 5 min/24 | 12 h | 30 s IP | LRU 500 |
| I1 | NewBlock post-Merge | unvalidated gossip | EIP-3675, eth.md | disc at once | discard -> disc | ignored | disc (eth/69+) | disc after finality |
| J1 | anchored header sync | fake chains | eth.md (head from CL) | skeleton | yes | not read | yes | yes |
| J3 | eth/70 sanity | unverified buffering | EIP-7975 | partial (gasUsed) | full + min page | not read | not read | yes (0x0f) |
| K1 | peer limits | eclipse | no | 50 (16 out) | 50 (+10) | 100 out/30 in | 64 | 25 (60 % in) |
| K2 | inbound throttle | reconnect floods | no | 30 s/IP | 5 min/24 | 30 s/IP | 30 s/IP | 1 pending/IP |
| K5 | keep-alive | dead peers | no | 15 s / 30 s | 3 s pong | 60 s / 15 s | 15 s / 30 s | 15 s idle |

(n/d = not determined; "std" = standard RLPx code not re-read.)

## 8. Where the book (Chapter 10, and nearby chapters) is contradicted or incomplete

1. **eth/73+ numbering changed** (ch10 l.884-942, l.1062, l.1112-1114). The book says three drafts (EIP-8408, 8437,
   8479) compete for eth/73 and that EIP-8498 is eth/74. As of 2026-11-27: EIP-8408 = eth/73; EIP-8512 "eth/74 -
   Dependency Proof Exchange" (created 2026-11-22, merged; replaces the PR #12551/EIP-8498 text); EIP-8437 is now
   titled "eth/75 - Proof Wrapper Propagation" (merged 2026-11-23, "`eth/75` extends `eth/74`, which extends `eth/73`");
   EIP-8479 PR head now "provisionally introduces `eth/76`". devp2p PRs #322 (eth/74), #323 (eth/75), #324 (eth/76)
   were opened 2026-11-26. The version numbers are now coordinated as a chain.
2. **"In practice a node disconnects when vsn differs"** (ch10 l.149): only geth and Reth check equality; Erigon checks
   a range; Nethermind deliberately ignores the field; Besu: no check found.
3. **Message limit "typically 10 MiB in clients"** (ch10 l.1012-1013): Nethermind has no 10 MiB inbound limit (16 MiB
   only) and its outgoing bodies hard limit is 15 MiB; Besu serves responses up to 10 MiB rather than stopping at the
   2 MiB soft limit.
4. **Block messages after the Merge** (ch10 l.509-520): behaviour differs - geth disconnects on the first message
   (no handler), Nethermind discards until finality then disconnects, Erigon disconnects on eth/69+ only, Reth ignores
   them without disconnecting.
5. **√N push and 4 KiB rule** (ch10 l.272, l.307-308; ch11 l.253-255, l.343-352) describe geth. Reth and Besu push any
   non-blob transaction (no 4 KiB threshold) with `round` instead of `ceil`; Nethermind pushes only local transactions
   (to all peers) and only announces relayed ones; Erigon pushes to 3 (remote) / 10 (local) peers and announces to only
   6 / 20.
6. **ch11 l.401-404**: "whether Geth shortens the wait for transactions that will never be pushed (blob and large
   transactions) is not visible": it is visible for blobs - `tx_fetcher.go` l.683-690 skips the 500 ms wait for
   `BlobTxType`; large non-blob transactions still wait.
7. **ch11 l.383-386** (type/size mismatch is a violation): geth tolerates up to 8 bytes of size difference (TODO to
   remove); Erigon copies the 8-byte slack; Nethermind and Besu require exact equality; Reth does not check.
8. **ch11 l.322** says geth PR #31714 added hysteresis to the push set; `broadcastChoice.choosePeers` at this commit shows
   no hysteresis (it may live elsewhere or have been removed; not verified).
9. **ch11 l.92-97** ("must not disconnect ... invalid transactions"): Nethermind disconnects on the first
   format-invalid transaction, Reth bans after about four consensus-invalid ones, Erigon kicks for oversized ones;
   Besu's 2026 advisory shows the resulting cross-client disconnect cascade.
10. **devp2p #292** (2026-11-20) corrected the block data-validity rule in eth.md (per-transaction gas limit, not the
    sum); ch10 does not quote the old rule, so no direct contradiction, but any text that relies on eth.md's old
    wording is outdated.
11. Chapter 10's table of disconnect reasons comes from ch09; Besu uses a non-standard code 0x0f for invalid receipts.

## 9. Sources

Specs and EIPs
- devp2p `caps/eth.md`, `rlpx.md`, `caps/snap.md` at 277ceb39 (2026-11-20) - `sources/raw/eth-security/spec/`.
- devp2p issue #311 (2026-11-22), #221 (2023-01-27), PR #292 (merged 2026-11-20), PRs #322-#324 (2026-11-26).
- EIPs 706, 2124, 2364, 2464, 2481, 2976, 3675, 4844, 4938, 5793, 6122, 7623, 7642, 7825, 7934, 7975, 8070, 8077, 8159,
  8189, 8408, 8437, 8512 at EIPs 68db81b0 (2026-11-27); EIP-8479 PR #12604 head 25542ad - `sources/raw/eth-security/
  eips/`.

Repositories (excerpts with commit and path in `sources/raw/eth-security/code/`)
- go-ethereum 6fe8b63d (`geth.md`); Nethermind 9f7193e5 (`nethermind.md`); Reth 856ba66e (`reth.md`), reth-core
  15c627da (one function, fetched raw); Erigon bb867db3 (`erigon.md`); Besu b26bf7ff (`besu.md`). Defaults fetched raw at
  the same commits: geth `node/defaults.go`, Erigon `node/nodecfg/defaults.go`, Besu `app/.../DefaultCommandValues.java`.

Advisories
- go-ethereum GitHub security advisories (list and p2p texts) - `sources/raw/eth-security/geth-security-advisories.md`.
- Besu GitHub security advisories (p2p-related texts) - `sources/raw/eth-security/besu-security-advisories.md`.

Papers
- Li, Wang, Tang, DETER, CCS 2021 - https://tristartom.github.io/docs/ccs21.pdf.
- arXiv 2312.02642 (MPFUZZ), arXiv 2309.11721 (saferAd).
- Marcus et al. 2018, Henningsen et al. 2019 - via `sources/notes/el-networking.md`.

Discord: `sources/discord/archive/el-networking.md` - eth/70 design discussion (2026-02-15/16: "This is simpler and less
viable for DoS", line 433); no other `eth` security debates found there.

## 10. Not verified

- Reth: the disconnect reason sent for handshake mismatches; whether `required_block_filter.rs` drops peers; the
  downloaders crate (header-chain checks, J1/J3) was not read; RLP canonicality in `alloy_rlp` not checked.
- Erigon: eth/70 receipt sanity checks; per-peer known-transaction cache (not found, may exist in the txpool); RLPx
  Snappy check assumed identical to geth (fork) but not re-read; size of refused-hash caches.
- Besu: eth/72 cell serving limits; second-Status handling; whether a blob transaction in `Transactions` leads to a
  disconnect; outstanding-request limit per peer; the exact disconnect reason for the 10 MiB `DeFramer` limit.
- Nethermind: the exact runtime path from `SubprotocolException` to the wire reason (inferred 0x10); fetch wait timing.
- Geth: hysteresis of the push set (PR #31714 per ch11) not found in `choosePeers`.
- Details of geth CVE-2026-22862/-22868/-26313/-26314 are not public.
- DETER/MPFUZZ/saferAd: summaries from search results, papers not re-read; venues of the arXiv papers not checked.
- 2016 DoS attacks: recorded from general knowledge as EVM gas-pricing attacks fixed by EIP-150 (Tangerine Whistle);
  EIP-150 was not re-read for this note - verify before quoting.
- The privacy inferences in L1 (Nethermind full push of local transactions only; Erigon local vs remote fan-out) are my
  reading of the code, not a published measurement.
- Line numbers in section 4 point into the commits listed in section 1 and may shift in later versions.

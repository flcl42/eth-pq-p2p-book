# Code excerpts from hyperledger/besu at commit b26bf7ff4a1e9158c89b7c2c511485095c2bc406 (read 2026-11-27)

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/EthProtocolConfiguration.java lines 22-100
```
22: @Value.Immutable
23: public interface EthProtocolConfiguration {
24:   int DEFAULT_MAX_MESSAGE_SIZE = 10 * ByteUnits.MEBIBYTE;
25:   int DEFAULT_MAX_TRANSACTIONS_MESSAGE_SIZE = ByteUnits.MEBIBYTE;
26:   int DEFAULT_MAX_GET_BLOCK_HEADERS = 512;
27:   int DEFAULT_MAX_GET_BLOCK_BODIES = 128;
28:   int DEFAULT_MAX_GET_BLOCK_ACCESS_LISTS = 128;
29:   int DEFAULT_MAX_GET_RECEIPTS = 256;
30:   int DEFAULT_MAX_GET_POOLED_TRANSACTIONS = 256;
31:   int DEFAULT_MAX_TRANSACTIONS_PER_MESSAGE = 4096;
32:   int DEFAULT_MAX_ANNOUNCEMENTS_PER_MESSAGE = 4096;
33:   int DEFAULT_MAX_CAPABILITY = Integer.MAX_VALUE;
34:   int DEFAULT_MIN_CAPABILITY = 0;
35: 
36:   EthProtocolConfiguration DEFAULT = ImmutableEthProtocolConfiguration.builder().build();
37: 
38:   @Value.Default
39:   default int getMaxMessageSize() {
40:     return DEFAULT_MAX_MESSAGE_SIZE;
41:   }
42: 
43:   @Value.Default
44:   default int getMaxTransactionsMessageSize() {
45:     return DEFAULT_MAX_TRANSACTIONS_MESSAGE_SIZE;
46:   }
47: 
48:   /**
49:    * The maximum size of a NewPooledTransactionHashes message. It is not configurable on its own: it
50:    * is the largest encoding that {@link #getMaxAnnouncementsPerMessage()} announcements can have,
51:    * so the size and count limits can never disagree.
52:    *
53:    * @return the maximum NewPooledTransactionHashes message size in bytes
54:    */
55:   default int getMaxNewPooledTransactionHashesMessageSize() {
56:     return TransactionAnnouncementEncoder.maxMessageSize(getMaxAnnouncementsPerMessage());
57:   }
58: 
59:   @Value.Default
60:   default int getMaxGetBlockHeaders() {
61:     return DEFAULT_MAX_GET_BLOCK_HEADERS;
62:   }
63: 
64:   @Value.Default
65:   default int getMaxGetBlockBodies() {
66:     return DEFAULT_MAX_GET_BLOCK_BODIES;
67:   }
68: 
69:   @Value.Default
70:   default int getMaxGetBlockAccessLists() {
71:     return DEFAULT_MAX_GET_BLOCK_ACCESS_LISTS;
72:   }
73: 
74:   @Value.Default
75:   default int getMaxGetReceipts() {
76:     return DEFAULT_MAX_GET_RECEIPTS;
77:   }
78: 
79:   @Value.Default
80:   default int getMaxGetPooledTransactions() {
81:     return DEFAULT_MAX_GET_POOLED_TRANSACTIONS;
82:   }
83: 
84:   @Value.Default
85:   default int getMaxTransactionsPerMessage() {
86:     return DEFAULT_MAX_TRANSACTIONS_PER_MESSAGE;
87:   }
88: 
89:   @Value.Default
90:   default int getMaxAnnouncementsPerMessage() {
91:     return DEFAULT_MAX_ANNOUNCEMENTS_PER_MESSAGE;
92:   }
93: 
94:   @Value.Default
95:   default int getMaxEthCapability() {
96:     return DEFAULT_MAX_CAPABILITY;
97:   }
98: 
99:   @Value.Default
100:   default int getMinEthCapability() {
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/PeerReputation.java lines 30-140
```
30: import jakarta.validation.constraints.NotNull;
31: import org.apache.commons.lang3.tuple.ImmutablePair;
32: import org.slf4j.Logger;
33: import org.slf4j.LoggerFactory;
34: 
35: public class PeerReputation implements Comparable<PeerReputation> {
36:   static final long USELESS_RESPONSE_WINDOW_IN_MILLIS =
37:       TimeUnit.MILLISECONDS.convert(1, TimeUnit.MINUTES);
38:   static final int DEFAULT_MAX_SCORE = 150;
39:   static final int DEFAULT_INITIAL_SCORE = 100;
40:   private static final Logger LOG = LoggerFactory.getLogger(PeerReputation.class);
41:   public static final int TIMEOUT_THRESHOLD = 5;
42:   public static final int USELESS_RESPONSE_THRESHOLD = 5;
43: 
44:   private final ConcurrentMap<ImmutablePair<String, Integer>, AtomicInteger>
45:       timeoutCountByRequestType = new ConcurrentHashMap<>();
46:   private final Queue<Long> uselessResponseTimes = new ConcurrentLinkedQueue<>();
47: 
48:   private static final int SMALL_ADJUSTMENT = 1;
49:   private static final int LARGE_ADJUSTMENT = 10;
50: 
51:   private int score;
52: 
53:   private final int maxScore;
54: 
55:   public PeerReputation() {
56:     this(DEFAULT_INITIAL_SCORE, DEFAULT_MAX_SCORE);
57:   }
58: 
59:   public PeerReputation(final int initialScore, final int maxScore) {
60:     checkArgument(
61:         initialScore <= maxScore, "Initial score must be less than or equal to max score");
62:     this.maxScore = maxScore;
63:     this.score = initialScore;
64:   }
65: 
66:   public Optional<DisconnectReason> recordRequestTimeout(
67:       final String protocolName, final int requestCode, final EthPeer peer) {
68:     final int newTimeoutCount =
69:         getOrCreateTimeoutCount(protocolName, requestCode).incrementAndGet();
70:     if (newTimeoutCount >= TIMEOUT_THRESHOLD) {
71:       LOG.debug(
72:           "Disconnecting peer {}: {}/{} timeouts for {}/requestCode={}",
73:           peer.getLoggableId(),
74:           newTimeoutCount,
75:           TIMEOUT_THRESHOLD,
76:           protocolName,
77:           requestCode);
78:       score -= LARGE_ADJUSTMENT;
79:       return Optional.of(DisconnectReason.TIMEOUT);
80:     } else {
81:       score -= SMALL_ADJUSTMENT;
82:       return Optional.empty();
83:     }
84:   }
85: 
86:   public void resetTimeoutCount(final String protocolName, final int requestCode) {
87:     timeoutCountByRequestType.remove(new ImmutablePair<>(protocolName, requestCode));
88:   }
89: 
90:   private AtomicInteger getOrCreateTimeoutCount(final String protocolName, final int requestCode) {
91:     return timeoutCountByRequestType.computeIfAbsent(
92:         new ImmutablePair<>(protocolName, requestCode), code -> new AtomicInteger());
93:   }
94: 
95:   public Map<ImmutablePair<String, Integer>, AtomicInteger> timeoutCounts() {
96:     return timeoutCountByRequestType;
97:   }
98: 
99:   public Optional<DisconnectReason> recordUselessResponse(
100:       final long timestamp, final EthPeer peer) {
101:     uselessResponseTimes.add(timestamp);
102:     while (shouldRemove(uselessResponseTimes.peek(), timestamp)) {
103:       uselessResponseTimes.poll();
104:     }
105:     if (uselessResponseTimes.size() >= USELESS_RESPONSE_THRESHOLD) {
106:       score -= LARGE_ADJUSTMENT;
107:       LOG.debug(
108:           "Disconnection triggered by exceeding useless response threshold for peer {}",
109:           peer.getLoggableId());
110:       return Optional.of(DisconnectReason.USELESS_PEER_USELESS_RESPONSES);
111:     } else {
112:       score -= SMALL_ADJUSTMENT;
113:       return Optional.empty();
114:     }
115:   }
116: 
117:   public void recordUsefulResponse() {
118:     if (score < maxScore) {
119:       score = Math.min(maxScore, score + SMALL_ADJUSTMENT);
120:     }
121:   }
122: 
123:   private boolean shouldRemove(final Long timestamp, final long currentTimestamp) {
124:     return timestamp != null && timestamp + USELESS_RESPONSE_WINDOW_IN_MILLIS < currentTimestamp;
125:   }
126: 
127:   @Override
128:   public String toString() {
129:     return String.format(
130:         "PeerReputation score: %d, timeouts: %s, useless: %s",
131:         score, timeoutCounts(), uselessResponseTimes.size());
132:   }
133: 
134:   @Override
135:   public int compareTo(final @NotNull PeerReputation otherReputation) {
136:     return Integer.compare(this.score, otherReputation.score);
137:   }
138: 
139:   public int getScore() {
140:     return score;
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthProtocolManager.java lines 255-350
```
255:       return;
256:     }
257: 
258:     // Handle STATUS processing
259:     if (code == EthProtocolMessages.STATUS) {
260:       handleStatusMessage(ethPeer, message);
261:       return;
262:     } else if (!ethPeer.statusHasBeenReceived()) {
263:       // Peers are required to send status messages before any other message type
264:       LOG.atDebug()
265:           .setMessage(
266:               "{} requires a Status ({}) message to be sent first.  Instead, received message {} (BREACH_OF_PROTOCOL).  Disconnecting from {}.")
267:           .addArgument(() -> this.getClass().getSimpleName())
268:           .addArgument(EthProtocolMessages.STATUS)
269:           .addArgument(code)
270:           .addArgument(ethPeer::toString)
271:           .log();
272:       ethPeer.disconnect(DisconnectReason.BREACH_OF_PROTOCOL_RECEIVED_OTHER_MESSAGE_BEFORE_STATUS);
273:       return;
274:     }
275: 
276:     if (this.mergePeerFilter.isPresent()) {
277:       if (this.mergePeerFilter.get().disconnectIfGossipingBlocks(message, ethPeer)) {
278:         LOG.atDebug()
279:             .setMessage("Post-merge disconnect: peer still gossiping blocks {}")
280:             .addArgument(ethPeer::toString)
281:             .log();
282:         handleDisconnect(
283:             ethPeer.getConnection(), DisconnectReason.SUBPROTOCOL_TRIGGERED_POW_BLOCKS, false);
284:         return;
285:       }
286:     }
287: 
288:     final EthMessage ethMessage = new EthMessage(ethPeer, messageData);
289: 
290:     if (!ethPeer.validateReceivedMessage(ethMessage, getSupportedProtocol())) {
291:       LOG.debug(
292:           "Unsolicited message received {} (BREACH_OF_PROTOCOL), disconnecting from EthPeer: {}",
293:           ethMessage.getData().getCode(),
294:           ethPeer);
295:       ethPeer.disconnect(DisconnectReason.BREACH_OF_PROTOCOL_UNSOLICITED_MESSAGE_RECEIVED);
296:       return;
297:     }
298: 
299:     Optional<MessageData> maybeResponseData = Optional.empty();
300:     try {
301:       // This will handle responses
302:       ethPeers.dispatchMessage(ethPeer, ethMessage, getSupportedProtocol());
303: 
304:       // This will handle requests
305:       if (EthProtocol.requestIdCompatible(code)) {
306:         final Map.Entry<BigInteger, MessageData> requestIdAndEthMessage =
307:             ethMessage.getData().unwrapMessageData();
308:         maybeResponseData =
309:             ethMessages
310:                 .dispatch(new EthMessage(ethPeer, requestIdAndEthMessage.getValue()), capability)
311:                 .map(responseData -> responseData.wrapMessageData(requestIdAndEthMessage.getKey()));
312:       } else {
313:         maybeResponseData = ethMessages.dispatch(ethMessage, capability);
314:       }
315:     } catch (final FramingException e) {
316:       LOG.atDebug()
317:           .setMessage("Disconnecting peer {} due to decompression failure for message code {}")
318:           .addArgument(ethPeer::getLoggableId)
319:           .addArgument(code)
320:           .setCause(e)
321:           .log();
322: 
323:       ethPeer.disconnect(
324:           DisconnectMessage.DisconnectReason.BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
325:     } catch (final RLPException e) {
326:       LOG.atDebug()
327:           .setMessage(
328:               "Received malformed message code={} data={} (BREACH_OF_PROTOCOL), disconnecting: {}")
329:           .addArgument(code)
330:           .addArgument(messageData::getData)
331:           .addArgument(ethPeer::toString)
332:           .setCause(e)
333:           .log();
334: 
335:       ethPeer.disconnect(
336:           DisconnectMessage.DisconnectReason.BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
337:     } catch (final ProtocolViolationException e) {
338:       LOG.atDebug()
339:           .setMessage("Received invalid message {} ({}), disconnecting: {}, {}")
340:           .addArgument(messageData::getData)
341:           .addArgument(e::getReason)
342:           .addArgument(ethPeer::toString)
343:           .addArgument(e::toString)
344:           .log();
345: 
346:       ethPeer.disconnect(e.getReason());
347:     }
348:     maybeResponseData.ifPresent(
349:         responseData -> {
350:           try {
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthProtocolManager.java lines 418-482
```
418: 
419:   private void handleStatusMessage(final EthPeer peer, final Message message) {
420:     final StatusMessage status = StatusMessage.readFrom(message.getData());
421:     final ForkId forkId = status.forkId();
422:     peer.getConnection().getPeer().setForkId(forkId);
423:     try {
424:       if (!status.networkId().equals(networkId)) {
425:         LOG.atDebug()
426:             .setMessage("Mismatched network id: {}, peer {}")
427:             .addArgument(status::networkId)
428:             .addArgument(() -> getPeerOrPeerId(peer))
429:             .log();
430:         peer.disconnect(DisconnectReason.SUBPROTOCOL_TRIGGERED_MISMATCHED_NETWORK);
431:       } else if (!forkIdManager.peerCheck(forkId)) {
432:         LOG.atDebug()
433:             .setMessage("{} has matching network id ({}), but non-matching fork id: {}")
434:             .addArgument(() -> getPeerOrPeerId(peer))
435:             .addArgument(networkId::toString)
436:             .addArgument(forkId)
437:             .log();
438:         peer.disconnect(DisconnectReason.SUBPROTOCOL_TRIGGERED_MISMATCHED_FORKID);
439:       } else if (forkIdManager.peerCheck(status.genesisHash())) {
440:         LOG.atDebug()
441:             .setMessage("{} has matching network id ({}), but non-matching genesis hash: {}")
442:             .addArgument(() -> getPeerOrPeerId(peer))
443:             .addArgument(networkId::toString)
444:             .addArgument(status::genesisHash)
445:             .log();
446:         peer.disconnect(DisconnectReason.SUBPROTOCOL_TRIGGERED_MISMATCHED_GENESIS_HASH);
447:       } else if (mergePeerFilter.isPresent()
448:           && mergePeerFilter.get().disconnectIfPoW(status, peer)) {
449:         LOG.atDebug()
450:             .setMessage("Post-merge disconnect: peer still PoW {}")
451:             .addArgument(() -> getPeerOrPeerId(peer))
452:             .log();
453:         handleDisconnect(
454:             peer.getConnection(), DisconnectReason.SUBPROTOCOL_TRIGGERED_POW_DIFFICULTY, false);
455:       } else if (EthProtocol.isEth69Compatible(peer.getConnection().capability(EthProtocol.NAME))
456:           && !isValidEth69Status(status)) {
457:         LOG.atDebug()
458:             .setMessage("{} sent invalid status message {}")
459:             .addArgument(peer::toString)
460:             .addArgument(status::toString)
461:             .log();
462:         peer.disconnect(DisconnectReason.SUBPROTOCOL_TRIGGERED_INVALID_STATUS_MESSAGE);
463:       } else {
464:         LOG.atDebug()
465:             .setMessage("Received status message from {}: {} with connection {}")
466:             .addArgument(peer::toString)
467:             .addArgument(status::toString)
468:             .addArgument(message::getConnection)
469:             .log();
470:         peer.registerStatusReceived(status, peer.getConnection());
471:       }
472:     } catch (final RLPException e) {
473:       LOG.atDebug()
474:           .setMessage("Unable to parse status message from peer {} {}")
475:           .addArgument(peer::getLoggableId)
476:           .addArgument(e)
477:           .log();
478:       // Parsing errors can happen when clients broadcast network ids outside the int range,
479:       // So just disconnect with "subprotocol" error rather than "breach of protocol".
480:       peer.disconnect(DisconnectReason.SUBPROTOCOL_TRIGGERED_UNPARSABLE_STATUS);
481:     }
482:   }
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/MergePeerFilter.java lines 35-90
```
35:   private Optional<Difficulty> powTerminalDifficulty = Optional.of(Difficulty.MAX_VALUE);
36:   private final StampedLock powTerminalDifficultyLock = new StampedLock();
37:   private final AtomicBoolean finalized = new AtomicBoolean(false);
38:   private static final Logger LOG = LoggerFactory.getLogger(MergePeerFilter.class);
39: 
40:   public boolean disconnectIfPoW(final StatusMessage status, final EthPeer peer) {
41:     long lockStamp = this.powTerminalDifficultyLock.readLock();
42:     try {
43:       if (this.powTerminalDifficulty.isPresent()
44:           && status.totalDifficulty().isPresent()
45:           && status.totalDifficulty().get().greaterThan(this.powTerminalDifficulty.get())) {
46:         LOG.debug(
47:             "Disconnecting peer with difficulty {}, likely still on PoW chain",
48:             status.totalDifficulty().get());
49:         peer.disconnect(DisconnectReason.SUBPROTOCOL_TRIGGERED_POW_DIFFICULTY);
50:         return true;
51:       } else {
52:         return false;
53:       }
54:     } finally {
55:       this.powTerminalDifficultyLock.unlockRead(lockStamp);
56:     }
57:   }
58: 
59:   public boolean disconnectIfGossipingBlocks(final Message message, final EthPeer peer) {
60:     final int code = message.getData().getCode();
61:     if (isFinalized()
62:         && (code == EthProtocolMessages.NEW_BLOCK
63:             || code == EthProtocolMessages.NEW_BLOCK_HASHES)) {
64:       LOG.debug("disconnecting peer for sending new blocks after transition to PoS");
65:       peer.disconnect(DisconnectReason.SUBPROTOCOL_TRIGGERED_POW_BLOCKS);
66:       return true;
67:     } else {
68:       return false;
69:     }
70:   }
71: 
72:   private boolean isFinalized() {
73:     return this.finalized.get();
74:   }
75: 
76:   @Override
77:   public void onNewUnverifiedForkchoice(final ForkchoiceEvent event) {
78:     if (event
79:         .hasValidFinalizedBlockHash()) { // forkchoices send finalized as 0 after ttd, but before an
80:       // epoch is
81:       // finalized
82:       this.finalized.set(true);
83:     }
84:   }
85: 
86:   @Override
87:   public void mergeStateChanged(
88:       final boolean isPoS,
89:       final Optional<Boolean> oldState,
90:       final Optional<Difficulty> difficultyStoppedAt) {
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthPeer.java lines 280-300
```
280:                             connectionToUse.getRemoteEnode(), messageData.getCode())));
281:       }
282:       return null;
283:     }
284:     // Check message size is within limits
285:     if (messageData.getSize() > maxMessageSize) {
286:       // This is a bug or else a misconfiguration of the max message size.
287:       LOG.error(
288:           "Dropping {} message to peer ({}) which exceeds local message size limit of {} bytes.  Message code: {}, Message Size: {}",
289:           protocolName,
290:           this,
291:           maxMessageSize,
292:           messageData.getCode(),
293:           messageData.getSize());
294:       return null;
295:     }
296: 
297:     if (requestManagers.containsKey(protocolName)) {
298:       final Map<Integer, RequestManager> managers = this.requestManagers.get(protocolName);
299:       if (managers.containsKey(messageData.getCode())) {
300:         return sendRequest(managers.get(messageData.getCode()), messageData);
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthPeer.java lines 400-420
```
400:    * Determines the validity of a message received from a peer. A message is considered valid if
401:    * either of the following conditions are met: 1) The message is a request type message (e.g.
402:    * GET_BLOCK_HEADERS), or 2) The message is a response type message (e.g. BLOCK_HEADERS), the node
403:    * has made at least 1 request for that type of message (i.e. it has sent at least 1
404:    * GET_BLOCK_HEADERS request), and it has at least 1 outstanding request of that type which it
405:    * expects to receive a response for.
406:    *
407:    * @param message The message being validated
408:    * @param protocolName The protocol type of the message
409:    * @return true if the message is valid as per the above logic, otherwise false.
410:    */
411:   public boolean validateReceivedMessage(final EthMessage message, final String protocolName) {
412:     checkArgument(message.getPeer().equals(this), "Mismatched message sent to peer for dispatch");
413:     return getRequestManager(protocolName, message.getData().getCode())
414:         .map(requestManager -> requestManager.outstandingRequests() != 0)
415:         .orElse(true);
416:   }
417: 
418:   /**
419:    * Routes messages originating from this peer to listeners.
420:    *
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/RequestManager.java lines 38-90
```
38: 
39:   private static final Logger LOG = LoggerFactory.getLogger(RequestManager.class);
40:   private final AtomicLong requestIdCounter =
41:       new AtomicLong(1); // some clients have issues encoding zero
42:   private final Map<BigInteger, ResponseStream> responseStreams = new ConcurrentHashMap<>();
43:   private final EthPeer peer;
44:   private final String protocolName;
45: 
46:   private final AtomicInteger outstandingRequests = new AtomicInteger(0);
47: 
48:   public RequestManager(final EthPeer peer, final String protocolName) {
49:     this.peer = peer;
50:     this.protocolName = protocolName;
51:   }
52: 
53:   public int outstandingRequests() {
54:     return outstandingRequests.get();
55:   }
56: 
57:   public String getProtocolName() {
58:     return protocolName;
59:   }
60: 
61:   public ResponseStream dispatchRequest(final RequestSender sender, final MessageData messageData)
62:       throws PeerNotConnected {
63:     outstandingRequests.incrementAndGet();
64:     final BigInteger requestId = BigInteger.valueOf(requestIdCounter.getAndIncrement());
65:     final ResponseStream stream = createStream(requestId);
66:     sender.send(messageData.wrapMessageData(requestId));
67:     return stream;
68:   }
69: 
70:   public void dispatchResponse(final EthMessage ethMessage) {
71:     try {
72:       final Map.Entry<BigInteger, MessageData> requestIdAndEthMessage =
73:           ethMessage.getData().unwrapMessageData();
74:       Optional.ofNullable(responseStreams.get(requestIdAndEthMessage.getKey()))
75:           .ifPresentOrElse(
76:               responseStream -> {
77:                 responseStream.releaseOutstandingRequest();
78:                 responseStream.processMessage(requestIdAndEthMessage.getValue());
79:               },
80:               // Consider incorrect requestIds to be a useless response; too
81:               // many of these and we will disconnect.
82:               () -> peer.recordUselessResponse("Request ID incorrect"));
83:     } catch (final RLPException e) {
84:       LOG.debug(
85:           "Received malformed message code={} data={} (BREACH_OF_PROTOCOL), disconnecting: {}",
86:           ethMessage.getData().getCode(),
87:           ethMessage.getData(),
88:           peer,
89:           e);
90: 
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthPeers.java lines 88-170
```
88:           .thenComparing(EthPeerImmutableAttributes::lastRequestTimestamp);
89:   public static final int NODE_ID_LENGTH = 64;
90:   public static final int USEFULL_PEER_SCORE_THRESHOLD = 102;
91:   private static final int SNAP2_RANK = 2;
92: 
93:   private final Map<Bytes, EthPeer> activeConnections = new ConcurrentHashMap<>();
94: 
95:   /**
96:    * Lower bound for the pre-STATUS (incomplete) connection cap, so that even very small {@code
97:    * --max-peers} values still tolerate a reasonable number of concurrent inbound handshakes.
98:    */
99:   private static final int INCOMPLETE_CONNECTIONS_CAP_FLOOR = 10;
100: 
101:   /**
102:    * Maximum number of connections that have completed the devp2p HELLO but not yet the eth STATUS
103:    * handshake that we retain. Bounds file-descriptor and heap growth from peers that connect and
104:    * never send STATUS, which are otherwise invisible to {@code --max-peers} accounting.
105:    */
106:   private final int maxIncompleteConnections;
107: 
108:   private final Cache<PeerConnection, EthPeer> incompleteConnections;
109:   private final Clock clock;
110:   private final List<NodeMessagePermissioningProvider> permissioningProviders;
111:   private final int maxMessageSize;
112:   private final Subscribers<ConnectCallback> connectCallbacks = Subscribers.create();
113:   private final Subscribers<DisconnectCallback> disconnectCallbacks = Subscribers.create();
114:   private final Collection<PendingPeerRequest> pendingRequests = new CopyOnWriteArrayList<>();
115:   private final int peerUpperBound;
116:   private final int maxRemotelyInitiatedConnections;
117:   private final Boolean randomPeerPriority;
118:   private final Bytes nodeIdMask = Bytes.random(NODE_ID_LENGTH);
119:   private final Supplier<ProtocolSpec> currentProtocolSpecSupplier;
120:   private final SyncMode syncMode;
121:   private final ForkIdManager forkIdManager;
122:   private final int snapServerTargetNumber;
123:   private final boolean shouldLimitRemoteConnections;
124: 
125:   private Comparator<EthPeerImmutableAttributes> bestPeerComparator;
126:   private final Bytes localNodeId;
127:   private RlpxAgent rlpxAgent;
128: 
129:   private final Counter connectedPeersCounter;
130:   private ChainHeadTracker tracker;
131:   private SnapServerChecker snapServerChecker;
132:   private boolean snapServerPeersNeeded = false;
133:   private Supplier<TrailingPeerRequirements> trailingPeerRequirementsSupplier =
134:       () -> TrailingPeerRequirements.UNRESTRICTED;
135: 
136:   public EthPeers(
137:       final Supplier<ProtocolSpec> currentProtocolSpecSupplier,
138:       final Clock clock,
139:       final MetricsSystem metricsSystem,
140:       final int maxMessageSize,
141:       final List<NodeMessagePermissioningProvider> permissioningProviders,
142:       final Bytes localNodeId,
143:       final int peerUpperBound,
144:       final int maxRemotelyInitiatedConnections,
145:       final Boolean randomPeerPriority,
146:       final SyncMode syncMode,
147:       final ForkIdManager forkIdManager) {
148:     this.currentProtocolSpecSupplier = currentProtocolSpecSupplier;
149:     this.clock = clock;
150:     this.permissioningProviders = permissioningProviders;
151:     this.maxMessageSize = maxMessageSize;
152:     this.bestPeerComparator = TOTAL_DIFFICULTY_THEN_HEIGHT;
153:     this.localNodeId = localNodeId;
154:     this.peerUpperBound = peerUpperBound;
155:     this.maxRemotelyInitiatedConnections = maxRemotelyInitiatedConnections;
156:     this.randomPeerPriority = randomPeerPriority;
157:     LOG.trace("MaxPeers: {}, Max Remote: {}", peerUpperBound, maxRemotelyInitiatedConnections);
158:     this.syncMode = syncMode;
159:     this.forkIdManager = forkIdManager;
160:     this.snapServerTargetNumber =
161:         peerUpperBound / 2; // 50% of peers should be snap servers while snap syncing
162:     this.shouldLimitRemoteConnections = maxRemotelyInitiatedConnections < peerUpperBound;
163:     this.maxIncompleteConnections = Math.max(peerUpperBound * 2, INCOMPLETE_CONNECTIONS_CAP_FLOOR);
164:     this.incompleteConnections =
165:         CacheBuilder.newBuilder()
166:             .maximumSize(maxIncompleteConnections)
167:             .expireAfterWrite(Duration.ofSeconds(20L))
168:             .concurrencyLevel(1)
169:             .removalListener(this::onCacheRemoval)
170:             .build();
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthPeers.java lines 610-650
```
610:   }
611: 
612:   private void ethPeerStatusExchanged(final EthPeer peer) {
613:     // We have a connection to a peer that is on the right chain and is willing to connect to us.
614:     // Find out what the EthPeer block height is and whether it can serve snap data (if we are doing
615:     // snap sync)
616:     LOG.debug("Peer {} status exchanged", peer);
617:     assert tracker != null : "ChainHeadTracker must be set before EthPeers can be used";
618:     CompletableFuture<BlockHeader> future = tracker.getBestHeaderFromPeer(peer);
619: 
620:     future.whenComplete(
621:         (peerHeadBlockHeader, error) -> {
622:           if (peerHeadBlockHeader == null) {
623:             LOG.debug(
624:                 "Failed to retrieve chain head info. Disconnecting {}... {}",
625:                 peer.getLoggableId(),
626:                 error);
627:             peer.disconnect(
628:                 DisconnectMessage.DisconnectReason.USELESS_PEER_FAILED_TO_RETRIEVE_CHAIN_HEAD);
629:           } else {
630: 
631:             // we can check trailing peers now
632:             final TrailingPeerRequirements trailingPeerRequirements =
633:                 trailingPeerRequirementsSupplier.get();
634:             if (trailingPeerRequirements != null) {
635:               if (peer.chainState().getEstimatedHeight()
636:                   < trailingPeerRequirements.getMinimumHeightToBeUpToDate()) {
637:                 if (!(getNumTrailingPeers(trailingPeerRequirements.getMinimumHeightToBeUpToDate())
638:                     < trailingPeerRequirements.getMaxTrailingPeers())) {
639:                   LOG.atTrace()
640:                       .setMessage(
641:                           "Adding trailing peer {} would exceed max trailing peers {}. Disconnecting...")
642:                       .addArgument(peer.getLoggableId())
643:                       .addArgument(trailingPeerRequirements.getMaxTrailingPeers())
644:                       .log();
645:                   peer.disconnect(
646:                       DisconnectMessage.DisconnectReason.USELESS_PEER_EXCEEDS_TRAILING_PEERS);
647:                   return;
648:                 }
649:               }
650:             }
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthPeers.java lines 735-790
```
735:   }
736: 
737:   private int compareByMaskedNodeId(final PeerConnection a, final PeerConnection b) {
738:     return a.getPeer().getId().xor(nodeIdMask).compareTo(b.getPeer().getId().xor(nodeIdMask));
739:   }
740: 
741:   private void enforceRemoteConnectionLimits() {
742:     if (!shouldLimitRemoteConnections || peerCount() < maxRemotelyInitiatedConnections) {
743:       // Nothing to do
744:       return;
745:     }
746: 
747:     getActivePrioritizedPeers()
748:         .filter(p -> p.getConnection().inboundInitiated())
749:         .filter(p -> !canExceedPeerLimits(p.getId()))
750:         .skip(maxRemotelyInitiatedConnections)
751:         .forEach(
752:             conn -> {
753:               LOG.trace(
754:                   "Too many remotely initiated connections. Disconnect low-priority connection: {}, maxRemote={}",
755:                   conn,
756:                   maxRemotelyInitiatedConnections);
757:               conn.disconnect(DisconnectMessage.DisconnectReason.TOO_MANY_PEERS);
758:             });
759:   }
760: 
761:   private Stream<EthPeer> getActivePrioritizedPeers() {
762:     return activeConnections.values().stream()
763:         .filter(p -> !p.isDisconnected())
764:         .sorted(this::comparePeerPriorities);
765:   }
766: 
767:   private void enforceConnectionLimits() {
768:     if (peerCount() < peerUpperBound) {
769:       // Nothing to do - we're under our limits
770:       return;
771:     }
772:     getActivePrioritizedPeers()
773:         .skip(peerUpperBound)
774:         .map(EthPeer::getConnection)
775:         .filter(c -> !canExceedPeerLimits(c.getPeer().getId()))
776:         .forEach(
777:             conn -> {
778:               LOG.trace(
779:                   "Too many connections. Disconnect low-priority connection: {}, maxConnections={}",
780:                   conn,
781:                   peerUpperBound);
782:               conn.disconnect(DisconnectMessage.DisconnectReason.TOO_MANY_PEERS);
783:             });
784:   }
785: 
786:   private boolean inboundInitiatedConnectionLimitExceeded() {
787:     return shouldLimitRemoteConnections
788:         && countUntrustedRemotelyInitiatedConnections() > maxRemotelyInitiatedConnections;
789:   }
790: 
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthPeers.java lines 810-835
```
810:       return;
811:     }
812: 
813:     final boolean isCurrentConnectionOfPeer =
814:         peer != null && evictedConnection.equals(peer.getConnection());
815:     if (isCurrentConnectionOfPeer && peer.statusHasBeenReceived()) {
816:       // The peer completed (or is completing) the eth STATUS handshake and is being promoted to an
817:       // active connection; its incomplete-cache entry is expiring naturally. Leave the live
818:       // connection alone - it is (or will be) tracked in activeConnections.
819:       return;
820:     }
821: 
822:     // Either a superseded connection (the peer reconnected with a different connection), or a
823:     // connection that completed the devp2p HELLO but never sent eth STATUS and has now been evicted
824:     // (20s expiry, or pushed out of the bounded cache). Close the socket so evicted pre-STATUS
825:     // connections cannot leak file descriptors or heap while remaining invisible to --max-peers.
826:     DisconnectReason reason =
827:         isCurrentConnectionOfPeer
828:             ? DisconnectMessage.DisconnectReason.TIMEOUT
829:             : DisconnectMessage.DisconnectReason.ALREADY_CONNECTED;
830: 
831:     LOG.atTrace()
832:         .setMessage(
833:             "Closing pre-STATUS connection {} evicted from incomplete-connection cache, reason {}")
834:         .addArgument(evictedConnection::getPeerInfo)
835:         .addArgument(reason)
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthPeers.java lines 858-905
```
858: 
859:     final Bytes id = peer.getId();
860:     if (!randomPeerPriority) {
861: 
862:       final Optional<EthPeer> worseSnapPeer =
863:           peerCount() >= peerUpperBound ? worseSnapPeer(peer) : Optional.empty();
864:       if (worseSnapPeer.isPresent()) {
865:         replacePeer(worseSnapPeer.get(), peer);
866:       } else if (peerCount() >= peerUpperBound) {
867:         final long numSnapServers = numberOfSnapServers();
868:         final boolean inboundLimitExceeded = inboundInitiatedConnectionLimitExceeded();
869:         // three reasons why we would disconnect an existing peer to accommodate the new peer
870:         if (canExceedPeerLimits(id)
871:             || (syncMode != SyncMode.SNAP2
872:                 && snapServerPeersNeeded
873:                 && numSnapServers < snapServerTargetNumber
874:                 && peer.isServingSnap())
875:             || (inboundLimitExceeded && !peer.getConnection().inboundInitiated())) {
876: 
877:           final boolean filterOutSnapServers =
878:               snapServerPeersNeeded && (numSnapServers <= snapServerTargetNumber);
879: 
880:           // find and disconnect the least useful peer we can disconnect
881:           activeConnections.values().stream()
882:               .filter(p -> !canExceedPeerLimits(p.getId()))
883:               .map(EthPeerImmutableAttributes::from)
884:               .filter(filterOutSnapServers ? p -> !p.isServingSnap() : p -> true)
885:               .filter(inboundLimitExceeded ? p -> p.isInboundInitiated() : p -> true)
886:               .min(MOST_USEFUL_PEER)
887:               .ifPresentOrElse(
888:                   pe -> replacePeer(pe.ethPeer(), peer),
889:                   () -> // disconnect the least useful peer
890:                   activeConnections.values().stream()
891:                           .filter(p -> !canExceedPeerLimits(p.getId()))
892:                           .map(EthPeerImmutableAttributes::from)
893:                           .min(MOST_USEFUL_PEER)
894:                           .ifPresent(p -> replacePeer(p.ethPeer(), peer)));
895:         } else {
896:           LOG.atTrace()
897:               .setMessage(
898:                   "Too many peers. Disconnect peer {} with connection: {}, max connections {}")
899:               .addArgument(peer.getLoggableId())
900:               .addArgument(connection)
901:               .addArgument(peerUpperBound)
902:               .log();
903:           connection.disconnect(DisconnectMessage.DisconnectReason.TOO_MANY_PEERS);
904:           return false;
905:         }
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/EthServer.java lines 75-200
```
75:     this.registerResponseConstructors();
76:   }
77: 
78:   private void registerResponseConstructors() {
79:     final int maxMessageSize = ethereumWireProtocolConfiguration.getMaxMessageSize();
80: 
81:     ethMessages.registerResponseConstructor(
82:         EthProtocolMessages.GET_BLOCK_HEADERS,
83:         (peer, messageData, capability) ->
84:             constructGetHeadersResponse(
85:                 blockchain,
86:                 messageData,
87:                 ethereumWireProtocolConfiguration.getMaxGetBlockHeaders(),
88:                 maxMessageSize));
89:     ethMessages.registerResponseConstructor(
90:         EthProtocolMessages.GET_BLOCK_BODIES,
91:         (peer, messageData, capability) ->
92:             constructGetBodiesResponse(
93:                 blockchain,
94:                 messageData,
95:                 ethereumWireProtocolConfiguration.getMaxGetBlockBodies(),
96:                 maxMessageSize));
97:     ethMessages.registerResponseConstructor(
98:         EthProtocolMessages.GET_RECEIPTS,
99:         (peer, messageData, capability) -> {
100:           if (EthProtocol.isEth70Compatible(capability)) {
101:             return constructGetPaginatedReceiptsResponse(
102:                 peer,
103:                 blockchain,
104:                 messageData,
105:                 ethereumWireProtocolConfiguration.getMaxGetReceipts(),
106:                 maxMessageSize);
107:           }
108:           return constructGetReceiptsResponse(
109:               blockchain,
110:               messageData,
111:               ethereumWireProtocolConfiguration.getMaxGetReceipts(),
112:               maxMessageSize,
113:               capability);
114:         });
115:     ethMessages.registerResponseConstructor(
116:         EthProtocolMessages.GET_POOLED_TRANSACTIONS,
117:         (peer, messageData, capability) ->
118:             constructGetPooledTransactionsResponse(
119:                 transactionPool,
120:                 peer,
121:                 messageData,
122:                 ethereumWireProtocolConfiguration.getMaxGetPooledTransactions(),
123:                 maxMessageSize,
124:                 capability));
125:     ethMessages.registerResponseConstructor(
126:         EthProtocolMessages.GET_BLOCK_ACCESS_LISTS,
127:         (peer, messageData, capability) ->
128:             constructGetBlockAccessListsResponse(
129:                 blockchain,
130:                 messageData,
131:                 ethereumWireProtocolConfiguration.getMaxGetBlockAccessLists(),
132:                 maxMessageSize));
133:   }
134: 
135:   static MessageData constructGetHeadersResponse(
136:       final Blockchain blockchain,
137:       final MessageData message,
138:       final int requestLimit,
139:       final int maxMessageSize) {
140:     // Extract parameters from request
141:     final GetBlockHeadersMessage getHeaders = GetBlockHeadersMessage.readFrom(message);
142:     final Optional<Hash> hash = getHeaders.hash();
143:     final int skip = getHeaders.skip();
144:     final int maxHeaders = Math.min(requestLimit, getHeaders.maxHeaders());
145:     final boolean reversed = getHeaders.reverse();
146:     final BlockHeader firstHeader;
147:     // Query first header by hash or number depending on request arguments
148:     if (hash.isPresent()) {
149:       final Hash startHash = hash.get();
150:       firstHeader = blockchain.getBlockHeader(startHash).orElse(null);
151:     } else {
152:       final long firstNumber = getHeaders.blockNumber().getAsLong();
153:       firstHeader = blockchain.getBlockHeader(firstNumber).orElse(null);
154:     }
155: 
156:     // The initial header was not found, nothing to return
157:     if (firstHeader == null) {
158:       return BlockHeadersMessage.create(Collections.emptyList());
159:     }
160: 
161:     // Encode the first header
162:     int responseSizeEstimate = RLP.MAX_PREFIX_SIZE;
163:     final BytesValueRLPOutput rlp = new BytesValueRLPOutput();
164:     rlp.startList();
165:     final Bytes firstEncodedHeader = RLP.encode(firstHeader::writeTo);
166:     if (responseSizeEstimate + firstEncodedHeader.size() > maxMessageSize) {
167:       return BlockHeadersMessage.create(Collections.emptyList());
168:     }
169:     responseSizeEstimate += firstEncodedHeader.size();
170:     rlp.writeRaw(firstEncodedHeader);
171:     // Collect and encode the remaining headers
172:     final long numberDelta = reversed ? -(skip + 1) : (skip + 1);
173:     for (int i = 1; i < maxHeaders; i++) {
174:       final long blockNumber = firstHeader.getNumber() + i * numberDelta;
175:       if (blockNumber < BlockHeader.GENESIS_BLOCK_NUMBER) {
176:         break;
177:       }
178:       final Optional<BlockHeader> maybeHeader = blockchain.getBlockHeader(blockNumber);
179:       if (maybeHeader.isEmpty()) {
180:         break;
181:       }
182:       final BytesValueRLPOutput headerRlp = new BytesValueRLPOutput();
183:       maybeHeader.get().writeTo(headerRlp);
184:       final int encodedSize = headerRlp.encodedSize();
185:       if (responseSizeEstimate + encodedSize > maxMessageSize) {
186:         break;
187:       }
188:       responseSizeEstimate += encodedSize;
189:       rlp.writeRaw(headerRlp.encoded());
190:     }
191:     rlp.endList();
192: 
193:     return BlockHeadersMessage.createUnsafe(rlp.encoded());
194:   }
195: 
196:   static MessageData constructGetBodiesResponse(
197:       final Blockchain blockchain,
198:       final MessageData message,
199:       final int requestLimit,
200:       final int maxMessageSize) {
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/peertask/PeerTaskExecutor.java lines 140-230
```
140:         try (final OperationTimer.TimingContext ignored =
141:             requestTimer.labels(taskClassName).startTimer()) {
142:           inflightRequestCountForThisTaskClass.incrementAndGet();
143: 
144:           MessageData responseMessageData =
145:               requestSender.sendRequest(peerTaskSubProtocol, requestMessageData, peer);
146: 
147:           if (responseMessageData == null) {
148:             throw new InvalidPeerTaskResponseException("Null response");
149:           }
150: 
151:           try {
152:             result = peerTask.processResponse(responseMessageData, agreedCapabilities);
153:           } catch (final RLPException e) {
154:             throw new MalformedRlpFromPeerException(e, responseMessageData.getData());
155:           }
156:         } finally {
157:           inflightRequestCountForThisTaskClass.decrementAndGet();
158:         }
159: 
160:         PeerTaskValidationResponse validationResponse = peerTask.validateResult(result);
161:         if (validationResponse == PeerTaskValidationResponse.RESULTS_VALID_AND_GOOD) {
162:           peer.recordUsefulResponse();
163:           executorResult =
164:               new PeerTaskExecutorResult<>(
165:                   Optional.ofNullable(result), PeerTaskExecutorResponseCode.SUCCESS, List.of(peer));
166:           peerTask.postProcessResult(executorResult);
167:         } else {
168:           LOG.debug(
169:               "Invalid response {} found for {} from peer {}",
170:               validationResponse,
171:               taskClassName,
172:               peer.getLoggableId());
173:           if (validationResponse.recordUselessResponse()) {
174:             peer.recordUselessResponse(taskClassName);
175:           }
176:           validationResponse.getDisconnectReason().ifPresent(peer::disconnect);
177:           executorResult =
178:               new PeerTaskExecutorResult<>(
179:                   Optional.ofNullable(result),
180:                   PeerTaskExecutorResponseCode.INVALID_RESPONSE,
181:                   List.of(peer));
182:         }
183: 
184:       } catch (PeerNotConnected e) {
185:         executorResult =
186:             new PeerTaskExecutorResult<>(
187:                 Optional.empty(), PeerTaskExecutorResponseCode.PEER_DISCONNECTED, List.of(peer));
188: 
189:       } catch (InterruptedException e) {
190:         Thread.currentThread().interrupt();
191:         peer.recordRequestTimeout(peerTaskSubProtocol.getName(), requestMessageData.getCode());
192:         timeoutCounter.labels(taskClassName).inc();
193:         LOG.debug("Interrupted executing {} against peer {}", taskClassName, peer.getLoggableId());
194:         executorResult =
195:             new PeerTaskExecutorResult<>(
196:                 Optional.empty(), PeerTaskExecutorResponseCode.TIMEOUT, List.of(peer));
197: 
198:       } catch (TimeoutException e) {
199:         peer.recordRequestTimeout(peerTaskSubProtocol.getName(), requestMessageData.getCode());
200:         timeoutCounter.labels(taskClassName).inc();
201:         LOG.debug("Timeout executing {} against peer {}", taskClassName, peer.getLoggableId());
202:         executorResult =
203:             new PeerTaskExecutorResult<>(
204:                 Optional.empty(), PeerTaskExecutorResponseCode.TIMEOUT, List.of(peer));
205: 
206:       } catch (InvalidPeerTaskResponseException e) {
207:         peer.recordUselessResponse(e.getMessage());
208:         invalidResponseCounter.labels(taskClassName).inc();
209:         LOG.debug(
210:             "Invalid response found for {} from peer {}", taskClassName, peer.getLoggableId(), e);
211:         executorResult =
212:             new PeerTaskExecutorResult<>(
213:                 Optional.empty(), PeerTaskExecutorResponseCode.INVALID_RESPONSE, List.of(peer));
214: 
215:       } catch (MalformedRlpFromPeerException e) {
216:         // Peer sent us malformed data - disconnect
217:         LOG.debug(
218:             "Disconnecting with BREACH_OF_PROTOCOL due to malformed message: {}",
219:             peer.getLoggableId(),
220:             e);
221:         LOG.trace("Peer {} Malformed message data: {}", peer, e.getMessageData());
222:         peer.disconnect(DisconnectReason.BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
223:         executorResult =
224:             new PeerTaskExecutorResult<>(
225:                 Optional.empty(), PeerTaskExecutorResponseCode.PEER_DISCONNECTED, List.of(peer));
226: 
227:       } catch (Exception e) {
228:         internalExceptionCounter.labels(taskClassName).inc();
229:         LOG.error("Server error found for {} from peer {}", taskClassName, peer.getLoggableId(), e);
230:         executorResult =
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/peertask/PeerTaskValidationResponse.java lines 18-40
```
18: 
19: import java.util.Optional;
20: 
21: public enum PeerTaskValidationResponse {
22:   NO_RESULTS_RETURNED(null, false),
23:   TOO_MANY_RESULTS_RETURNED(null, true),
24:   RESULTS_DO_NOT_MATCH_QUERY(null, true),
25:   NON_SEQUENTIAL_HEADERS_RETURNED(
26:       DisconnectMessage.DisconnectReason.BREACH_OF_PROTOCOL_NON_SEQUENTIAL_HEADERS, true),
27:   RESULTS_VALID_AND_GOOD(null, false),
28:   INVALID_RECEIPT_RETURNED(DisconnectMessage.DisconnectReason.INVALID_RECEIPT_RECEIVED, true);
29:   private final Optional<DisconnectMessage.DisconnectReason> disconnectReason;
30:   private final boolean recordUselessResponse;
31: 
32:   PeerTaskValidationResponse(
33:       final DisconnectMessage.DisconnectReason disconnectReason,
34:       final boolean recordUselessResponse) {
35:     this.disconnectReason = Optional.ofNullable(disconnectReason);
36:     this.recordUselessResponse = recordUselessResponse;
37:   }
38: 
39:   public Optional<DisconnectMessage.DisconnectReason> getDisconnectReason() {
40:     return disconnectReason;
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/peertask/task/GetPooledTransactionsFromPeerTask.java lines 120-190
```
120:     // Only an eth/72 peer may answer with the blob payloads elided, so the version negotiated with
121:     // this peer decides whether that form is even decodable: from any other peer it is a malformed
122:     // response.
123:     final boolean eth72 = agreedCapabilities.stream().anyMatch(EthProtocol::isEth72Compatible);
124:     final List<Transaction> responseTransactions;
125:     try {
126:       responseTransactions =
127:           pooledTransactionsMessage.transactions(
128:               hashes.size(),
129:               eth72
130:                   ? EncodingContext.POOLED_TRANSACTION_ETH_72
131:                   : EncodingContext.POOLED_TRANSACTION,
132:               codeDelegationListLimit);
133:     } catch (RLPException e) {
134:       throw new MalformedRlpFromPeerException(e, messageData.getData());
135:     }
136: 
137:     if (!announcementsByHash.isEmpty()) {
138:       // An eth/72 peer announces the size of the blob-elided form, which is what it just sent us.
139:       for (final Transaction tx : responseTransactions) {
140:         final TransactionAnnouncement ann = announcementsByHash.get(tx.getHash());
141:         if (ann == null) {
142:           continue;
143:         }
144:         if (!ann.type().equals(tx.getType())) {
145:           throw new MalformedRlpFromPeerException(
146:               "Transaction type mismatch for hash "
147:                   + tx.getHash()
148:                   + ": announced "
149:                   + ann.type()
150:                   + " but received "
151:                   + tx.getType(),
152:               messageData.getData());
153:         }
154:         final int receivedSize =
155:             eth72 ? tx.getSizeForEth72Announcement() : tx.getSizeForAnnouncement();
156:         if (ann.size() != receivedSize) {
157:           throw new MalformedRlpFromPeerException(
158:               "Transaction size mismatch for hash "
159:                   + tx.getHash()
160:                   + ": announced "
161:                   + ann.size()
162:                   + " but received "
163:                   + receivedSize,
164:               messageData.getData());
165:         }
166:       }
167:     }
168:     return responseTransactions;
169:   }
170: 
171:   @Override
172:   public Predicate<EthPeerImmutableAttributes> getPeerRequirementFilter() {
173:     return (peer) -> true;
174:   }
175: 
176:   @Override
177:   public PeerTaskValidationResponse validateResult(final List<Transaction> result) {
178:     // Unavailable transactions may be omitted, but responses must preserve request order.
179:     final List<Hash> responseHashes = result.stream().map(Transaction::getHash).toList();
180:     final Set<Hash> responseHashSet = Set.copyOf(responseHashes);
181:     final List<Hash> requestedHashesInResponse =
182:         hashes.stream().filter(responseHashSet::contains).toList();
183:     return requestedHashesInResponse.equals(responseHashes)
184:         ? PeerTaskValidationResponse.RESULTS_VALID_AND_GOOD
185:         : PeerTaskValidationResponse.RESULTS_DO_NOT_MATCH_QUERY;
186:   }
187: }
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/peertask/task/GetSyncReceiptsFromPeerTask.java lines 205-262
```
205:   @Override
206:   public PeerTaskValidationResponse validateResult(final Response result) {
207:     // the partial list includes the receipts already received, so it must grow
208:     if (result.completeCount() == 0
209:         && result.lastBlockPartialReceipts().size() <= request.firstBlockPartialReceipts().size()) {
210:       return PeerTaskValidationResponse.NO_RESULTS_RETURNED;
211:     }
212: 
213:     for (final Map.Entry<SyncBlock, List<SyncTransactionReceipt>> entry :
214:         result.completeReceiptsByBlock.entrySet()) {
215:       final SyncBlock requestedBlock = entry.getKey();
216:       final List<SyncTransactionReceipt> receivedReceiptsForBlock = entry.getValue();
217: 
218:       // verify that the receipts count is within bounds for every received block
219:       if (receivedReceiptsForBlock.size() > requestedBlock.getBody().getTransactionCount()) {
220:         return PeerTaskValidationResponse.TOO_MANY_RESULTS_RETURNED;
221:       }
222: 
223:       // ensure the calculated receipts root matches the one in the requested block header
224:       if (!receiptsRootMatches(requestedBlock.getHeader(), receivedReceiptsForBlock)) {
225:         return PeerTaskValidationResponse.RESULTS_DO_NOT_MATCH_QUERY;
226:       }
227:     }
228: 
229:     if (!result.lastBlockPartialReceipts().isEmpty()) {
230:       final PeerTaskValidationResponse tooManyResultsReturned = validatePartialReceiptList(result);
231:       if (tooManyResultsReturned != null) return tooManyResultsReturned;
232:     }
233: 
234:     return PeerTaskValidationResponse.RESULTS_VALID_AND_GOOD;
235:   }
236: 
237:   private @Nullable PeerTaskValidationResponse validatePartialReceiptList(final Response result) {
238:     final SyncBlock lastBlockReceived = request.blocks.get(result.completeReceiptsByBlock().size());
239:     final List<SyncTransactionReceipt> lastBlockPartialReceipts = result.lastBlockPartialReceipts();
240: 
241:     if (lastBlockPartialReceipts.size() > lastBlockReceived.getBody().getTransactionCount()) {
242:       return PeerTaskValidationResponse.TOO_MANY_RESULTS_RETURNED;
243:     }
244: 
245:     final long txGasLimitUpperBound = calculateTxGasLimitUpperBound(lastBlockReceived);
246: 
247:     // check that each receipt in partial list is within size bounds
248:     long cumulativeReceiptSize = 0;
249:     for (int i = 0; i < lastBlockPartialReceipts.size(); i++) {
250:       final SyncTransactionReceipt receipt = lastBlockPartialReceipts.get(i);
251:       final long receiptSize = receipt.getRlpBytes().size();
252:       if (receiptSize > txGasLimitUpperBound / 8) {
253:         return PeerTaskValidationResponse.INVALID_RECEIPT_RETURNED;
254:       }
255:       cumulativeReceiptSize += receiptSize;
256:       if (cumulativeReceiptSize > lastBlockReceived.getHeader().getGasLimit() / 8) {
257:         return PeerTaskValidationResponse.INVALID_RECEIPT_RETURNED;
258:       }
259:     }
260:     return null;
261:   }
262: 
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/manager/task/BufferedGetPooledTransactionsFromPeerFetcher.java lines 40-100
```
40: 
41: public class BufferedGetPooledTransactionsFromPeerFetcher {
42:   private static final Logger LOG =
43:       LoggerFactory.getLogger(BufferedGetPooledTransactionsFromPeerFetcher.class);
44:   private static final AtomicInteger TASK_ID_GENERATOR = new AtomicInteger(0);
45:   @VisibleForTesting static final int MAX_HASHES = 256;
46: 
47:   private final TransactionPool transactionPool;
48:   private final PeerTransactionTracker transactionTracker;
49:   private final EthContext ethContext;
50:   private final EthPeer peer;
51:   private final int maxTransactionsMessageSize;
52: 
53:   public BufferedGetPooledTransactionsFromPeerFetcher(
54:       final EthContext ethContext,
55:       final EthPeer peer,
56:       final TransactionPool transactionPool,
57:       final PeerTransactionTracker transactionTracker,
58:       final int maxTransactionsMessageSize) {
59:     this.ethContext = ethContext;
60:     this.peer = peer;
61:     this.transactionPool = transactionPool;
62:     this.transactionTracker = transactionTracker;
63:     this.maxTransactionsMessageSize = maxTransactionsMessageSize;
64:   }
65: 
66:   public void requestTransactions() {
67:     final int taskId = TASK_ID_GENERATOR.incrementAndGet();
68:     int batch = 0;
69:     List<TransactionAnnouncement> announcementBatch =
70:         transactionTracker.claimAnnouncementsToRequestFromPeer(
71:             peer, MAX_HASHES, maxTransactionsMessageSize);
72:     List<Hash> batchToRequest = toModifiableHashList(announcementBatch);
73:     while (!batchToRequest.isEmpty()) {
74:       ++batch;
75:       final List<Hash> initialBatchContent = List.copyOf(batchToRequest);
76:       try {
77:         // retry until this batch is complete, in a best effort way,
78:         // since loop can be interrupted by a failure or an empty response.
79:         retryUntilBatchCompleteOrFailure(batchToRequest, announcementBatch, taskId, batch);
80:       } catch (final Throwable t) {
81:         LOG.atTrace()
82:             .setMessage(
83:                 "[{}:{}] Failed to retrieve transactions by hash from peer={}, requested hashes={}")
84:             .addArgument(taskId)
85:             .addArgument(batch)
86:             .addArgument(peer)
87:             .addArgument(batchToRequest)
88:             .setCause(t)
89:             .log();
90:       } finally {
91:         transactionTracker.consumedAnnouncements(initialBatchContent);
92:       }
93:       announcementBatch =
94:           transactionTracker.claimAnnouncementsToRequestFromPeer(
95:               peer, MAX_HASHES, maxTransactionsMessageSize);
96:       batchToRequest = toModifiableHashList(announcementBatch);
97:     }
98:   }
99: 
100:   private void retryUntilBatchCompleteOrFailure(
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/transactions/TransactionsMessageHandler.java lines 40-90
```
40:   private final AtomicBoolean isEnabled = new AtomicBoolean(false);
41: 
42:   public TransactionsMessageHandler(
43:       final EthScheduler scheduler,
44:       final TransactionsMessageProcessor transactionsMessageProcessor,
45:       final int txMsgKeepAliveSeconds,
46:       final int maxTransactionsMessageSize) {
47:     this.scheduler = scheduler;
48:     this.transactionsMessageProcessor = transactionsMessageProcessor;
49:     this.txMsgKeepAlive = Duration.ofSeconds(txMsgKeepAliveSeconds);
50:     this.maxTransactionsMessageSize = maxTransactionsMessageSize;
51:   }
52: 
53:   @Override
54:   public void exec(final EthMessage message) {
55:     if (isEnabled.get()) {
56:       final MessageData rawMessage = message.getData();
57:       if (rawMessage.getSize() > maxTransactionsMessageSize) {
58:         LOG.debug(
59:             "Oversized transactions message received ({} bytes), disconnecting: {}",
60:             rawMessage.getSize(),
61:             message.getPeer());
62:         message
63:             .getPeer()
64:             .disconnect(DisconnectReason.BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
65:         return;
66:       }
67:       final Instant startedAt = now();
68:       scheduler.scheduleTxWorkerTask(
69:           () -> {
70:             if (message.getPeer().isDisconnected()) {
71:               return;
72:             }
73:             final TransactionsMessage transactionsMessage;
74:             try {
75:               transactionsMessage = TransactionsMessage.readFrom(rawMessage);
76:             } catch (final Exception e) {
77:               LOG.debug(
78:                   "Malformed transactions message received (BREACH_OF_PROTOCOL), disconnecting: {}",
79:                   message.getPeer(),
80:                   e);
81:               message
82:                   .getPeer()
83:                   .disconnect(DisconnectReason.BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
84:               return;
85:             }
86:             transactionsMessageProcessor.processTransactionsMessage(
87:                 message.getPeer(), transactionsMessage, startedAt, txMsgKeepAlive);
88:           });
89:     }
90:   }
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/transactions/NewPooledTransactionHashesMessageHandler.java lines 50-95
```
50:     this.scheduler = scheduler;
51:     this.transactionsMessageProcessor = transactionsMessageProcessor;
52:     this.txMsgKeepAlive = Duration.ofSeconds(txMsgKeepAliveSeconds);
53:     this.maxNewPooledTransactionHashesMessageSize = maxNewPooledTransactionHashesMessageSize;
54:   }
55: 
56:   @Override
57:   public void exec(final EthMessage message) {
58:     if (isEnabled.get()) {
59:       final Capability capability = message.getPeer().getConnection().capability(EthProtocol.NAME);
60:       final MessageData rawMessage = message.getData();
61:       if (rawMessage.getSize() > maxNewPooledTransactionHashesMessageSize) {
62:         LOG.debug(
63:             "Oversized NewPooledTransactionHashes message received ({} bytes), disconnecting: {}",
64:             rawMessage.getSize(),
65:             message.getPeer());
66:         message
67:             .getPeer()
68:             .disconnect(DisconnectReason.BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
69:         return;
70:       }
71:       final Instant startedAt = now();
72:       scheduler.scheduleTxWorkerTask(
73:           () -> {
74:             if (message.getPeer().isDisconnected()) {
75:               return;
76:             }
77:             final NewPooledTransactionHashesMessage transactionsMessage;
78:             try {
79:               transactionsMessage =
80:                   NewPooledTransactionHashesMessage.readFrom(rawMessage, capability);
81:             } catch (final Exception e) {
82:               LOG.debug(
83:                   "Malformed pooled transaction hashes message received (BREACH_OF_PROTOCOL), disconnecting: {}",
84:                   message.getPeer(),
85:                   e);
86:               message
87:                   .getPeer()
88:                   .disconnect(DisconnectReason.BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
89:               return;
90:             }
91:             transactionsMessageProcessor.processNewPooledTransactionHashesMessage(
92:                 message.getPeer(), transactionsMessage, startedAt, txMsgKeepAlive);
93:           });
94:     }
95:   }
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/transactions/NewPooledTransactionHashesMessageProcessor.java lines 70-150
```
70: 
71:   void processNewPooledTransactionHashesMessage(
72:       final EthPeer peer,
73:       final NewPooledTransactionHashesMessage transactionsMessage,
74:       final Instant queueAt,
75:       final Duration keepAlive) {
76:     // Check if message is not expired.
77:     final var latency = Duration.between(queueAt, now());
78:     if (latency.compareTo(keepAlive) < 0) {
79:       processNewPooledTransactionHashesMessage(peer, transactionsMessage);
80:     } else {
81:       LOG.atTrace()
82:           .setMessage(
83:               "Ignoring expired transactions message: peer={}, latency={}, queuedAt={}, keepAlive={}, announcements={}")
84:           .addArgument(peer)
85:           .addArgument(latency)
86:           .addArgument(queueAt)
87:           .addArgument(keepAlive)
88:           .addArgument(
89:               () -> {
90:                 try {
91:                   return transactionsMessage.pendingTransactionAnnouncements(
92:                       maxAnnouncementsPerMessage);
93:                 } catch (final RLPException e) {
94:                   return e.getMessage();
95:                 }
96:               })
97:           .log();
98:       metrics.incrementExpiredMessages(METRIC_LABEL);
99:     }
100:   }
101: 
102:   private void processNewPooledTransactionHashesMessage(
103:       final EthPeer peer, final NewPooledTransactionHashesMessage transactionsMessage) {
104:     try {
105:       final List<TransactionAnnouncement> incomingAnnouncements =
106:           transactionsMessage.pendingTransactionAnnouncements(maxAnnouncementsPerMessage);
107: 
108:       final var freshAnnouncements =
109:           transactionTracker.receivedAnnouncements(peer, incomingAnnouncements);
110: 
111:       metrics.incrementAlreadySeenTransactions(
112:           METRIC_LABEL, incomingAnnouncements.size() - freshAnnouncements.size());
113: 
114:       LOG.atTrace()
115:           .setMessage(
116:               "Received pooled transaction hashes message: peer={}, incoming hashes={}, fresh hashes={}")
117:           .addArgument(peer)
118:           .addArgument(incomingAnnouncements)
119:           .addArgument(freshAnnouncements)
120:           .log();
121: 
122:       scheduledTasks.computeIfAbsent(
123:           peer,
124:           ethPeer ->
125:               ethContext
126:                   .getScheduler()
127:                   .scheduleFutureTaskWithFixedDelay(
128:                       new FetcherCreatorTask(
129:                           peer,
130:                           new BufferedGetPooledTransactionsFromPeerFetcher(
131:                               ethContext,
132:                               peer,
133:                               transactionPool,
134:                               transactionTracker,
135:                               maxTransactionsMessageSize)),
136:                       transactionPoolConfiguration
137:                           .getUnstable()
138:                           .getEth65TrxAnnouncedBufferingPeriod(),
139:                       transactionPoolConfiguration
140:                           .getUnstable()
141:                           .getEth65TrxAnnouncedBufferingPeriod()));
142:     } catch (final RLPException ex) {
143:       if (peer != null) {
144:         LOG.debug(
145:             "Malformed pooled transaction hashes message received (BREACH_OF_PROTOCOL), disconnecting: {}",
146:             peer,
147:             ex);
148:         LOG.trace("Message data: {}", transactionsMessage.getData());
149:         peer.disconnect(DisconnectReason.BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
150:       }
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/transactions/TransactionBroadcaster.java lines 40-140
```
40: public class TransactionBroadcaster
41:     implements TransactionBatchAddedListener, PendingTransactionDroppedListener {
42:   private static final Logger LOG = LoggerFactory.getLogger(TransactionBroadcaster.class);
43: 
44:   private static final EnumSet<TransactionType> ANNOUNCE_HASH_ONLY_TX_TYPES = EnumSet.of(BLOB);
45: 
46:   private static final Boolean HASH_ONLY_BROADCAST = Boolean.TRUE;
47:   private static final Boolean FULL_BROADCAST = Boolean.FALSE;
48: 
49:   private final PeerTransactionTracker transactionTracker;
50:   private final TransactionsMessageSender transactionsMessageSender;
51:   private final NewPooledTransactionHashesMessageSender newPooledTransactionHashesMessageSender;
52:   private final EthContext ethContext;
53:   private final Random random;
54: 
55:   public TransactionBroadcaster(
56:       final EthContext ethContext,
57:       final PeerTransactionTracker transactionTracker,
58:       final TransactionsMessageSender transactionsMessageSender,
59:       final NewPooledTransactionHashesMessageSender newPooledTransactionHashesMessageSender) {
60:     this(
61:         ethContext,
62:         transactionTracker,
63:         transactionsMessageSender,
64:         newPooledTransactionHashesMessageSender,
65:         null);
66:   }
67: 
68:   @VisibleForTesting
69:   protected TransactionBroadcaster(
70:       final EthContext ethContext,
71:       final PeerTransactionTracker transactionTracker,
72:       final TransactionsMessageSender transactionsMessageSender,
73:       final NewPooledTransactionHashesMessageSender newPooledTransactionHashesMessageSender,
74:       final Long seed) {
75:     this.transactionTracker = transactionTracker;
76:     this.transactionsMessageSender = transactionsMessageSender;
77:     this.newPooledTransactionHashesMessageSender = newPooledTransactionHashesMessageSender;
78:     this.ethContext = ethContext;
79:     this.random = seed != null ? new Random(seed) : new Random();
80:   }
81: 
82:   public void relayTransactionPoolTo(
83:       final EthPeer peer, final Collection<PendingTransaction> pendingTransactions) {
84:     if (!pendingTransactions.isEmpty()) {
85:       LOG.trace(
86:           "Send all txpool hashes, size={}, to newly connected peer={}",
87:           pendingTransactions.size(),
88:           peer);
89:       sendTransactionHashes(toTransactionList(pendingTransactions), List.of(peer));
90:     }
91:   }
92: 
93:   @Override
94:   public void onTransactionsAdded(final Collection<Transaction> transactions) {
95:     final int currPeerCount = ethContext.getEthPeers().peerCount();
96:     if (currPeerCount == 0) {
97:       return;
98:     }
99: 
100:     final int numPeersToSendFullTransactions = (int) Math.round(Math.sqrt(currPeerCount));
101: 
102:     final Map<Boolean, List<Transaction>> transactionByBroadcastMode =
103:         transactions.stream()
104:             .collect(
105:                 Collectors.partitioningBy(
106:                     tx -> ANNOUNCE_HASH_ONLY_TX_TYPES.contains(tx.getType())));
107: 
108:     final List<EthPeer> peers =
109:         ethContext
110:             .getEthPeers()
111:             .streamAvailablePeers()
112:             .map(EthPeerImmutableAttributes::ethPeer)
113:             .collect(Collectors.toCollection(ArrayList::new));
114: 
115:     Collections.shuffle(peers, random);
116: 
117:     final int actualNumPeersToSendFullTransactions =
118:         Math.min(numPeersToSendFullTransactions, peers.size());
119: 
120:     final List<EthPeer> sendFullTransactionsPeers =
121:         peers.subList(0, actualNumPeersToSendFullTransactions);
122:     final List<EthPeer> sendOnlyHashesPeers =
123:         peers.subList(actualNumPeersToSendFullTransactions, peers.size());
124: 
125:     LOG.atTrace()
126:         .setMessage("Sending full transactions to {} peers, transaction hashes only to {} peers")
127:         .addArgument(sendFullTransactionsPeers::size)
128:         .addArgument(sendOnlyHashesPeers::size)
129:         .log();
130: 
131:     sendToOnlyHashPeers(transactionByBroadcastMode, sendOnlyHashesPeers);
132:     sendToFullTransactionsPeers(transactionByBroadcastMode, sendFullTransactionsPeers);
133:   }
134: 
135:   private void sendToOnlyHashPeers(
136:       final Map<Boolean, List<Transaction>> txsByHashOnlyBroadcast,
137:       final List<EthPeer> hashOnlyPeers) {
138:     final List<Transaction> allTransactions =
139:         txsByHashOnlyBroadcast.values().stream().flatMap(List::stream).toList();
140: 
```

## ethereum/eth/src/main/java/org/hyperledger/besu/ethereum/eth/transactions/TransactionPoolConfiguration.java lines 38-116
```
38: 
39:   @Value.Immutable
40:   interface Unstable {
41:     Duration ETH65_TRX_ANNOUNCED_BUFFERING_PERIOD = Duration.ofMillis(500);
42:     int DEFAULT_TX_MSG_KEEP_ALIVE = 60;
43:     int DEFAULT_MAX_TRACKED_SEEN_TXS = 300_000;
44:     int DEFAULT_MAX_SEND_QUEUE_SIZE_PER_PEER = 100_000;
45:     boolean DEFAULT_PEER_TRACKER_FORGET_EVICTED_TXS = false;
46:     Duration DEFAULT_SAVE_RESTORE_TIMEOUT = Duration.ofMinutes(1);
47: 
48:     TransactionPoolConfiguration.Unstable DEFAULT =
49:         ImmutableTransactionPoolConfiguration.Unstable.builder().build();
50: 
51:     @Value.Default
52:     default Duration getEth65TrxAnnouncedBufferingPeriod() {
53:       return ETH65_TRX_ANNOUNCED_BUFFERING_PERIOD;
54:     }
55: 
56:     @Value.Default
57:     default int getTxMessageKeepAliveSeconds() {
58:       return DEFAULT_TX_MSG_KEEP_ALIVE;
59:     }
60: 
61:     @Value.Default
62:     default int getMaxTrackedSeenTxs() {
63:       return DEFAULT_MAX_TRACKED_SEEN_TXS;
64:     }
65: 
66:     @Value.Default
67:     default int getMaxSendQueueSizePerPeer() {
68:       return DEFAULT_MAX_SEND_QUEUE_SIZE_PER_PEER;
69:     }
70: 
71:     @Value.Default
72:     default boolean getPeerTrackerForgetEvictedTxs() {
73:       return DEFAULT_PEER_TRACKER_FORGET_EVICTED_TXS;
74:     }
75: 
76:     @Value.Default
77:     default Duration getSaveRestoreTimeout() {
78:       return DEFAULT_SAVE_RESTORE_TIMEOUT;
79:     }
80:   }
81: 
82:   enum Implementation {
83:     LEGACY, // Remove in future version
84:     LAYERED,
85:     SEQUENCED; // Synonym for LEGACY
86:   }
87: 
88:   String DEFAULT_SAVE_FILE_NAME = "txpool.dump";
89:   int DEFAULT_MAX_PENDING_TRANSACTIONS = 4096;
90:   Fraction DEFAULT_LIMIT_TX_POOL_BY_ACCOUNT_PERCENTAGE = Fraction.fromFloat(0.001f); // 0.1%
91:   int DEFAULT_TX_RETENTION_HOURS = 13;
92:   // -1 means disabled: the retention period is taken from DEFAULT_TX_RETENTION_HOURS
93:   int DEFAULT_TX_RETENTION_SECONDS = -1;
94:   Duration DEFAULT_TX_EVICTION_INTERVAL = Duration.ofMinutes(1);
95:   boolean DEFAULT_STRICT_TX_REPLAY_PROTECTION_ENABLED = false;
96:   Percentage DEFAULT_PRICE_BUMP = Percentage.fromInt(10);
97:   Percentage DEFAULT_BLOB_PRICE_BUMP = Percentage.fromInt(100);
98:   Wei DEFAULT_RPC_TX_FEE_CAP = Wei.fromEth(1);
99:   Wei DEFAULT_P2P_TX_FEE_CAP = Wei.MAX_WEI;
100:   boolean DEFAULT_NO_LOCAL_PRIORITY = false;
101:   boolean DEFAULT_ENABLE_SAVE_RESTORE = false;
102:   File DEFAULT_SAVE_FILE = new File(DEFAULT_SAVE_FILE_NAME);
103:   // 75 MB expressed in decimal bytes (75 * 10^6), not 75 MiB
104:   long DEFAULT_PENDING_TRANSACTIONS_LAYER_MAX_CAPACITY_BYTES = 75L * 1_000_000L;
105:   int DEFAULT_MAX_PRIORITIZED_TRANSACTIONS = 10000;
106:   EnumMap<TransactionType, Integer> DEFAULT_MAX_PRIORITIZED_TRANSACTIONS_BY_TYPE =
107:       new EnumMap<>(Map.of(TransactionType.BLOB, 21));
108:   int DEFAULT_MAX_FUTURE_BY_SENDER = 200;
109:   Implementation DEFAULT_TX_POOL_IMPLEMENTATION = Implementation.LAYERED;
110:   Set<Address> DEFAULT_PRIORITY_SENDERS = Set.of();
111:   Wei DEFAULT_TX_POOL_MIN_GAS_PRICE = Wei.of(1000);
112:   byte DEFAULT_TX_POOL_MIN_SCORE = -128;
113:   boolean DEFAULT_TX_POOL_ENABLE_BALANCE_CHECK = true;
114:   int DEFAULT_TX_POOL_MAX_TX_BYTES = 128 * 1024;
115: 
116:   TransactionPoolConfiguration DEFAULT = ImmutableTransactionPoolConfiguration.builder().build();
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/rlpx/RlpxFrameConstants.java lines 18-24
```
18: 
19:   private RlpxFrameConstants() {}
20: 
21:   public static final int LENGTH_MAX_MESSAGE_FRAME = 0xFFFFFF;
22:   public static final int LENGTH_FRAME_SIZE = 3;
23: }
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/rlpx/framing/Framer.java lines 320-345
```
320:     final Bytes idbv = RLP.decodeOne(Bytes.of(frameData[0]));
321:     final int id = idbv.isZero() || idbv.size() == 0 ? 0 : idbv.get(0);
322: 
323:     // Write message data to ByteBuf, decompressing as necessary
324:     if (compressionEnabled) {
325:       final int uncompressedLength;
326:       try {
327:         uncompressedLength = compressor.uncompressedLength(messageData);
328:       } catch (final FramingException fe) {
329:         if (compressionSuccessful) {
330:           throw fe;
331:         }
332:         // snappy-java rejects an implausible declared length before decompressing,
333:         // so this is also where a non-Snappy peer is first detected
334:         return downgradeToUncompressed(id, messageData);
335:       }
336:       if (uncompressedLength >= LENGTH_MAX_MESSAGE_FRAME) {
337:         throw error("Message size %s in excess of maximum length.", uncompressedLength);
338:       }
339: 
340:       if (!compressionSuccessful) {
341:         // First compressed message: decompress eagerly to validate and handle
342:         // the OpenEthereum/Parity fallback (non-Snappy peer detection via EIP-706)
343:         try {
344:           final byte[] decompressedMessageData = compressor.decompress(messageData);
345:           compressionSuccessful = true;
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/rlpx/connections/netty/DeFramer.java lines 60-170
```
60: 
61: final class DeFramer extends ByteToMessageDecoder {
62: 
63:   private static final Logger LOG = LoggerFactory.getLogger(DeFramer.class);
64: 
65:   // Maximum size of a HELLO message in bytes
66:   static final int MAX_HELLO_MESSAGE_SIZE = 2 * 1024;
67: 
68:   private final CompletableFuture<PeerConnection> connectFuture;
69: 
70:   private final PeerConnectionEventDispatcher connectionEventDispatcher;
71: 
72:   private final Framer framer;
73:   // those of the hello sent, as a capability added later is not in it
74:   private final List<Capability> localCapabilities;
75:   // The peer we are expecting to connect to, if such a peer is known
76:   private final Optional<Peer> expectedPeer;
77:   private final List<SubProtocol> subProtocols;
78:   private final boolean inboundInitiated;
79:   private final PeerLookup peerLookup;
80:   private final Bytes authenticatedNodeId;
81:   private boolean hellosExchanged;
82:   private final LabelledMetric<Counter> outboundMessagesCounter;
83:   private final int maxMessageSize;
84:   private final LabelledMetric<Counter> outboundBytesCounter;
85: 
86:   DeFramer(
87:       final Framer framer,
88:       final List<SubProtocol> subProtocols,
89:       final List<Capability> localCapabilities,
90:       final Optional<Peer> expectedPeer,
91:       final PeerConnectionEventDispatcher connectionEventDispatcher,
92:       final CompletableFuture<PeerConnection> connectFuture,
93:       final MetricsSystem metricsSystem,
94:       final boolean inboundInitiated,
95:       final PeerLookup peerLookup,
96:       final int maxMessageSize,
97:       final Bytes authenticatedNodeId) {
98:     this.framer = framer;
99:     this.subProtocols = subProtocols;
100:     this.localCapabilities = localCapabilities;
101:     this.expectedPeer = expectedPeer;
102:     this.connectFuture = connectFuture;
103:     this.connectionEventDispatcher = connectionEventDispatcher;
104:     this.inboundInitiated = inboundInitiated;
105:     this.peerLookup = peerLookup;
106:     this.maxMessageSize = maxMessageSize;
107:     this.authenticatedNodeId = authenticatedNodeId;
108:     this.outboundMessagesCounter =
109:         metricsSystem.createLabelledCounter(
110:             BesuMetricCategory.NETWORK,
111:             "p2p_messages_outbound",
112:             "Count of each P2P message sent outbound.",
113:             "protocol",
114:             "name",
115:             "code");
116:     this.outboundBytesCounter =
117:         metricsSystem.createLabelledCounter(
118:             BesuMetricCategory.NETWORK,
119:             "p2p_bytes_outbound",
120:             "Count of bytes sent outbound.",
121:             "protocol",
122:             "name",
123:             "code");
124:   }
125: 
126:   @Override
127:   protected void decode(final ChannelHandlerContext ctx, final ByteBuf in, final List<Object> out) {
128:     MessageData message;
129:     while ((message = framer.deframe(in)) != null) {
130: 
131:       if (hellosExchanged) {
132: 
133:         if (message.getSize() > maxMessageSize) {
134:           if (LOG.isDebugEnabled()) {
135:             LOG.debug(
136:                 "Oversized message received ({} bytes > {} max), disconnecting peer {}",
137:                 message.getSize(),
138:                 maxMessageSize,
139:                 expectedPeer.map(Peer::getEnodeURLString).orElse("unknown"));
140:           }
141:           if (connectFuture.isDone() && !connectFuture.isCompletedExceptionally()) {
142:             connectFuture
143:                 .join()
144:                 .disconnect(
145:                     DisconnectMessage.DisconnectReason
146:                         .BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED);
147:           } else {
148:             ctx.close();
149:           }
150:           return;
151:         }
152: 
153:         out.add(message);
154: 
155:       } else if (message.getCode() == WireMessageCodes.HELLO) {
156: 
157:         if (message.getSize() > MAX_HELLO_MESSAGE_SIZE) {
158:           if (LOG.isDebugEnabled()) {
159:             LOG.debug(
160:                 "Oversized HELLO message received ({} bytes > {} max), disconnecting peer {}",
161:                 message.getSize(),
162:                 MAX_HELLO_MESSAGE_SIZE,
163:                 expectedPeer.map(Peer::getEnodeURLString).orElse("unknown"));
164:           }
165:           connectFuture.completeExceptionally(
166:               new BreachOfProtocolException("Oversized HELLO message"));
167:           ctx.close();
168:           return;
169:         }
170: 
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/rlpx/connections/netty/DeFramer.java lines 240-250
```
240:         }
241: 
242:         // Setup next stage
243:         final AtomicBoolean waitingForPong = new AtomicBoolean(false);
244:         ctx.channel()
245:             .pipeline()
246:             .addLast(
247:                 new IdleStateHandler(15, 0, 0),
248:                 new WireKeepAlive(connection, waitingForPong),
249:                 new ApiHandler(
250:                     capabilityMultiplexer, connection, connectionEventDispatcher, waitingForPong),
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/rlpx/connections/netty/WireKeepAlive.java lines 40-75
```
40:     this.waitingForPong = waitingForPong;
41:   }
42: 
43:   @Override
44:   public void userEventTriggered(final ChannelHandlerContext ctx, final Object evt)
45:       throws IOException {
46:     if (!(evt instanceof IdleStateEvent idleStateEvent
47:         && idleStateEvent.state() == IdleState.READER_IDLE)) {
48:       // We only care about idling of incoming data from our peer
49:       return;
50:     }
51: 
52:     if (waitingForPong.get()) {
53:       // We are still waiting for a response from our last pong, disconnect with timeout error
54:       LOG.debug("Wire PONG never received, disconnecting from peer.");
55:       connection.disconnect(DisconnectMessage.DisconnectReason.TIMEOUT);
56:       return;
57:     }
58: 
59:     try {
60:       LOG.trace(
61:           "Idle connection detected, sending Wire PING to peer {}",
62:           connection.getPeer().getLoggableId());
63:       connection.send(null, PingMessage.get());
64:       waitingForPong.set(true);
65:     } catch (final PeerConnection.PeerNotConnected ignored) {
66:       LOG.trace("PING not sent because peer is already disconnected");
67:     }
68:   }
69: }
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/rlpx/connections/netty/PendingInboundConnectionLimiter.java lines 35-110
```
35:  * <p>At most {@code maxPendingConnections} connections are pending at once, and at most one per
36:  * source (an IPv4 address or an IPv6 /64). Loopback, private and link-local sources are exempt from
37:  * the per-source limit, so nodes on the same LAN or machine can still connect to each other
38:  * concurrently.
39:  */
40: final class PendingInboundConnectionLimiter {
41:   private static final Logger LOG = LoggerFactory.getLogger(PendingInboundConnectionLimiter.class);
42: 
43:   private final int maxPendingConnections;
44:   private final AtomicInteger pendingConnections = new AtomicInteger();
45:   private final Set<Bytes> pendingSources = ConcurrentHashMap.newKeySet();
46: 
47:   PendingInboundConnectionLimiter(final int maxPendingConnections) {
48:     this.maxPendingConnections = maxPendingConnections;
49:   }
50: 
51:   /**
52:    * Tries to reserve a pending-connection slot for a newly accepted inbound connection.
53:    *
54:    * @param remoteAddress the remote address of the connection, or {@code null} if unknown, in which
55:    *     case the connection counts only toward the global limit
56:    * @return the reserved slot, to be released once the handshake ends or the channel closes, or
57:    *     empty if a limit was reached and the connection must be closed
58:    */
59:   Optional<Slot> tryAcquire(final InetAddress remoteAddress) {
60:     final Bytes source = sourceKey(remoteAddress);
61:     if (source != null && !pendingSources.add(source)) {
62:       LOG.trace(
63:           "Refusing inbound RLPx connection from {}: a handshake from this source is already pending",
64:           remoteAddress);
65:       return Optional.empty();
66:     }
67:     if (pendingConnections.getAndUpdate(n -> n < maxPendingConnections ? n + 1 : n)
68:         >= maxPendingConnections) {
69:       if (source != null) {
70:         pendingSources.remove(source);
71:       }
72:       LOG.trace(
73:           "Refusing inbound RLPx connection from {}: {} handshakes already pending",
74:           remoteAddress,
75:           maxPendingConnections);
76:       return Optional.empty();
77:     }
78:     return Optional.of(new Slot(source));
79:   }
80: 
81:   int pendingConnections() {
82:     return pendingConnections.get();
83:   }
84: 
85:   /**
86:    * The per-source key: the IPv4 address, or the IPv6 /64 (otherwise a host could switch to another
87:    * address in its own /64 for free). The JDK never returns IPv4-mapped IPv6 addresses, so IPv4
88:    * clients of a dual-stack socket get IPv4 keys; keys are 4 or 8 bytes long, so the two families
89:    * never collide.
90:    *
91:    * @return the key, or {@code null} if the source is not limited per source
92:    */
93:   private static Bytes sourceKey(final InetAddress address) {
94:     if (address == null || isLocal(address)) {
95:       return null;
96:     }
97:     final byte[] raw = address.getAddress();
98:     return address instanceof Inet6Address ? Bytes.wrap(raw, 0, 8) : Bytes.wrap(raw);
99:   }
100: 
101:   /** Loopback, private (RFC 1918 and ULA fc00::/7) and link-local addresses. */
102:   private static boolean isLocal(final InetAddress address) {
103:     return address.isLoopbackAddress()
104:         || address.isSiteLocalAddress()
105:         || address.isLinkLocalAddress()
106:         || (address instanceof Inet6Address && (address.getAddress()[0] & 0xfe) == 0xfc);
107:   }
108: 
109:   /** A reserved pending-connection slot. Releasing it more than once has no further effect. */
110:   final class Slot {
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/rlpx/wire/messages/DisconnectMessage.java lines 105-160
```
105:    *
106:    * @see <a href="https://github.com/ethereum/devp2p/blob/master/rlpx.md#disconnect-0x01">RLPx
107:    *     Transport Protocol</a>
108:    */
109:   public enum DisconnectReason {
110:     UNKNOWN(null, "Unknown reason"),
111:     REQUESTED((byte) 0x00, "Requested disconnection"),
112:     TCP_SUBSYSTEM_ERROR((byte) 0x01, "TCP subsystem error"),
113:     BREACH_OF_PROTOCOL((byte) 0x02, "Breach of protocol"),
114:     BREACH_OF_PROTOCOL_RECEIVED_OTHER_MESSAGE_BEFORE_STATUS(
115:         (byte) 0x02, "Message other than status received first"),
116:     BREACH_OF_PROTOCOL_UNSOLICITED_MESSAGE_RECEIVED((byte) 0x02, "Unsolicited message received"),
117:     BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED((byte) 0x02, "Malformed message received"),
118:     BREACH_OF_PROTOCOL_NON_SEQUENTIAL_HEADERS((byte) 0x02, "Non-sequential headers received"),
119:     BREACH_OF_PROTOCOL_INVALID_BLOCK((byte) 0x02, "Invalid block detected"),
120:     BREACH_OF_PROTOCOL_INVALID_HEADERS((byte) 0x02, "Invalid headers detected"),
121:     BREACH_OF_PROTOCOL_INVALID_MESSAGE_CODE_FOR_PROTOCOL(
122:         (byte) 0x02, "Invalid message code for specified protocol"),
123:     BREACH_OF_PROTOCOL_MESSAGE_RECEIVED_BEFORE_HELLO_EXCHANGE(
124:         (byte) 0x02, "A message was received before hello's exchanged"),
125:     BREACH_OF_PROTOCOL_INVALID_MESSAGE_RECEIVED_CAUGHT_EXCEPTION(
126:         (byte) 0x02, "An exception was caught decoding message"),
127:     USELESS_PEER((byte) 0x03, "Useless peer"),
128:     USELESS_PEER_USELESS_RESPONSES((byte) 0x03, "Useless responses: exceeded threshold"),
129:     USELESS_PEER_TRAILING_PEER((byte) 0x03, "Trailing peer requirement"),
130:     USELESS_PEER_NO_SHARED_CAPABILITIES((byte) 0x03, "No shared capabilities"),
131:     USELESS_PEER_WORLD_STATE_NOT_AVAILABLE((byte) 0x03, "World state not available"),
132:     USELESS_PEER_MISMATCHED_PIVOT_BLOCK((byte) 0x03, "Mismatched pivot block"),
133:     USELESS_PEER_FAILED_TO_RETRIEVE_CHAIN_HEAD((byte) 0x03, "Failed to retrieve chain head header"),
134:     USELESS_PEER_CANNOT_CONFIRM_PIVOT_BLOCK((byte) 0x03, "Peer failed to confirm pivot block"),
135:     USELESS_PEER_BY_REPUTATION((byte) 0x03, "Lowest reputation score"),
136:     USELESS_PEER_BY_CHAIN_COMPARATOR((byte) 0x03, "Lowest by chain height comparator"),
137:     USELESS_PEER_EXCEEDS_TRAILING_PEERS((byte) 0x03, "Adding peer would exceed max trailing peers"),
138:     TOO_MANY_PEERS((byte) 0x04, "Too many peers"),
139:     ALREADY_CONNECTED((byte) 0x05, "Already connected"),
140:     INCOMPATIBLE_P2P_PROTOCOL_VERSION((byte) 0x06, "Incompatible P2P protocol version"),
141:     NULL_NODE_ID((byte) 0x07, "Null node ID"),
142:     CLIENT_QUITTING((byte) 0x08, "Client quitting"),
143:     UNEXPECTED_ID((byte) 0x09, "Unexpected ID"),
144:     LOCAL_IDENTITY((byte) 0x0a, "Local identity"),
145:     TIMEOUT((byte) 0x0b, "Timeout"),
146:     INVALID_RECEIPT_RECEIVED((byte) 0x0f, "Invalid receipt received"),
147:     INVALID_FIRST_BLOCK_RECEIPT_INDEX((byte) 0x0f, "Invalid first block receipt index"),
148:     SUBPROTOCOL_TRIGGERED((byte) 0x10, "Sub protocol triggered"),
149:     SUBPROTOCOL_TRIGGERED_MISMATCHED_NETWORK((byte) 0x10, "Mismatched network id"),
150:     SUBPROTOCOL_TRIGGERED_MISMATCHED_FORKID((byte) 0x10, "Mismatched fork id"),
151:     SUBPROTOCOL_TRIGGERED_MISMATCHED_GENESIS_HASH((byte) 0x10, "Mismatched genesis hash"),
152:     SUBPROTOCOL_TRIGGERED_UNPARSABLE_STATUS((byte) 0x10, "Unparsable status message"),
153:     SUBPROTOCOL_TRIGGERED_POW_DIFFICULTY((byte) 0x10, "Peer has difficulty greater than POS TTD"),
154:     SUBPROTOCOL_TRIGGERED_POW_BLOCKS((byte) 0x10, "Peer sent blocks after POS transition"),
155:     SUBPROTOCOL_TRIGGERED_INVALID_STATUS_MESSAGE((byte) 0x10, "Peer sent invalid status message"),
156:     SUBPROTOCOL_TRIGGERED_INVALID_BLOCK_RANGE((byte) 0x10, "Invalid block range");
157: 
158:     private static final Map<Byte, DisconnectReason> BY_ID;
159:     private final Optional<Byte> code;
160:     private final String message;
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/network/PeerDenylistManager.java lines 30-95
```
30:   private static final Logger LOG = LoggerFactory.getLogger(PeerDenylistManager.class);
31:   private static final Set<DisconnectReason> locallyTriggeredDisconnectReasons =
32:       ImmutableSet.of(
33:           DisconnectReason.BREACH_OF_PROTOCOL,
34:           DisconnectReason.INCOMPATIBLE_P2P_PROTOCOL_VERSION,
35:           DisconnectReason.SUBPROTOCOL_TRIGGERED_MISMATCHED_NETWORK,
36:           DisconnectReason.SUBPROTOCOL_TRIGGERED_MISMATCHED_GENESIS_HASH,
37:           DisconnectReason.NULL_NODE_ID,
38:           DisconnectReason.LOCAL_IDENTITY,
39:           DisconnectReason.UNEXPECTED_ID);
40: 
41:   private static final Set<DisconnectReason> remotelyTriggeredDisconnectReasons =
42:       ImmutableSet.of(DisconnectReason.INCOMPATIBLE_P2P_PROTOCOL_VERSION);
43: 
44:   private final PeerPermissionsDenylist denylist;
45: 
46:   private final MaintainedPeers maintainedPeers;
47: 
48:   public PeerDenylistManager(
49:       final PeerPermissionsDenylist denylist, final MaintainedPeers maintainedPeers) {
50:     this.denylist = denylist;
51:     this.maintainedPeers = maintainedPeers;
52:   }
53: 
54:   @Override
55:   public void onDisconnect(
56:       final PeerConnection connection,
57:       final DisconnectReason reason,
58:       final boolean initiatedByPeer) {
59:     if (shouldBlock(reason, initiatedByPeer)) {
60:       if (maintainedPeers.contains(connection.getPeer())) {
61:         LOG.debug(
62:             "Skip adding maintained peer {} to peer denylist for reason {}",
63:             connection,
64:             reason.name());
65:       } else {
66:         LOG.debug("Added peer {} to peer denylist for reason {}", connection, reason.name());
67:         denylist.add(connection.getPeer());
68:       }
69:     }
70:   }
71: 
72:   private boolean shouldBlock(final DisconnectReason reason, final boolean initiatedByPeer) {
73:     final DisconnectReason normalized = DisconnectReason.forCode(reason.getCode());
74:     return (!initiatedByPeer
75:             && (locallyTriggeredDisconnectReasons.contains(reason)
76:                 || locallyTriggeredDisconnectReasons.contains(normalized)))
77:         || (initiatedByPeer
78:             && (remotelyTriggeredDisconnectReasons.contains(reason)
79:                 || remotelyTriggeredDisconnectReasons.contains(normalized)));
80:   }
81: }
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/network/DefaultP2PNetwork.java lines 650-658
```
650: 
651:     private P2PNetwork doBuild() {
652:       // Set up permissions
653:       // Fold peer reputation into permissions
654:       final PeerPermissionsDenylist misbehavingPeers = PeerPermissionsDenylist.create(500);
655:       final PeerDenylistManager reputationManager =
656:           new PeerDenylistManager(misbehavingPeers, maintainedPeers);
657:       peerPermissions = PeerPermissions.combine(peerPermissions, misbehavingPeers);
658: 
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/config/RlpxConfiguration.java lines 25-32
```
25: import java.util.Optional;
26: 
27: public class RlpxConfiguration {
28:   public static final int DEFAULT_MAX_MESSAGE_SIZE = 10 * ByteUnits.MEBIBYTE;
29:   public static final float DEFAULT_FRACTION_REMOTE_CONNECTIONS_ALLOWED = 0.6f;
30:   private String clientId = "TestClient/1.0.0";
31:   private String bindHost = NetworkUtility.INADDR_ANY;
32:   private int bindPort = 30303;
```

## ethereum/p2p/src/main/java/org/hyperledger/besu/ethereum/p2p/config/NetworkingConfiguration.java lines 24-32
```
24: @Value.Immutable
25: public interface NetworkingConfiguration {
26:   Duration DEFAULT_INITIATE_CONNECTIONS_FREQUENCY = Duration.ofSeconds(30);
27:   Duration DEFAULT_CHECK_MAINTAINED_CONNECTIONS_FREQUENCY = Duration.ofSeconds(60);
28:   Duration DEFAULT_P2P_PEER_TASK_TIMEOUT = Duration.ofSeconds(5);
29:   boolean DEFAULT_FILTER_ON_ENR_FORK_ID = true;
30: 
31:   NetworkingConfiguration DEFAULT = ImmutableNetworkingConfiguration.builder().build();
32: 
```

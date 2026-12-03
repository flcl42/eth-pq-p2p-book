# Code excerpts from erigontech/erigon at commit bb867db342292c231e43a2af319824eb348683a2 (read 2026-11-27)

## p2p/protocols/eth/protocol.go lines 36-60
```
36: const (
37: 	ETH68 = 68
38: 	ETH69 = 69
39: 	ETH70 = 70
40: 	ETH71 = 71
41: )
42: 
43: var ProtocolToString = map[uint]string{
44: 	ETH68: "eth68",
45: 	ETH69: "eth69",
46: 	ETH70: "eth70",
47: 	ETH71: "eth71",
48: }
49: 
50: // ProtocolName is the official short name of the `eth` protocol used during
51: // devp2p capability negotiation.
52: const ProtocolName = "eth"
53: 
54: // maxMessageSize is the maximum cap on the size of a protocol message.
55: const (
56: 	maxMessageSize     = 10 * 1024 * 1024
57: 	ProtocolMaxMsgSize = maxMessageSize
58: )
59: 
60: var ProtocolLengths = map[uint]uint64{ETH68: 17, ETH69: 18, ETH70: 18, ETH71: 20}
```

## p2p/protocols/eth/handler.go lines 30-73
```
30: 
31: const (
32: 	// softResponseLimit is the target maximum size of replies to data retrievals.
33: 	// It is a soft, per-block-boundary limit: once the running total exceeds this
34: 	// threshold the server stops adding more blocks, but the current block is
35: 	// still included in full. Used by all protocol versions (eth/68–70).
36: 	softResponseLimit = 2 * 1024 * 1024
37: 
38: 	// Eth70ResponseSizeLimit is the hard, per-receipt limit introduced in eth/70.
39: 	// Unlike softResponseLimit, it can cut a block's receipt list short (setting
40: 	// LastBlockIncomplete in the response). It is based on maxMessageSize minus
41: 	// room for the packet envelope (request-id, flag, list prefixes).
42: 	Eth70ResponseSizeLimit = maxMessageSize - 512
43: 
44: 	// estHeaderSize is the approximate size of an RLP encoded block header.
45: 	estHeaderSize = 500
46: 
47: 	// maxHeadersServe is the maximum number of block headers to serve. This number
48: 	// is there to limit the number of disk lookups.
49: 	MaxHeadersServe = 1024
50: 
51: 	// maxBodiesServe is the maximum number of block bodies to serve. This number
52: 	// is mostly there to limit the number of disk lookups. With 24KB block sizes
53: 	// nowadays, the practical limit will always be softResponseLimit.
54: 	MaxBodiesServe = 1024
55: 
56: 	// maxReceiptsServe is the maximum number of block receipts to serve. This
57: 	// number is mostly there to limit the number of disk lookups. With block
58: 	// containing 200+ transactions nowadays, the practical limit will always
59: 	// be softResponseLimit.
60: 	maxReceiptsServe = 1024
61: 
62: 	// MaxBlockAccessListsServe is the maximum number of block access lists to
63: 	// serve for an eth/71 GetBlockAccessLists request (EIP-8159). The spec
64: 	// recommends a per-response cap of 2 MiB, which softResponseLimit already
65: 	// enforces; this cap limits the number of disk lookups even when
66: 	// individual BALs are small.
67: 	MaxBlockAccessListsServe = 1024
68: 
69: 	// MaxBlockAccessListsRegenerate caps the number of BAL regenerations (full
70: 	// block re-executions) a single GetBlockAccessLists request can trigger;
71: 	// the response is truncated at the budget and the peer re-requests the rest.
72: 	MaxBlockAccessListsRegenerate = 32
73: )
```

## p2p/protocols/eth/handlers.go lines 40-60
```
40: 
41: func AnswerGetBlockHeadersQuery(db kv.Tx, query *GetBlockHeadersPacket, blockReader dbservices.HeaderReader) ([]*types.Header, error) {
42: 	hashMode := query.Origin.Hash != (common.Hash{})
43: 	first := true
44: 	maxNonCanonical := uint64(100)
45: 
46: 	// Gather headers until the fetch or network limits is reached
47: 	var (
48: 		bytes   common.StorageSize
49: 		headers []*types.Header
50: 		unknown bool
51: 		err     error
52: 		lookups int
53: 	)
54: 
55: 	for !unknown && len(headers) < int(query.Amount) && bytes < softResponseLimit &&
56: 		len(headers) < MaxHeadersServe && lookups < 2*MaxHeadersServe {
57: 		lookups++
58: 		// Retrieve the next header satisfying the query
59: 		var origin *types.Header
60: 		if hashMode {
```

## p2p/sentry/eth_handshake.go lines 33-95
```
33: func readAndValidatePeerStatus[T StatusPacket](
34: 	rw p2p.MsgReadWriter,
35: 	status *sentryproto.StatusData,
36: 	version uint,
37: 	minVersion uint,
38: 	compat func(T, *sentryproto.StatusData, uint, uint) error,
39: ) (T, *p2p.PeerError) {
40: 	var zero T
41: 	msg, err := rw.ReadMsg()
42: 	if err != nil {
43: 		return zero, p2p.NewPeerError(p2p.PeerErrorStatusReceive, p2p.DiscNetworkError, err, "readAndValidatePeerStatus rw.ReadMsg error")
44: 	}
45: 	defer msg.Discard()
46: 	if msg.Code != eth.StatusMsg {
47: 		return zero, p2p.NewPeerError(p2p.PeerErrorStatusDecode, p2p.DiscProtocolError, fmt.Errorf("first msg has code %x (!= %x)", msg.Code, eth.StatusMsg), "readAndValidatePeerStatus wrong code")
48: 	}
49: 	if msg.Size > eth.ProtocolMaxMsgSize {
50: 		return zero, p2p.NewPeerError(p2p.PeerErrorStatusDecode, p2p.DiscProtocolError, fmt.Errorf("message is too large %d, limit %d", msg.Size, eth.ProtocolMaxMsgSize), "readAndValidatePeerStatus too large")
51: 	}
52: 
53: 	var reply T
54: 	if err := msg.Decode(&reply); err != nil {
55: 		return zero, p2p.NewPeerError(p2p.PeerErrorStatusDecode, p2p.DiscProtocolError, fmt.Errorf("decode message %v: %w", msg, err), "readAndValidatePeerStatus decode error")
56: 	}
57: 
58: 	if err := compat(reply, status, version, minVersion); err != nil {
59: 		return zero, p2p.NewPeerError(p2p.PeerErrorStatusIncompatible, p2p.DiscUselessPeer, err, "readAndValidatePeerStatus incompatible")
60: 	}
61: 
62: 	return reply, nil
63: }
64: 
65: func compatStatusPacket(reply eth.StatusPacket, status *sentryproto.StatusData, version, minVersion uint) error {
66: 	return checkCompatibility(reply.NetworkID, reply.ProtocolVersion, reply.Genesis, reply.ForkID, status, version, minVersion)
67: }
68: 
69: func compatStatusPacket69(reply eth.StatusPacket69, status *sentryproto.StatusData, version, minVersion uint) error {
70: 	blockRange := eth.BlockRangeUpdatePacket{Earliest: reply.MinimumBlock, Latest: reply.LatestBlock, LatestHash: reply.LatestBlockHash}
71: 	if err := blockRange.Validate(); err != nil {
72: 		return err
73: 	}
74: 	return checkCompatibility(reply.NetworkID, reply.ProtocolVersion, reply.Genesis, reply.ForkID, status, version, minVersion)
75: }
76: 
77: func checkCompatibility(networkID uint64, protocolVersion uint32, genesis common.Hash, forkID forkid.ID, status *sentryproto.StatusData, version, minVersion uint) error {
78: 	expectedNetworkID := status.NetworkId
79: 	if networkID != expectedNetworkID {
80: 		return fmt.Errorf("network id does not match: theirs %d, ours %d", networkID, expectedNetworkID)
81: 	}
82: 	if uint(protocolVersion) > version {
83: 		return fmt.Errorf("version is more than what this senty supports: theirs %d, max %d", protocolVersion, version)
84: 	}
85: 	if uint(protocolVersion) < minVersion {
86: 		return fmt.Errorf("version is less than allowed minimum: theirs %d, min %d", protocolVersion, minVersion)
87: 	}
88: 	genesisHash := gointerfaces.ConvertH256ToHash(status.ForkData.Genesis)
89: 	if genesis != genesisHash {
90: 		return fmt.Errorf("genesis hash does not match: theirs %x, ours %x", genesis, genesisHash)
91: 	}
92: 	forkFilter := forkid.NewFilterFromForks(status.ForkData.HeightForks, status.ForkData.TimeForks, genesisHash, status.MaxBlockHeight, status.MaxBlockTime)
93: 	return forkFilter(forkID)
94: }
95: 
```

## p2p/sentry/eth_handshake.go lines 120-160
```
120: 		} else {
121: 			errChan <- p2p.NewPeerError(p2p.PeerErrorStatusSend, p2p.DiscNetworkError, err, "sentry.handShake failed to send eth Status")
122: 		}
123: 	}()
124: 
125: 	// Read and validate peer status
126: 	go func() {
127: 		defer dbg.LogPanic()
128: 		reply, err := readAndValidatePeerStatus[T](rw, status, version, minVersion, compat)
129: 		if err == nil {
130: 			resultChan <- reply
131: 			errChan <- nil
132: 		} else {
133: 			errChan <- err
134: 		}
135: 	}()
136: 
137: 	t := time.NewTimer(timeout)
138: 	defer t.Stop()
139: 	for range 2 {
140: 		select {
141: 		case err := <-errChan:
142: 			if err != nil {
143: 				return nil, err
144: 			}
145: 		case <-t.C:
146: 			return nil, p2p.NewPeerError(p2p.PeerErrorStatusHandshakeTimeout, p2p.DiscReadTimeout, nil, "sentry.handShake timeout")
147: 		case <-ctx.Done():
148: 			return nil, p2p.NewPeerError(p2p.PeerErrorDiscReason, p2p.DiscQuitting, ctx.Err(), "sentry.handShake ctx.Done")
149: 		}
150: 	}
151: 	// Safely wait for the reply with the same guards
152: 	t2 := time.NewTimer(timeout)
153: 	defer t2.Stop()
154: 	select {
155: 	case reply := <-resultChan:
156: 		return &reply, nil
157: 	case <-t2.C:
158: 		return nil, p2p.NewPeerError(p2p.PeerErrorStatusHandshakeTimeout, p2p.DiscReadTimeout, nil, "sentry.handShake timeout (awaiting result)")
159: 	case <-ctx.Done():
160: 		return nil, p2p.NewPeerError(p2p.PeerErrorDiscReason, p2p.DiscQuitting, ctx.Err(), "sentry.handShake ctx.Done (awaiting result)")
```

## p2p/sentry/sentry_grpc_server.go lines 61-76
```
61: const (
62: 	// handshakeTimeout is the maximum allowed time for the `eth` handshake to
63: 	// complete before dropping the connection.= as malicious.
64: 	handshakeTimeout = 5 * time.Second
65: 	// awaitStatusTimeout caps how long an inbound peer's Protocol.Run waits
66: 	// for the multi-client's first SetStatus to populate ss.statusData. It
67: 	// only matters during the startup window when the shared p2p.Server is
68: 	// already listening but SetStatus hasn't propagated yet.
69: 	awaitStatusTimeout = 10 * time.Second
70: 	maxPermitsPerPeer  = 4 // How many outstanding requests per peer we may have
71: 	// peerTasksQueueSize and peerTasksByteLimit bound the outbound messages
72: 	// waiting in each peer's queue. The message being written is outside the
73: 	// byte budget, which is above the largest eth message.
74: 	peerTasksQueueSize = 32
75: 	peerTasksByteLimit = 16 * 1024 * 1024
76: )
```

## p2p/sentry/sentry_grpc_server.go lines 387-400
```
387: const (
388: 	// maxBlockHashesPerMsg caps the [hash, number] entries accepted in one NewBlockHashes packet; peers exceeding it are disconnected.
389: 	maxBlockHashesPerMsg = 4096
390: 	// maxNewBlockHashesBytes caps the wire bytes buffered before the entry count is checked, so an oversized packet is dropped before its payload is read.
391: 	maxNewBlockHashesBytes = maxBlockHashesPerMsg * 48
392: 	// Each peer gets independent limits for full blocks, block hashes and block range updates.
393: 	// Short bursts are allowed; sustained block announcement floods disconnect the peer, excess range updates are dropped.
394: 	blockAnnouncementsBurst            = 30
395: 	blockAnnouncementsRate  rate.Limit = 10
396: 
397: 	headerRequestsBurst            = 30
398: 	headerRequestsRate  rate.Limit = 10
399: )
400: 
```

## p2p/sentry/sentry_grpc_server.go lines 445-500
```
445: 		}
446: 	}()
447: 
448: 	newBlockHashesLimiter := rate.NewLimiter(blockAnnouncementsRate, blockAnnouncementsBurst)
449: 	newBlockLimiter := rate.NewLimiter(blockAnnouncementsRate, blockAnnouncementsBurst)
450: 	blockRangeUpdateLimiter := rate.NewLimiter(blockAnnouncementsRate, blockAnnouncementsBurst)
451: 	headerRequestsLimiter := rate.NewLimiter(headerRequestsRate, headerRequestsBurst)
452: 
453: 	for {
454: 		if !peerPrinted {
455: 			if time.Now().After(printTime) {
456: 				logger.Trace("Peer stable", "id", hex.EncodeToString(peerID[:]), "name", peerInfo.peer.Fullname())
457: 				peerPrinted = true
458: 			}
459: 		}
460: 		if err := common.Stopped(ctx.Done()); err != nil {
461: 			return p2p.NewPeerError(p2p.PeerErrorDiscReason, p2p.DiscQuitting, ctx.Err(), "sentry.runPeer: context stopped")
462: 		}
463: 		if err := peerInfo.RemoveReason(); err != nil {
464: 			return err
465: 		}
466: 
467: 		msg, err := rw.ReadMsg()
468: 		if err != nil {
469: 			return p2p.NewPeerError(p2p.PeerErrorMessageReceive, p2p.DiscNetworkError, err, "sentry.runPeer: ReadMsg error")
470: 		}
471: 
472: 		if msg.Size > eth.ProtocolMaxMsgSize {
473: 			msg.Discard()
474: 			return p2p.NewPeerError(p2p.PeerErrorMessageSizeLimit, p2p.DiscSubprotocolError, nil, fmt.Sprintf("sentry.runPeer: message is too large %d, limit %d", msg.Size, eth.ProtocolMaxMsgSize))
475: 		}
476: 
477: 		if protocol >= direct.ETH69 && (msg.Code == eth.NewBlockHashesMsg || msg.Code == eth.NewBlockMsg) {
478: 			msg.Discard()
479: 			return p2p.NewPeerError(p2p.PeerErrorInvalidMessage, p2p.DiscSubprotocolError, nil, fmt.Sprintf("sentry.runPeer: deprecated block announcement (code %d) on eth/%d", msg.Code, protocol))
480: 		}
481: 
482: 		givePermit := false
483: 		switch msg.Code {
484: 		case eth.StatusMsg:
485: 			msg.Discard()
486: 			// Status messages should never arrive after the handshake
487: 			return p2p.NewPeerError(p2p.PeerErrorStatusUnexpected, p2p.DiscSubprotocolError, nil, "sentry.runPeer: unexpected status message")
488: 		case eth.GetBlockHeadersMsg:
489: 			// Fast sequential downloads can exceed the rate limit.
490: 			// Waiting keeps the connection open but also delays later ETH messages on it.
491: 			if err := headerRequestsLimiter.Wait(ctx); err != nil {
492: 				msg.Discard()
493: 				return p2p.NewPeerError(p2p.PeerErrorDiscReason, p2p.DiscQuitting, err, "sentry.runPeer: waiting for header request allowance")
494: 			}
495: 			if !hasSubscribers(eth.ToProto[protocol][msg.Code]) {
496: 				continue
497: 			}
498: 
499: 			b := make([]byte, msg.Size)
500: 			if _, err := io.ReadFull(msg.Payload, b); err != nil {
```

## p2p/sentry/sentry_grpc_server.go lines 570-590
```
570: 			b := make([]byte, msg.Size)
571: 			if _, err := io.ReadFull(msg.Payload, b); err != nil {
572: 				logger.Error("reading msg into bytes", "peer", hex.EncodeToString(peerID[:]), "err", err)
573: 			}
574: 			send(eth.ToProto[protocol][msg.Code], peerID, b)
575: 			//log.Info(fmt.Sprintf("[%s] ReceiptsMsg", peerID))
576: 		case eth.NewBlockHashesMsg:
577: 			if msg.Size > maxNewBlockHashesBytes {
578: 				msg.Discard()
579: 				return p2p.NewPeerError(p2p.PeerErrorMessageSizeLimit, p2p.DiscSubprotocolError, nil, fmt.Sprintf("sentry.runPeer: oversized NewBlockHashes %d > %d", msg.Size, maxNewBlockHashesBytes))
580: 			}
581: 			if !newBlockHashesLimiter.Allow() {
582: 				msg.Discard()
583: 				return p2p.NewPeerError(p2p.PeerErrorInvalidMessage, p2p.DiscSubprotocolError, nil, "sentry.runPeer: NewBlockHashes rate limit exceeded")
584: 			}
585: 			if !hasSubscribers(eth.ToProto[protocol][msg.Code]) {
586: 				continue
587: 			}
588: 			b := make([]byte, msg.Size)
589: 			if _, err := io.ReadFull(msg.Payload, b); err != nil {
590: 				logger.Error("reading msg into bytes", "peer", hex.EncodeToString(peerID[:]), "err", err)
```

## p2p/sentry/sentry_grpc_server.go lines 645-670
```
645: 			b := make([]byte, msg.Size)
646: 			if _, err := io.ReadFull(msg.Payload, b); err != nil {
647: 				logger.Error("reading msg into bytes", "peer", hex.EncodeToString(peerID[:]), "err", err)
648: 			}
649: 			send(eth.ToProto[protocol][msg.Code], peerID, b)
650: 		case eth.BlockRangeUpdateMsg:
651: 			if !blockRangeUpdateLimiter.Allow() {
652: 				msg.Discard() // a later update carries the newer range
653: 				continue
654: 			}
655: 			if !hasSubscribers(eth.ToProto[protocol][msg.Code]) {
656: 				continue
657: 			}
658: 
659: 			b := make([]byte, msg.Size)
660: 			if _, err := io.ReadFull(msg.Payload, b); err != nil {
661: 				logger.Error("reading msg into bytes", "peerId", hex.EncodeToString(peerID[:]), "err", err)
662: 			}
663: 			send(eth.ToProto[protocol][msg.Code], peerID, b)
664: 		default:
665: 			if _, known := eth.ToProto[protocol][msg.Code]; known {
666: 				logger.Error("[p2p] Message code has no handler", "code", msg.Code, "protocol", protocol)
667: 			}
668: 			msg.Discard()
669: 			return p2p.NewPeerError(p2p.PeerErrorInvalidMessage, p2p.DiscSubprotocolError, nil, fmt.Sprintf("sentry.runPeer: unknown message code %d", msg.Code))
670: 		}
```

## p2p/sentry/sentry_grpc_server.go lines 1050-1060
```
1050: }
1051: 
1052: func (ss *GrpcServer) PenalizePeer(_ context.Context, req *sentryproto.PenalizePeerRequest) (*emptypb.Empty, error) {
1053: 	//log.Warn("Received penalty", "kind", req.GetPenalty().Descriptor().FullName, "from", fmt.Sprintf("%s", req.GetPeerId()))
1054: 	peerID := ConvertH512ToPeerID(req.PeerId)
1055: 	peerInfo := ss.getPeer(peerID)
1056: 	if ss.GetStatus() != nil && peerInfo != nil && !peerInfo.peer.Info().Network.Static && !peerInfo.peer.Info().Network.Trusted {
1057: 		ss.removePeer(peerID, p2p.NewPeerError(p2p.PeerErrorDiscReason, p2p.DiscRequested, nil, "penalized peer"))
1058: 	}
1059: 	return &emptypb.Empty{}, nil
1060: }
```

## p2p/sentry/sentry_grpc_server.go lines 300-325
```
300: // Async queues f on the peer's worker. size is the number of payload bytes f
301: // keeps alive until it has run.
302: func (pi *PeerInfo) Async(f func(), size int, logger log.Logger) {
303: 	pi.lock.Lock()
304: 	defer pi.lock.Unlock()
305: 	if pi.tasks == nil {
306: 		// Too late, the task channel has been closed
307: 		return
308: 	}
309: 	if size > peerTasksByteLimit {
310: 		logger.Debug("[sentry] dropping outbound message above the peer queue byte limit", "name", pi.peer.Name(), "size", size)
311: 		return
312: 	}
313: 	dropped := false
314: 	for pi.queuedBytes.Load()+int64(size) > peerTasksByteLimit && pi.dropOldestTask() {
315: 		dropped = true
316: 	}
317: 	pi.queuedBytes.Add(int64(size))
318: 	select {
319: 	case <-pi.removed: // noop if peer removed
320: 		pi.queuedBytes.Add(-int64(size))
321: 	case <-pi.ctx.Done():
322: 		pi.queuedBytes.Add(-int64(size))
323: 		if pi.tasks != nil {
324: 			close(pi.tasks)
325: 			// Setting this to nil because other functions detect the closure of the channel by checking pi.tasks == nil
```

## txnprovider/txpool/fetch.go lines 50-85
```
50: // errInternalDB wraps errors that originate from local DB lookups (not from the peer's data).
51: // This prevents penalizing peers for our own internal failures.
52: var errInternalDB = errors.New("internal db error")
53: 
54: // txFetchTimeout is how long an announced hash waits for the requested peer before another announcer is asked.
55: const txFetchTimeout = 5 * time.Second
56: 
57: // maxAlternatesPerPeer bounds the hashes a peer waits on as an alternate, as geth's maxTxAnnounces does: a hash
58: // keeps every announcer, so silent peers that announce first cannot crowd out a later one.
59: const maxAlternatesPerPeer = 4096
60: 
61: const maxFetchRequests = 64 * 1024
62: 
63: // disconnectedPeerMemory is longer than an announcement of a peer waits in the inbound queue.
64: const disconnectedPeerMemory = time.Minute
65: 
66: // maxRetryRequestsPerPeer bounds a peer's unanswered retry requests well under sentry's 32-message outbound queue,
67: // which drops the oldest when full: retries alone cannot fill it, and a slow writer gets no more until it answers.
68: // Other traffic shares the queue, so a retry can still be dropped; retryAnswerTimeout frees its slot.
69: const maxRetryRequestsPerPeer = 8
70: 
71: // initialRequestID marks requests that hold no retry slot. Each retry gets its own larger id, and a reply frees a slot
72: // only by echoing the id of a retry still outstanding.
73: const initialRequestID uint64 = 1
74: 
75: type retrySlot struct {
76: 	id   uint64
77: 	sent time.Time
78: }
79: 
80: // retryAnswerTimeout frees the slot of a retry left unanswered this long. A full 32-message sentry queue drains
81: // within this time at the 20-second write timeout, so an older retry was written or dropped and is not queued.
82: const retryAnswerTimeout = 32 * 20 * time.Second
83: 
84: type fetchPeer struct {
85: 	sentry sentryproto.SentryClient
```

## txnprovider/txpool/fetch.go lines 695-740
```
695: // delivers. Matches go-ethereum's inline threshold of 8 in
696: // eth/fetcher/tx_fetcher.go (|announced-delivered| > 8 drops the peer):
697: // typed-tx RLP vs consensus-format size accounting has off-by-a-few-bytes
698: // quirks in the wild, so a strict equality check produces false positives.
699: // The devp2p BlobViolations hive test probes with a +10 byte mismatch, so
700: // raising this above 8 silently disables the size check for that scenario.
701: const announcedSizeSlack = 8
702: 
703: // checkPooledTxnAnnouncement returns an error if the peer delivering `slot`
704: // announced it earlier with a different type or a grossly different size
705: // (see announcedSizeSlack). Unannounced txs (including those announced by a
706: // different peer) are skipped — only a self-contradicting announcement is a
707: // violation.
708: func (f *Fetch) checkPooledTxnAnnouncement(pid *typesproto.H512, slot *TxnSlot) error {
709: 	if f.announcements == nil {
710: 		return nil
711: 	}
712: 	ph := peerHash(pid)
713: 	k := announceKey(slot.IDHash[:], ph)
714: 	info, ok := f.announcements.Get(k[:])
715: 	if !ok {
716: 		return nil
717: 	}
718: 	// Defence against a maphash collision — peer is part of the key, so on
719: 	// a clean hit info.peerHash must equal ph.
720: 	if info.peerHash != ph {
721: 		return nil
722: 	}
723: 	if info.txnType != slot.TxType() {
724: 		return fmt.Errorf("announced tx type %d != actual %d for hash %x", info.txnType, slot.TxType(), slot.IDHash[:])
725: 	}
726: 	sizeDiff := int64(info.size) - int64(slot.Size)
727: 	if sizeDiff < -announcedSizeSlack || sizeDiff > announcedSizeSlack {
728: 		return fmt.Errorf("announced tx size %d != actual %d for hash %x", info.size, slot.Size, slot.IDHash[:])
729: 	}
730: 	// One-shot: drop the entry so the same announcement can't be replayed.
731: 	f.announcements.Delete(k[:])
732: 	return nil
733: }
734: 
735: func (f *Fetch) penalizePeer(ctx context.Context, sentryClient sentryproto.SentryClient, peerID *typesproto.H512) {
736: 	if _, err := sentryClient.PenalizePeer(ctx, &sentryproto.PenalizePeerRequest{PeerId: peerID, Penalty: sentryproto.PenaltyKind_Kick}); err != nil {
737: 		f.logger.Debug("[txpool] penalize peer failed", "peer", peerID, "err", err)
738: 	}
739: }
740: 
```

## txnprovider/txpool/fetch.go lines 1020-1070
```
1020: 		return nil
1021: 	}
1022: 
1023: 	const maxHashesPerMsg = 4096 // See https://github.com/ethereum/devp2p/blob/master/caps/eth.md#newpooledtransactionhashes-0x08
1024: 
1025: 	switch req.Id {
1026: 	case sentryproto.MessageId_NEW_POOLED_TRANSACTION_HASHES_66:
1027: 		hashCount, pos, err := ParseHashesCount(req.Data, 0)
1028: 		if err != nil {
1029: 			f.logger.Debug("[txpool] penalizing peer for malformed NewPooledTransactionHashes66", "peer", req.PeerId, "err", err)
1030: 			f.penalizePeer(ctx, sentryClient, req.PeerId)
1031: 			return nil
1032: 		}
1033: 
1034: 		if hashCount > maxHashesPerMsg {
1035: 			f.logger.Warn("Oversized hash announcement",
1036: 				"peer", req.PeerId, "count", hashCount)
1037: 			f.penalizePeer(ctx, sentryClient, req.PeerId)
1038: 			return nil
1039: 		}
1040: 
1041: 		hashes := make([]byte, 32*hashCount)
1042: 		for i := 0; i < len(hashes); i += 32 {
1043: 			if _, pos, err = ParseHash(req.Data, pos, hashes[i:]); err != nil {
1044: 				f.logger.Debug("[txpool] penalizing peer for malformed NewPooledTransactionHashes66", "peer", req.PeerId, "err", err)
1045: 				f.penalizePeer(ctx, sentryClient, req.PeerId)
1046: 				return nil
1047: 			}
1048: 		}
1049: 		unknownHashes, err := f.pool.FilterKnownIdHashes(tx, hashes)
1050: 		if err != nil {
1051: 			return err
1052: 		}
1053: 		f.keepAnnouncersOfTracked(hashes, unknownHashes, sentryClient, req.PeerId)
1054: 		unknownHashes, reservedAt := f.skipRecentlyRequested(unknownHashes, sentryClient, req.PeerId)
1055: 		if err := f.requestUnknown(unknownHashes, reservedAt, fetchPeer{sentryClient, gointerfaces.ConvertH512ToHash(req.PeerId)}); err != nil {
1056: 			return err
1057: 		}
1058: 	case sentryproto.MessageId_NEW_POOLED_TRANSACTION_HASHES_68:
1059: 		if count, err := peekAnnouncementCount(req.Data); err == nil && count > maxHashesPerMsg {
1060: 			f.logger.Warn("Oversized hash announcement",
1061: 				"peer", req.PeerId, "count", count)
1062: 			f.penalizePeer(ctx, sentryClient, req.PeerId)
1063: 			return nil
1064: 		}
1065: 		txTypes, sizes, hashes, _, err := parseAnnouncements(req.Data, 0)
1066: 		if err != nil {
1067: 			f.logger.Debug("[txpool] penalizing peer for malformed NewPooledTransactionHashes68", "peer", req.PeerId, "err", err)
1068: 			f.penalizePeer(ctx, sentryClient, req.PeerId)
1069: 			return nil
1070: 		}
```

## txnprovider/txpool/fetch.go lines 1130-1215
```
1130: 			Data:   &sentryproto.OutboundMessageData{Id: messageID, Data: encodedRequest},
1131: 			PeerId: req.PeerId,
1132: 		}, &grpc.EmptyCallOption{}); err != nil {
1133: 			return err
1134: 		}
1135: 	case sentryproto.MessageId_POOLED_TRANSACTIONS_66, sentryproto.MessageId_TRANSACTIONS_66:
1136: 		txns := TxnSlots{}
1137: 		switch req.Id {
1138: 		case sentryproto.MessageId_TRANSACTIONS_66:
1139: 			if hasBlobTxn(req.Data) {
1140: 				f.logger.Debug("[txpool] penalizing peer for broadcast blob tx", "peer", req.PeerId)
1141: 				f.penalizePeer(ctx, sentryClient, req.PeerId)
1142: 				return nil
1143: 			}
1144: 			if err := f.threadSafeParsePooledTxn(func(parseContext *TxnParseContext) error {
1145: 				if _, err := ParseTransactions(req.Data, 0, parseContext, &txns, func(hash []byte) error {
1146: 					known, err := f.pool.IdHashKnown(tx, hash)
1147: 					if err != nil {
1148: 						return fmt.Errorf("%w: %w", errInternalDB, err)
1149: 					}
1150: 					if known {
1151: 						return ErrRejected
1152: 					}
1153: 					return nil
1154: 				}); err != nil {
1155: 					return err
1156: 				}
1157: 				return nil
1158: 			}); err != nil {
1159: 				if errors.Is(err, errInternalDB) {
1160: 					return err
1161: 				}
1162: 				f.logger.Debug("[txpool] penalizing peer for malformed Transactions66", "peer", req.PeerId, "err", err)
1163: 				f.penalizePeer(ctx, sentryClient, req.PeerId)
1164: 				return nil
1165: 			}
1166: 		case sentryproto.MessageId_POOLED_TRANSACTIONS_66:
1167: 			if err := f.threadSafeParsePooledTxn(func(parseContext *TxnParseContext) error {
1168: 				if _, _, err := ParsePooledTransactions66(req.Data, 0, parseContext, &txns, func(hash []byte) error {
1169: 					known, err := f.pool.IdHashKnown(tx, hash)
1170: 					if err != nil {
1171: 						return fmt.Errorf("%w: %w", errInternalDB, err)
1172: 					}
1173: 					if known {
1174: 						return ErrRejected
1175: 					}
1176: 					return nil
1177: 				}); err != nil {
1178: 					return err
1179: 				}
1180: 				return nil
1181: 			}); err != nil {
1182: 				if errors.Is(err, errInternalDB) {
1183: 					return err
1184: 				}
1185: 				f.logger.Debug("[txpool] penalizing peer for malformed PooledTransactions66", "peer", req.PeerId, "err", err)
1186: 				f.penalizePeer(ctx, sentryClient, req.PeerId)
1187: 				return nil
1188: 			}
1189: 		default:
1190: 			return fmt.Errorf("unexpected message: %s", req.Id.String())
1191: 		}
1192: 		// Post-parse peer-behaviour checks. checkPooledTxnAnnouncement only
1193: 		// applies to the POOLED_TRANSACTIONS_66 (pull) path since TRANSACTIONS_66
1194: 		// has no prior announcement to compare against.
1195: 		for i := range txns.Txns {
1196: 			if req.Id == sentryproto.MessageId_POOLED_TRANSACTIONS_66 {
1197: 				if err := f.checkPooledTxnAnnouncement(req.PeerId, txns.Txns[i]); err != nil {
1198: 					f.logger.Debug("[txpool] penalizing peer for mismatched tx announcement", "peer", req.PeerId, "err", err)
1199: 					f.penalizePeer(ctx, sentryClient, req.PeerId)
1200: 					return nil
1201: 				}
1202: 			}
1203: 			if err := f.checkBlobSidecar(txns.Txns[i]); err != nil {
1204: 				f.logger.Debug("[txpool] penalizing peer for bad blob sidecar", "peer", req.PeerId, "err", err)
1205: 				f.penalizePeer(ctx, sentryClient, req.PeerId)
1206: 				return nil
1207: 			}
1208: 		}
1209: 		if len(txns.Txns) == 0 {
1210: 			return nil
1211: 		}
1212: 		f.pool.AddRemoteTxns(ctx, txns, req.PeerId, sentryClient)
1213: 	default:
1214: 		defer f.logger.Trace("[txpool] dropped p2p message", "id", req.Id)
1215: 	}
```

## txnprovider/txpool/send.go lines 50-56
```
50: 
51: const (
52: 	// p2pTxPacketLimit is the target size for outbound transaction and announcement
53: 	// packets. Adding the last transaction can push a batch over the target.
54: 	p2pTxPacketLimit = 100 * 1024
55: )
56: 
```

## txnprovider/txpool/pool.go lines 68-74
```
68: )
69: 
70: // txMaxBroadcastSize is the max size of a transaction that will be broadcast.
71: // All transactions with a higher size will be announced and need to be fetched
72: // by the peer.
73: const txMaxBroadcastSize = 4 * 1024
74: 
```

## txnprovider/txpool/pool.go lines 3090-3140
```
3090: 						hasBlobs := t == BlobTxnType || len(slotRlp) != wrappedSize
3091: 
3092: 						// Empty rlp can happen if a transaction we want to broadcast has just been mined, for example
3093: 						slotsRlp = append(slotsRlp, slotRlp)
3094: 						if p.IsLocal(hash) {
3095: 							localTxnTypes = append(localTxnTypes, t)
3096: 							localTxnSizes = append(localTxnSizes, size)
3097: 							localTxnHashes = append(localTxnHashes, hash...)
3098: 
3099: 							// "Nodes MUST NOT automatically broadcast blob transactions to their peers" - EIP-4844
3100: 							if !hasBlobs {
3101: 								localTxnRlps = append(localTxnRlps, slotRlp)
3102: 								broadcastHashes = append(broadcastHashes, hash...)
3103: 							}
3104: 						} else {
3105: 							remoteTxnTypes = append(remoteTxnTypes, t)
3106: 							remoteTxnSizes = append(remoteTxnSizes, size)
3107: 							remoteTxnHashes = append(remoteTxnHashes, hash...)
3108: 
3109: 							// "Nodes MUST NOT automatically broadcast blob transactions to their peers" - EIP-4844
3110: 							if !hasBlobs && len(slotRlp) < txMaxBroadcastSize {
3111: 								remoteTxnRlps = append(remoteTxnRlps, slotRlp)
3112: 							}
3113: 						}
3114: 					}
3115: 					return nil
3116: 				}); err != nil {
3117: 					p.logger.Error("[txpool] collect info to propagate", "err", err)
3118: 					return
3119: 				}
3120: 				if p.newSlotsStreams != nil {
3121: 					p.newSlotsStreams.Broadcast(&txpoolproto.OnAddReply{RplTxs: slotsRlp}, p.logger)
3122: 				}
3123: 
3124: 				// broadcast local transactions
3125: 				const localTxnsBroadcastMaxPeers uint64 = 10
3126: 				txnSentTo := p.p2pSender.BroadcastPooledTxns(localTxnRlps, localTxnsBroadcastMaxPeers)
3127: 				for i, peer := range txnSentTo {
3128: 					p.logger.Trace("Local txn broadcast", "txHash", hex.EncodeToString(broadcastHashes.At(i)), "toPeer", peer)
3129: 				}
3130: 				hashSentTo := p.p2pSender.AnnouncePooledTxns(localTxnTypes, localTxnSizes, localTxnHashes, localTxnsBroadcastMaxPeers*2)
3131: 				for i := 0; i < localTxnHashes.Len(); i++ {
3132: 					hash := localTxnHashes.At(i)
3133: 					p.logger.Trace("Local txn announced", "txHash", hex.EncodeToString(hash), "toPeer", hashSentTo[i], "baseFee", p.pendingBaseFee.Load())
3134: 				}
3135: 
3136: 				// broadcast remote transactions
3137: 				const remoteTxnsBroadcastMaxPeers uint64 = 3
3138: 				p.p2pSender.BroadcastPooledTxns(remoteTxnRlps, remoteTxnsBroadcastMaxPeers)
3139: 				p.p2pSender.AnnouncePooledTxns(remoteTxnTypes, remoteTxnSizes, remoteTxnHashes, remoteTxnsBroadcastMaxPeers*2)
3140: 			}()
```

## execution/p2p/fetcher_config.go lines 23-30
```
23: 
24: var defaultFetcherConfig = FetcherConfig{
25: 	responseTimeout:    10 * time.Second,
26: 	retryBackOff:       time.Second,
27: 	maxRetries:         1,
28: 	requestIdGenerator: rand.Uint64,
29: }
30: 
```

## execution/p2p/fetcher_base.go lines 280-315
```
280: 	}
281: 
282: 	unregister := f.messageListener.RegisterBlockHeadersObserver(observer)
283: 	defer unregister()
284: 
285: 	requestId := f.config.requestIdGenerator()
286: 	err := f.messageSender.SendGetBlockHeaders(ctx, peerId, eth.GetBlockHeadersPacket66{
287: 		RequestId:             requestId,
288: 		GetBlockHeadersPacket: request,
289: 	})
290: 	if err != nil {
291: 		return FetcherResponse[[]*types.Header]{}, err
292: 	}
293: 
294: 	message, messageSize, err := awaitResponse(ctx, responseTimeout, messages, filterBlockHeaders(peerId, requestId))
295: 	if err != nil {
296: 		return FetcherResponse[[]*types.Header]{}, err
297: 	}
298: 
299: 	return FetcherResponse[[]*types.Header]{
300: 		Data:      message.BlockHeadersPacket,
301: 		TotalSize: messageSize,
302: 	}, nil
303: }
304: 
305: func (f *FetcherBase) validateHeadersResponse(headers []*types.Header, start, amount uint64) error {
306: 	headersLen := uint64(len(headers))
307: 	if headersLen > amount {
308: 		return &ErrTooManyHeaders{
309: 			requested: int(amount),
310: 			received:  len(headers),
311: 		}
312: 	}
313: 
314: 	var prevHash common.Hash
315: 	for i, header := range headers {
```

## p2p/server.go lines 50-72
```
50: )
51: 
52: const (
53: 	defaultDialTimeout = 15 * time.Second
54: 
55: 	// This is the fairness knob for the discovery mixer. When looking for peers, we'll
56: 	// wait this long for a single source of candidates before moving on and trying other
57: 	// sources.
58: 	discmixTimeout = 5 * time.Second
59: 
60: 	// Connectivity defaults.
61: 	defaultDialRatio = 3
62: 
63: 	// This time limits inbound connection attempts per source IP.
64: 	inboundThrottleTime = 30 * time.Second
65: 
66: 	// Maximum time allowed for reading a complete message.
67: 	// This is effectively the amount of time a connection can be idle.
68: 	frameReadTimeout = 30 * time.Second
69: 
70: 	// Maximum amount of time allowed for writing a complete message.
71: 	frameWriteTimeout = 20 * time.Second
72: 
```

## p2p/server.go lines 905-925
```
905: 		}()
906: 	}
907: }
908: 
909: func (srv *Server) checkInboundConn(remoteIP netip.Addr) error {
910: 	if !remoteIP.IsValid() {
911: 		return nil
912: 	}
913: 	// Reject connections that do not match NetRestrict.
914: 	if srv.NetRestrict != nil && !srv.NetRestrict.ContainsAddr(remoteIP) {
915: 		return errors.New("not whitelisted in NetRestrict")
916: 	}
917: 	// Reject Internet peers that try too often.
918: 	now := srv.clock.Now()
919: 	srv.inboundHistory.expire(now, nil)
920: 	if !netutil.AddrIsLAN(remoteIP) && srv.inboundHistory.contains(remoteIP.String()) {
921: 		return errors.New("too many attempts")
922: 	}
923: 	srv.inboundHistory.add(remoteIP.String(), now.Add(inboundThrottleTime))
924: 	return nil
925: }
```

## p2p/peer.go lines 45-55
```
45: 
46: const (
47: 	baseProtocolVersion    = 5
48: 	baseProtocolLength     = uint64(16)
49: 	baseProtocolMaxMsgSize = 2 * 1024
50: 
51: 	snappyProtocolVersion = 5
52: 
53: 	pingInterval = 15 * time.Second
54: )
55: 
```

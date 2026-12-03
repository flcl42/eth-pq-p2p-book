# Code excerpts from ethereum/go-ethereum at commit 6fe8b63d41be9218808adb9b25d6b21c55b37b54 (read 2026-11-27)

## eth/protocols/eth/protocol.go lines 45-56
```
45: var ProtocolVersions = []uint{ETH72, ETH71, ETH70, ETH69}
46: 
47: // protocolLengths are the number of implemented message corresponding to
48: // different protocol versions.
49: var protocolLengths = map[uint]uint64{ETH69: 18, ETH70: 18, ETH71: 20, ETH72: 22}
50: 
51: // maxMessageSize is the maximum cap on the size of a protocol message.
52: const maxMessageSize = 10 * 1024 * 1024
53: 
54: // This is the maximum number of transactions in a Transactions message.
55: const maxTransactionAnnouncements = 5000
56: 
```

## eth/protocols/eth/handshake.go lines 30-163
```
30: const (
31: 	// handshakeTimeout is the maximum allowed time for the `eth` handshake to
32: 	// complete before dropping the connection.= as malicious.
33: 	handshakeTimeout = 5 * time.Second
34: )
35: 
36: // Handshake executes the eth protocol handshake, negotiating version number,
37: // network IDs, difficulties, head and genesis blocks.
38: func (p *Peer) Handshake(networkID uint64, chain forkid.Blockchain, rangeMsg BlockRangeUpdatePacket) error {
39: 	var (
40: 		genesis    = chain.Genesis()
41: 		latest     = chain.CurrentHeader()
42: 		forkID     = forkid.NewID(chain.Config(), genesis, latest.Number.Uint64(), latest.Time)
43: 		forkFilter = forkid.NewFilter(chain)
44: 	)
45: 
46: 	errc := make(chan error, 2)
47: 	go func() {
48: 		pkt := &StatusPacket{
49: 			ProtocolVersion: uint32(p.version),
50: 			NetworkID:       networkID,
51: 			Genesis:         genesis.Hash(),
52: 			ForkID:          forkID,
53: 			EarliestBlock:   rangeMsg.EarliestBlock,
54: 			LatestBlock:     rangeMsg.LatestBlock,
55: 			LatestBlockHash: rangeMsg.LatestBlockHash,
56: 		}
57: 		errc <- p2p.Send(p.rw, StatusMsg, pkt)
58: 	}()
59: 	var status StatusPacket // safe to read after two values have been received from errc
60: 	go func() {
61: 		errc <- p.readStatus(networkID, &status, genesis.Hash(), forkFilter)
62: 	}()
63: 
64: 	return waitForHandshake(errc, p)
65: }
66: 
67: func (p *Peer) readStatus(networkID uint64, status *StatusPacket, genesis common.Hash, forkFilter forkid.Filter) error {
68: 	if err := p.readStatusMsg(status); err != nil {
69: 		return err
70: 	}
71: 	if status.NetworkID != networkID {
72: 		return fmt.Errorf("%w: %d (!= %d)", errNetworkIDMismatch, status.NetworkID, networkID)
73: 	}
74: 	if uint(status.ProtocolVersion) != p.version {
75: 		return fmt.Errorf("%w: %d (!= %d)", errProtocolVersionMismatch, status.ProtocolVersion, p.version)
76: 	}
77: 	if status.Genesis != genesis {
78: 		return fmt.Errorf("%w: %x (!= %x)", errGenesisMismatch, status.Genesis, genesis)
79: 	}
80: 	if err := forkFilter(status.ForkID); err != nil {
81: 		return fmt.Errorf("%w: %v", errForkIDRejected, err)
82: 	}
83: 	// Handle initial block range.
84: 	initRange := &BlockRangeUpdatePacket{
85: 		EarliestBlock:   status.EarliestBlock,
86: 		LatestBlock:     status.LatestBlock,
87: 		LatestBlockHash: status.LatestBlockHash,
88: 	}
89: 	if err := initRange.Validate(); err != nil {
90: 		return fmt.Errorf("%w: %v", errInvalidBlockRange, err)
91: 	}
92: 	p.lastRange.Store(initRange)
93: 	return nil
94: }
95: 
96: // readStatusMsg reads the first message on the connection.
97: func (p *Peer) readStatusMsg(dst any) error {
98: 	msg, err := p.rw.ReadMsg()
99: 	if err != nil {
100: 		return err
101: 	}
102: 	if msg.Code != StatusMsg {
103: 		return fmt.Errorf("%w: first msg has code %x (!= %x)", errNoStatusMsg, msg.Code, StatusMsg)
104: 	}
105: 	if msg.Size > maxMessageSize {
106: 		return fmt.Errorf("%w: %v > %v", errMsgTooLarge, msg.Size, maxMessageSize)
107: 	}
108: 	if err := msg.Decode(dst); err != nil {
109: 		return err
110: 	}
111: 	return nil
112: }
113: 
114: func waitForHandshake(errc <-chan error, p *Peer) error {
115: 	timeout := time.NewTimer(handshakeTimeout)
116: 	defer timeout.Stop()
117: 	for range 2 {
118: 		select {
119: 		case err := <-errc:
120: 			if err != nil {
121: 				markError(p, err)
122: 				return err
123: 			}
124: 		case <-timeout.C:
125: 			markError(p, p2p.DiscReadTimeout)
126: 			return p2p.DiscReadTimeout
127: 		}
128: 	}
129: 	return nil
130: }
131: 
132: // markError registers the error with the corresponding metric.
133: func markError(p *Peer, err error) {
134: 	if !metrics.Enabled() {
135: 		return
136: 	}
137: 	m := meters.get(p.Inbound())
138: 	switch {
139: 	case errors.Is(err, errNetworkIDMismatch):
140: 		m.networkIDMismatch.Mark(1)
141: 	case errors.Is(err, errProtocolVersionMismatch):
142: 		m.protocolVersionMismatch.Mark(1)
143: 	case errors.Is(err, errGenesisMismatch):
144: 		m.genesisMismatch.Mark(1)
145: 	case errors.Is(err, errForkIDRejected):
146: 		m.forkidRejected.Mark(1)
147: 	case errors.Is(err, p2p.DiscReadTimeout):
148: 		m.timeoutError.Mark(1)
149: 	default:
150: 		m.peerError.Mark(1)
151: 	}
152: }
153: 
154: // Validate checks basic validity of a block range announcement.
155: func (p *BlockRangeUpdatePacket) Validate() error {
156: 	if p.EarliestBlock > p.LatestBlock {
157: 		return errors.New("earliest > latest")
158: 	}
159: 	if p.LatestBlockHash == (common.Hash{}) {
160: 		return errors.New("zero latest hash")
161: 	}
162: 	return nil
163: }
```

## eth/protocols/eth/handler.go lines 35-73
```
35: const (
36: 	// softResponseLimit is the target maximum size of replies to data retrievals.
37: 	softResponseLimit = 2 * 1024 * 1024
38: 
39: 	// maxPacketSize is the devp2p message size limit commonly enforced by clients.
40: 	// Any packet exceeding this limit must be rejected.
41: 	maxPacketSize = 10 * 1024 * 1024
42: 
43: 	// receiptsEnvelopeReserve is the space reserved from maxPacketSize for the
44: 	// receipts packet envelope.
45: 	receiptsEnvelopeReserve = 32
46: 
47: 	// maxHeadersServe is the maximum number of block headers to serve. This number
48: 	// is there to limit the number of disk lookups.
49: 	maxHeadersServe = 1024
50: 
51: 	// maxBodiesServe is the maximum number of block bodies to serve. This number
52: 	// is mostly there to limit the number of disk lookups. With 24KB block sizes
53: 	// nowadays, the practical limit will always be softResponseLimit.
54: 	maxBodiesServe = 1024
55: 
56: 	// maxReceiptsServe is the maximum number of block receipts to serve. This
57: 	// number is mostly there to limit the number of disk lookups. With block
58: 	// containing 200+ transactions nowadays, the practical limit will always
59: 	// be softResponseLimit.
60: 	maxReceiptsServe = 1024
61: 
62: 	// maxBALsServe is the maximum number of block access lists to serve.
63: 	maxBALsServe = 1024
64: 
65: 	// maxPooledTxServe is the maximum number of pooled transaction lookups to
66: 	// perform per request. Lookups for unknown hashes do not contribute to the
67: 	// response size, so this number is there to bound the work done on requests
68: 	// stuffed with junk hashes.
69: 	maxPooledTxServe = 4096
70: 
71: 	// maxCellsServe is the maximum number of cell lookups to perform per request.
72: 	maxCellsServe = 4096
73: )
```

## eth/protocols/eth/handler.go lines 266-309
```
266: // handleMessage is invoked whenever an inbound message is received from a remote
267: // peer. The remote connection is torn down upon returning any error.
268: func handleMessage(backend Backend, peer *Peer) error {
269: 	// Read the next message from the remote peer, and ensure it's fully consumed
270: 	msg, err := peer.rw.ReadMsg()
271: 	if err != nil {
272: 		return err
273: 	}
274: 	defer msg.Discard()
275: 	if msg.Size > maxMessageSize {
276: 		return fmt.Errorf("%w: %v > %v", errMsgTooLarge, msg.Size, maxMessageSize)
277: 	}
278: 
279: 	var handlers map[uint64]msgHandler
280: 	switch peer.version {
281: 	case ETH69:
282: 		handlers = eth69
283: 	case ETH70:
284: 		handlers = eth70
285: 	case ETH71:
286: 		handlers = eth71
287: 	case ETH72:
288: 		handlers = eth72
289: 	default:
290: 		return fmt.Errorf("unknown eth protocol version: %v", peer.version)
291: 	}
292: 
293: 	// Track the amount of time it takes to serve the request and run the handler
294: 	if metrics.Enabled() {
295: 		h := fmt.Sprintf("%s/%s/%d/%#02x", p2p.HandleHistName, ProtocolName, peer.Version(), msg.Code)
296: 		defer func(start time.Time) {
297: 			sampler := func() metrics.Sample {
298: 				return metrics.ResettingSample(
299: 					metrics.NewExpDecaySample(1028, 0.015),
300: 				)
301: 			}
302: 			metrics.GetOrRegisterHistogramLazy(h, nil, sampler).Update(time.Since(start).Microseconds())
303: 		}(time.Now())
304: 	}
305: 	if handler := handlers[msg.Code]; handler != nil {
306: 		return handler(backend, msg, peer)
307: 	}
308: 	return fmt.Errorf("%w: %v", errInvalidMsgCode, msg.Code)
309: }
```

## eth/protocols/eth/handlers.go lines 60-75
```
60: func serviceNonContiguousBlockHeaderQuery(chain *core.BlockChain, query *GetBlockHeadersRequest, peer *Peer) []rlp.RawValue {
61: 	hashMode := query.Origin.Hash != (common.Hash{})
62: 	first := true
63: 	maxNonCanonical := uint64(100)
64: 
65: 	// Gather headers until the fetch or network limits is reached
66: 	var (
67: 		bytes   common.StorageSize
68: 		headers []rlp.RawValue
69: 		unknown bool
70: 		lookups int
71: 	)
72: 	for !unknown && len(headers) < int(query.Amount) && bytes < softResponseLimit &&
73: 		len(headers) < maxHeadersServe && lookups < 2*maxHeadersServe {
74: 		lookups++
75: 		// Retrieve the next header satisfying the query
```

## eth/protocols/eth/handlers.go lines 110-120
```
110: 		case hashMode && !query.Reverse:
111: 			// Hash based traversal towards the leaf block
112: 			var (
113: 				current = origin.Number.Uint64()
114: 				next    = current + query.Skip + 1
115: 			)
116: 			if next <= current {
117: 				infos, _ := json.MarshalIndent(peer.Peer.Info(), "", "  ")
118: 				peer.Log().Warn("GetBlockHeaders skip overflow attack", "current", current, "skip", query.Skip, "next", next, "attacker", infos)
119: 				unknown = true
120: 			} else {
```

## eth/protocols/eth/handlers.go lines 231-250
```
231: func ServiceGetBlockBodiesQuery(chain *core.BlockChain, query GetBlockBodiesRequest) []rlp.RawValue {
232: 	// Gather blocks until the fetch or network limits is reached
233: 	var (
234: 		bytes  int
235: 		bodies []rlp.RawValue
236: 	)
237: 	for lookups, hash := range query {
238: 		if bytes >= softResponseLimit || len(bodies) >= maxBodiesServe ||
239: 			lookups >= 2*maxBodiesServe {
240: 			break
241: 		}
242: 		data := chain.GetBodyRLP(hash)
243: 		if len(data) == 0 {
244: 			break // If we don't have this block's body, stop serving.
245: 		}
246: 		bodies = append(bodies, data)
247: 		bytes += len(data)
248: 	}
249: 	return bodies
250: }
```

## eth/protocols/eth/handlers.go lines 304-347
```
304: // serviceGetReceiptsQuery70 assembles the response to a receipt query.
305: // If the receipts exceed 10 MiB, it trims them and sets the
306: // lastBlockIncomplete flag. Indices smaller than firstBlockReceiptIndex
307: // are omitted from the first block receipt list.
308: func serviceGetReceiptsQuery70(chain *core.BlockChain, query GetReceiptsRequest, firstBlockReceiptIndex uint64) (rlp.RawList[*ReceiptList], bool) {
309: 	var (
310: 		bytes    int
311: 		receipts rlp.RawList[*ReceiptList]
312: 	)
313: 	for i, hash := range query {
314: 		if bytes >= softResponseLimit || receipts.Len() >= maxReceiptsServe {
315: 			break
316: 		}
317: 		results := chain.GetReceiptsRLP(hash)
318: 		// If we don't have this block's receipts or body, stop serving.
319: 		if results == nil {
320: 			break
321: 		}
322: 		body := chain.GetBodyRLP(hash)
323: 		if body == nil {
324: 			break
325: 		}
326: 		q := receiptQueryParams{sizeLimit: uint64(maxPacketSize - receiptsEnvelopeReserve - bytes)}
327: 		if i == 0 {
328: 			q.firstIndex = firstBlockReceiptIndex
329: 		}
330: 		results, incomplete, err := blockReceiptsToNetwork(results, body, q)
331: 		if err != nil {
332: 			log.Error("Error in block receipts conversion", "hash", hash, "err", err)
333: 			break
334: 		}
335: 		if results == nil {
336: 			// This case triggers when the first receipt of the block receipts list doesn't
337: 			// fit. We don't append anything to the response here and consider it finished.
338: 			break
339: 		}
340: 		receipts.AppendRaw(results)
341: 		bytes += len(results)
342: 		if incomplete {
343: 			return receipts, true
344: 		}
345: 	}
346: 	return receipts, false
347: }
```

## eth/protocols/eth/handlers.go lines 410-439
```
410: const (
411: 	minTxEncodedSize         = 1 + 9      // Min size for RLP encoded transaction
412: 	minWithdrawalEncodedSize = 1 + 3 + 21 // Min size for RLP encoded withdrawal
413: 	minReceiptEncodedSize    = 1 + 4      // Min size for RLP encoded receipt
414: )
415: 
416: // checkBodyItemCounts rejects bodies containing more transactions or withdrawals
417: // than can fit in their encoded size.
418: func checkBodyItemCounts(body *BlockBody) error {
419: 	if n := body.Transactions.Len(); n*minTxEncodedSize > len(body.Transactions.Content()) {
420: 		return fmt.Errorf("%d transactions in %d bytes", n, len(body.Transactions.Content()))
421: 	}
422: 	if body.Withdrawals != nil {
423: 		if n := body.Withdrawals.Len(); n*minWithdrawalEncodedSize > len(body.Withdrawals.Content()) {
424: 			return fmt.Errorf("%d withdrawals in %d bytes", n, len(body.Withdrawals.Content()))
425: 		}
426: 	}
427: 	return nil
428: }
429: 
430: // checkReceiptItemCounts rejects receipt lists containing more receipts than
431: // can fit in their encoded size.
432: func checkReceiptItemCounts(lists []*ReceiptList) error {
433: 	for i, list := range lists {
434: 		if n := list.items.Len(); n*minReceiptEncodedSize > len(list.items.Content()) {
435: 			return fmt.Errorf("list %d: %d receipts in %d bytes", i, n, len(list.items.Content()))
436: 		}
437: 	}
438: 	return nil
439: }
```

## eth/protocols/eth/handlers.go lines 606-693
```
606: func handleNewPooledTransactionHashes(backend Backend, msg Decoder, peer *Peer) error {
607: 	// New transaction announcement arrived, make sure we have
608: 	// a valid and fresh chain to handle them
609: 	if !backend.AcceptTxs() {
610: 		return nil
611: 	}
612: 	ann := new(NewPooledTransactionHashesPacket71)
613: 	if err := msg.Decode(ann); err != nil {
614: 		return err
615: 	}
616: 	if len(ann.Hashes) != len(ann.Types) || len(ann.Hashes) != len(ann.Sizes) {
617: 		return fmt.Errorf("NewPooledTransactionHashes: invalid len of fields in %v %v %v", len(ann.Hashes), len(ann.Types), len(ann.Sizes))
618: 	}
619: 	// Schedule all the unknown hashes for retrieval
620: 	for _, hash := range ann.Hashes {
621: 		peer.MarkTransaction(hash)
622: 	}
623: 	return backend.Handle(peer, ann)
624: }
625: 
626: func handleNewPooledTransactionHashes72(backend Backend, msg Decoder, peer *Peer) error {
627: 	// New transaction announcement arrived, make sure we have
628: 	// a valid and fresh chain to handle them
629: 	if !backend.AcceptTxs() {
630: 		return nil
631: 	}
632: 	ann := new(NewPooledTransactionHashesPacket72)
633: 	if err := msg.Decode(ann); err != nil {
634: 		return err
635: 	}
636: 	if len(ann.Hashes) != len(ann.Types) || len(ann.Hashes) != len(ann.Sizes) {
637: 		return fmt.Errorf("NewPooledTransactionHashes: invalid len of fields in %v %v %v", len(ann.Hashes), len(ann.Types), len(ann.Sizes))
638: 	}
639: 	// Schedule all the unknown hashes for retrieval
640: 	for _, hash := range ann.Hashes {
641: 		peer.MarkTransaction(hash)
642: 	}
643: 	return backend.Handle(peer, ann)
644: }
645: 
646: func handleGetPooledTransactions(backend Backend, msg Decoder, peer *Peer) error {
647: 	// Decode the pooled transactions retrieval message
648: 	var query GetPooledTransactionsPacket
649: 	if err := msg.Decode(&query); err != nil {
650: 		return err
651: 	}
652: 	hashes, txs := answerGetPooledTransactions(backend, query.GetPooledTransactionsRequest, peer.version)
653: 	return peer.ReplyPooledTransactionsRLP(query.RequestId, hashes, txs)
654: }
655: 
656: func answerGetPooledTransactions(backend Backend, query GetPooledTransactionsRequest, version uint) ([]common.Hash, []rlp.RawValue) {
657: 	// Gather transactions until the fetch or network limits is reached
658: 	var (
659: 		bytes  int
660: 		hashes []common.Hash
661: 		txs    []rlp.RawValue
662: 	)
663: 	for i, hash := range query {
664: 		if bytes >= softResponseLimit || i >= maxPooledTxServe {
665: 			break
666: 		}
667: 		// Retrieve the requested transaction, skipping if unknown to us
668: 		encoded := backend.TxPool().GetRLP(hash, version)
669: 		if len(encoded) == 0 {
670: 			continue
671: 		}
672: 		hashes = append(hashes, hash)
673: 		txs = append(txs, encoded)
674: 		bytes += len(encoded)
675: 	}
676: 	return hashes, txs
677: }
678: 
679: func handleTransactions(backend Backend, msg Decoder, peer *Peer) error {
680: 	// Transactions arrived, make sure we have a valid and fresh chain to handle them
681: 	if !backend.AcceptTxs() {
682: 		return nil
683: 	}
684: 	// Transactions can be processed, parse all of them and deliver to the pool
685: 	var txs TransactionsPacket
686: 	if err := msg.Decode(&txs); err != nil {
687: 		return err
688: 	}
689: 	if txs.Len() > maxTransactionAnnouncements {
690: 		return fmt.Errorf("too many transactions")
691: 	}
692: 	return backend.Handle(peer, &txs)
693: }
```

## eth/protocols/eth/handlers.go lines 718-787
```
718: func handleBlockRangeUpdate(backend Backend, msg Decoder, peer *Peer) error {
719: 	var update BlockRangeUpdatePacket
720: 	if err := msg.Decode(&update); err != nil {
721: 		return err
722: 	}
723: 	if err := update.Validate(); err != nil {
724: 		return err
725: 	}
726: 	// We don't do anything with these messages for now, just store them on the peer.
727: 	peer.lastRange.Store(&update)
728: 	return nil
729: }
730: 
731: func handleGetCells(backend Backend, msg Decoder, peer *Peer) error {
732: 	// Decode the cell retrieval message
733: 	var query GetCellsRequestPacket
734: 	if err := msg.Decode(&query); err != nil {
735: 		return err
736: 	}
737: 	hashes, cells, custody := answerGetCells(backend, GetCellsRequest{Hashes: query.Hashes, Mask: query.Mask})
738: 	return peer.ReplyCells(query.RequestId, hashes, cells, custody)
739: }
740: 
741: func answerGetCells(backend Backend, query GetCellsRequest) ([]common.Hash, [][]kzg4844.Cell, types.CustodyBitmap) {
742: 	var (
743: 		cellCounts int
744: 		hashes     []common.Hash
745: 		cells      [][]kzg4844.Cell
746: 	)
747: 	maxCells := softResponseLimit / 2048
748: 	for i, hash := range query.Hashes {
749: 		if cellCounts >= maxCells || i >= maxCellsServe {
750: 			break
751: 		}
752: 		// Look up the blob versioned hashes for this transaction
753: 		vhashes := backend.BlobPool().GetBlobHashes(hash)
754: 		if len(vhashes) == 0 {
755: 			continue
756: 		}
757: 		blobCells, _, _ := backend.BlobPool().GetBlobCells(vhashes, query.Mask)
758: 
759: 		// Flatten per-blob cells into a single slice. If any blob has a nil
760: 		// entry (unavailable cell), skip the entire transaction.
761: 		var flat []kzg4844.Cell
762: 		skip := false
763: 		for _, bc := range blobCells {
764: 			if bc == nil {
765: 				skip = true
766: 				break
767: 			}
768: 			for _, c := range bc {
769: 				if c == nil {
770: 					skip = true
771: 					break
772: 				}
773: 				flat = append(flat, *c)
774: 			}
775: 			if skip {
776: 				break
777: 			}
778: 		}
779: 		if skip || len(flat) == 0 {
780: 			continue
781: 		}
782: 		hashes = append(hashes, hash)
783: 		cells = append(cells, flat)
784: 		cellCounts += len(flat)
785: 	}
786: 	return hashes, cells, query.Mask
787: }
```

## eth/protocols/eth/handlers.go lines 819-841
```
819: // serviceGetBlockAccessListsQuery assembles the response to a BAL query.
820: // Unavailable BALs are returned as empty list entries.
821: func serviceGetBlockAccessListsQuery(chain *core.BlockChain, query GetBlockAccessListsRequest) rlp.RawList[rlp.RawValue] {
822: 	var (
823: 		bytes int
824: 		bals  rlp.RawList[rlp.RawValue]
825: 	)
826: 	for _, hash := range query {
827: 		if bytes >= softResponseLimit || bals.Len() >= maxBALsServe {
828: 			break
829: 		}
830: 		data := chain.GetAccessListRLP(hash)
831: 		if len(data) == 0 {
832: 			// The signal for missing BAL is the empty string, because
833: 			// an empty list is also a valid BAL.
834: 			bals.AppendRaw(rlp.EmptyString)
835: 			continue
836: 		}
837: 		bals.AppendRaw(data)
838: 		bytes += len(data)
839: 	}
840: 	return bals
841: }
```

## p2p/tracker/tracker.go lines 36-50
```
36: 
37: 	// maxTrackedPackets is a huge number to act as a failsafe on the number of
38: 	// pending requests the node will track. It should never be hit unless an
39: 	// attacker figures out a way to spin requests.
40: 	maxTrackedPackets = 10000
41: )
42: 
43: var (
44: 	ErrNoMatchingRequest = errors.New("no matching request")
45: 	ErrTooManyItems      = errors.New("response is larger than request allows")
46: 	ErrCollision         = errors.New("request ID collision")
47: 	ErrCodeMismatch      = errors.New("wrong response code for request")
48: 	ErrLimitReached      = errors.New("request limit reached")
49: 	ErrStopped           = errors.New("tracker stopped")
50: )
```

## p2p/tracker/tracker.go lines 98-133
```
98: func (t *Tracker) Track(req Request) error {
99: 	t.lock.Lock()
100: 	defer t.lock.Unlock()
101: 
102: 	if t.expire == nil {
103: 		return ErrStopped
104: 	}
105: 
106: 	// If there's a duplicate request, we've just random-collided (or more probably,
107: 	// we have a bug), report it. We could also add a metric, but we're not really
108: 	// expecting ourselves to be buggy, so a noisy warning should be enough.
109: 	if _, ok := t.pending[req.ID]; ok {
110: 		log.Error("Network request id collision", "cap", t.cap, "code", req.ReqCode, "id", req.ID)
111: 		return ErrCollision
112: 	}
113: 	// If we have too many pending requests, bail out instead of leaking memory
114: 	if pending := len(t.pending); pending >= maxTrackedPackets {
115: 		log.Error("Request tracker exceeded allowance", "pending", pending, "peer", t.peer, "cap", t.cap, "code", req.ReqCode)
116: 		return ErrLimitReached
117: 	}
118: 
119: 	// Id doesn't exist yet, start tracking it
120: 	req.time = time.Now()
121: 	req.expire = t.expire.PushBack(req.ID)
122: 	t.pending[req.ID] = &req
123: 
124: 	if metrics.Enabled() {
125: 		t.trackedGauge(req.ReqCode).Inc(1)
126: 	}
127: 
128: 	// If we've just inserted the first item, start the expiration timer
129: 	if t.wake == nil {
130: 		t.wake = time.AfterFunc(t.timeout, t.clean)
131: 	}
132: 	return nil
133: }
```

## p2p/tracker/tracker.go lines 203-228
```
203: // Fulfil fills a pending request, if any is available, reporting on various metrics.
204: func (t *Tracker) Fulfil(resp Response) error {
205: 	t.lock.Lock()
206: 	defer t.lock.Unlock()
207: 
208: 	// If it's a non existing request, track as stale response
209: 	req, ok := t.pending[resp.ID]
210: 	if !ok {
211: 		if metrics.Enabled() {
212: 			t.staleMeter(resp.MsgCode).Mark(1)
213: 		}
214: 		return ErrNoMatchingRequest
215: 	}
216: 
217: 	// If the response is funky, it might be some active attack
218: 	if req.RespCode != resp.MsgCode {
219: 		log.Warn("Network response code collision",
220: 			"have", fmt.Sprintf("%s:%s/%d:%d", t.peer, t.cap.Name, t.cap.Version, resp.MsgCode),
221: 			"want", fmt.Sprintf("%s:%s/%d:%d", t.peer, t.cap.Name, t.cap.Version, req.RespCode),
222: 		)
223: 		return ErrCodeMismatch
224: 	}
225: 	if resp.Size > req.Size {
226: 		return ErrTooManyItems
227: 	}
228: 
```

## eth/protocols/eth/peer.go lines 38-50
```
38: const (
39: 	// maxKnownTxs is the maximum transactions hashes to keep in the known list
40: 	// before starting to randomly evict them.
41: 	maxKnownTxs = 32768
42: 
43: 	// maxQueuedTxs is the maximum number of transactions to queue up before dropping
44: 	// older broadcasts.
45: 	maxQueuedTxs = 4096
46: 
47: 	// maxQueuedTxAnns is the maximum number of transaction announcements to queue up
48: 	// before dropping older announcements.
49: 	maxQueuedTxAnns = 4096
50: )
```

## eth/protocols/eth/peer.go lines 100-106
```
100: 		rw:            rw,
101: 		version:       version,
102: 		knownTxs:      newKnownCache(maxKnownTxs),
103: 		txBroadcast:   make(chan []common.Hash),
104: 		txAnnounce:    make(chan []common.Hash),
105: 		tracker:       tracker.New(cap, id, 5*time.Minute),
106: 		reqDispatch:   make(chan *request),
```

## eth/protocols/eth/peer.go lines 538-651
```
538: // bufferReceipts buffers a receipt packet, validating responses that span
539: // multiple packets and appending to previously collected receipts.
540: func (p *Peer) bufferReceipts(requestId uint64, receiptLists []*ReceiptList, lastBlockIncomplete bool) error {
541: 	p.receiptBufferLock.Lock()
542: 	defer p.receiptBufferLock.Unlock()
543: 
544: 	buffer := p.receiptBuffer[requestId]
545: 
546: 	// Short circuit for the canceled response
547: 	if buffer == nil {
548: 		return nil
549: 	}
550: 	// If the response is empty, the peer likely does not have the requested receipts.
551: 	// Forward the empty response to the internal handler regardless. However, note
552: 	// that an empty response marked as incomplete is considered invalid.
553: 	if len(receiptLists) == 0 {
554: 		delete(p.receiptBuffer, requestId)
555: 
556: 		if lastBlockIncomplete {
557: 			return errors.New("invalid empty receipt response with incomplete flag")
558: 		}
559: 		return nil
560: 	}
561: 	// Complete responses without buffered fragments can be verified by their
562: 	// receipt roots without applying the buffer bounds.
563: 	var logSize uint64
564: 	if lastBlockIncomplete {
565: 		var offset int
566: 		if len(buffer.list) > 0 {
567: 			offset = len(buffer.list) - 1
568: 		}
569: 		for i, receipts := range receiptLists {
570: 			var (
571: 				previousTxs int
572: 				previousLog uint64
573: 			)
574: 			if i == 0 && len(buffer.list) > 0 {
575: 				previousTxs = buffer.list[offset].items.Len()
576: 				previousLog = buffer.lastLogSize
577: 			}
578: 			var err error
579: 			logSize, err = p.validateBlockReceipts(receipts, previousTxs, previousLog, buffer.gasUsed[offset+i], buffer.numbers[offset+i], buffer.timestamps[offset+i])
580: 			if err != nil {
581: 				delete(p.receiptBuffer, requestId)
582: 				return err
583: 			}
584: 		}
585: 	}
586: 	if lastBlockIncomplete {
587: 		// Prevent sending a single empty receipt.
588: 		if len(receiptLists) == 1 && receiptLists[0].items.Len() == 0 {
589: 			delete(p.receiptBuffer, requestId)
590: 			return errors.New("no receipt delivered in incomplete receipt response")
591: 		}
592: 		buffer.lastLogSize = logSize
593: 	}
594: 	// Aggregate the response with any previously buffered receipts.
595: 	if len(buffer.list) > 0 {
596: 		buffer.list[len(buffer.list)-1].Append(receiptLists[0])
597: 		buffer.list = append(buffer.list, receiptLists[1:]...)
598: 	} else {
599: 		buffer.list = receiptLists
600: 	}
601: 	return nil
602: }
603: 
604: // flushReceipts retrieves the merged receipt lists from the buffer
605: // and removes the buffer entry. Returns nil if no buffered data exists.
606: func (p *Peer) flushReceipts(requestId uint64) []*ReceiptList {
607: 	p.receiptBufferLock.Lock()
608: 	defer p.receiptBufferLock.Unlock()
609: 
610: 	buffer, ok := p.receiptBuffer[requestId]
611: 	if !ok {
612: 		return nil
613: 	}
614: 	delete(p.receiptBuffer, requestId)
615: 	return buffer.list
616: }
617: 
618: // validateBlockReceipts validates the receipts of a single block, with its
619: // previously buffered part, and returns the accumulated log size.
620: func (p *Peer) validateBlockReceipts(receipts *ReceiptList, previousTxs int, previousLog uint64, gasUsed uint64, blockNumber uint64, timestamp uint64) (uint64, error) {
621: 	// Verify that the total number of transactions delivered is under the limit.
622: 	minTxGas := params.TxGas - params.TxGas/params.RefundQuotient
623: 	if p.chainConfig != nil {
624: 		number := new(big.Int).SetUint64(blockNumber)
625: 		switch {
626: 		case p.chainConfig.IsAmsterdam(number, timestamp):
627: 			// The header accounts for execution gas before refunds, with a
628: 			// floor of at least the EIP-2780 transaction base cost.
629: 			minTxGas = params.TxBaseCost2780
630: 		case p.chainConfig.IsPrague(number, timestamp):
631: 			// EIP-7623 applies the calldata gas floor after refunds.
632: 			minTxGas = params.TxGas
633: 		case p.chainConfig.IsLondon(number):
634: 			minTxGas = params.TxGas - params.TxGas/params.RefundQuotientEIP3529
635: 		}
636: 	}
637: 	if uint64(previousTxs+receipts.items.Len()) > gasUsed/minTxGas {
638: 		// should be dropped, don't clear the buffer
639: 		return 0, fmt.Errorf("total number of tx exceeded limit")
640: 	}
641: 	// Count log size per receipt
642: 	log, err := receipts.LogsSize()
643: 	if err != nil {
644: 		return 0, err
645: 	}
646: 	// Verify that the overall downloaded receipt size does not exceed the block gas limit.
647: 	if previousLog+log > gasUsed/params.LogDataGas {
648: 		return 0, fmt.Errorf("total download receipt size exceeded the limit")
649: 	}
650: 	return previousLog + log, nil
651: }
```

## eth/protocols/eth/dispatcher.go lines 304-332
```
304: 		case resOp := <-p.resDispatch:
305: 			res := resOp.res
306: 			res.Req = pending[res.id]
307: 
308: 			switch {
309: 			case res.Req == nil:
310: 				// Response arrived with an untracked ID. Since even cancelled
311: 				// requests are tracked until fulfillment, a dangling response
312: 				// means the remote peer implements the protocol badly.
313: 				resOp.fail <- errDanglingResponse
314: 
315: 			case res.Req.want != res.code:
316: 				// Response arrived, but it's a different packet type than the
317: 				// one expected by the requester. Either the local code is bad,
318: 				// or the remote peer send junk. In neither cases can we handle
319: 				// the packet.
320: 				resOp.fail <- fmt.Errorf("%w: have %d, want %d", errMismatchingResponseType, res.code, res.Req.want)
321: 
322: 			default:
323: 				// All dispatcher checks passed and the response was initialized
324: 				// with the matching request. Signal to the delivery routine that
325: 				// it can wait for a handler response and dispatch the data.
326: 				res.Time = res.recv.Sub(res.Req.Sent)
327: 				res.Roundtrips = res.Req.roundtrips
328: 				resOp.fail <- nil
329: 
330: 				// Stop tracking the request, the response dispatcher will deliver
331: 				delete(pending, res.id)
332: 			}
```

## eth/protocols/eth/broadcast.go lines 25-29
```
25: const (
26: 	// This is the target size for the packs of transactions or announcements. A
27: 	// pack can get larger than this if a single transactions exceeds this size.
28: 	maxTxPacketSize = 100 * 1024
29: )
```

## eth/protocols/eth/broadcast.go lines 78-85
```
78: 			}
79: 			// New batch of transactions to be broadcast, queue them (with cap)
80: 			queue = append(queue, hashes...)
81: 			if len(queue) > maxQueuedTxs {
82: 				// Fancy copy and resize to ensure buffer doesn't grow indefinitely
83: 				queue = queue[:copy(queue, queue[len(queue)-maxQueuedTxs:])]
84: 			}
85: 
```

## eth/handler.go lines 54-68
```
54: const (
55: 	// txChanSize is the size of channel listening to NewTxsEvent.
56: 	// The number is referenced from the size of tx pool.
57: 	txChanSize = 4096
58: 
59: 	// chainHeadChanSize is the size of channel listening to ChainHeadEvent.
60: 	chainHeadChanSize = 128
61: 
62: 	// txMaxBroadcastSize is the max size of a transaction that will be broadcasted.
63: 	// All transactions with a higher size will be announced and need to be fetched
64: 	// by the peer.
65: 	txMaxBroadcastSize = 4096
66: )
67: 
68: var syncChallengeTimeout = 15 * time.Second // Time allowance for a node to reply to the sync progress challenge
```

## eth/handler.go lines 334-356
```
334: 	reject := false // reserved peer slots
335: 	if h.downloader.ConfigSyncMode() == ethconfig.SnapSync {
336: 		// A peer is useful to the active state syncer only if it offers the snap
337: 		// extension at (or above) the syncer's version. Non-snap peers AND peers
338: 		// stuck on an older snap version (e.g. snap/1 while we sync via snap/2)
339: 		// are both "non-usable": the node still serves them, but they must not be
340: 		// allowed to fill the slots reserved for peers that can serve the sync.
341: 		minVersion := h.downloader.SnapSyncVersion()
342: 		usable := snap != nil && snap.Version() >= minVersion
343: 		if !usable {
344: 			// Reserve roughly half the slots for usable peers: only allow up to 5
345: 			// more non-usable peers (non-snap or below-version snap) than usable ones.
346: 			if all, snp := h.peers.len(), h.peers.snapLen(minVersion); all-snp > snp+5 {
347: 				reject = true
348: 			}
349: 		}
350: 	}
351: 	// Ignore maxPeers if this is a trusted peer
352: 	if !peer.Peer.Info().Network.Trusted {
353: 		if reject || h.peers.len() >= h.maxPeers {
354: 			return p2p.DiscTooManyPeers
355: 		}
356: 	}
```

## eth/handler.go lines 389-432
```
389: 	// If we have any explicit peer required block hashes, request them
390: 	for number, hash := range h.requiredBlocks {
391: 		resCh := make(chan *eth.Response)
392: 
393: 		req, err := peer.RequestHeadersByNumber(number, 1, 0, false, resCh)
394: 		if err != nil {
395: 			return err
396: 		}
397: 		go func(number uint64, hash common.Hash, req *eth.Request) {
398: 			// Ensure the request gets cancelled in case of error/drop
399: 			defer req.Close()
400: 
401: 			timeout := time.NewTimer(syncChallengeTimeout)
402: 			defer timeout.Stop()
403: 
404: 			select {
405: 			case res := <-resCh:
406: 				headers := ([]*types.Header)(*res.Res.(*eth.BlockHeadersRequest))
407: 				if len(headers) == 0 {
408: 					// Required blocks are allowed to be missing if the remote
409: 					// node is not yet synced
410: 					res.Done <- nil
411: 					return
412: 				}
413: 				// Validate the header and either drop the peer or continue
414: 				if len(headers) > 1 {
415: 					res.Done <- errors.New("too many headers in required block response")
416: 					return
417: 				}
418: 				if headers[0].Number.Uint64() != number || headers[0].Hash() != hash {
419: 					peer.Log().Info("Required block mismatch, dropping peer", "number", number, "hash", headers[0].Hash(), "want", hash)
420: 					res.Done <- errors.New("required block mismatch")
421: 					return
422: 				}
423: 				peer.Log().Debug("Peer required block verified", "number", number, "hash", hash)
424: 				res.Done <- nil
425: 			case <-timeout.C:
426: 				peer.Log().Warn("Required block challenge timed out, dropping", "addr", peer.RemoteAddr(), "type", peer.Name())
427: 				h.removePeer(peer.ID())
428: 			case <-dead:
429: 				// Peer handler terminated, abort all goroutines
430: 			}
431: 		}(number, hash, req)
432: 	}
```

## eth/handler.go lines 461-467
```
461: // removePeer requests disconnection of a peer.
462: func (h *handler) removePeer(id string) {
463: 	peer := h.peers.peer(id)
464: 	if peer != nil {
465: 		peer.Peer.Disconnect(p2p.DiscUselessPeer)
466: 	}
467: }
```

## eth/handler.go lines 569-595
```
569: 	for _, tx := range txs {
570: 		var directSet map[*ethPeer]struct{}
571: 		switch {
572: 		case tx.Type() == types.BlobTxType:
573: 			blobTxs++
574: 		case tx.Size() > txMaxBroadcastSize:
575: 			largeTxs++
576: 		default:
577: 			// Get transaction sender address. Here we can ignore any error
578: 			// since we're just interested in any value.
579: 			txSender, _ := types.Sender(signer, tx)
580: 			directSet = choice.choosePeers(peers, txSender)
581: 		}
582: 
583: 		for _, peer := range peers {
584: 			if peer.KnownTransaction(tx.Hash()) {
585: 				continue
586: 			}
587: 			if _, ok := directSet[peer]; ok {
588: 				// Send direct.
589: 				txset[peer] = append(txset[peer], tx.Hash())
590: 			} else {
591: 				// Send announcement.
592: 				annos[peer] = append(annos[peer], tx.Hash())
593: 			}
594: 		}
595: 	}
```

## eth/handler.go lines 729-737
```
729: // shouldSend decides whether it is time to send a block range update. We don't want to
730: // send these updates constantly, so they will usually only be sent every 32 blocks.
731: // However, there is a special case: if the range would move back, i.e. due to SetHead, we
732: // want to send it immediately.
733: func (st *blockRangeState) shouldSend() bool {
734: 	next := st.next.Load()
735: 	return next.LatestBlock < st.prev.LatestBlock ||
736: 		next.LatestBlock-st.prev.LatestBlock >= 32
737: }
```

## eth/handler.go lines 781-806
```
781: // choosePeers selects the peers that will receive a direct transaction broadcast message.
782: // Note the return value will only stay valid until the next call to choosePeers.
783: func (bc *broadcastChoice) choosePeers(peers []*ethPeer, txSender common.Address) map[*ethPeer]struct{} {
784: 	// Compute randomized scores.
785: 	bc.tmp = slices.Grow(bc.tmp[:0], len(peers))[:len(peers)]
786: 	hash := siphash.New(bc.key[:])
787: 	for i, peer := range peers {
788: 		hash.Reset()
789: 		hash.Write(bc.self[:])
790: 		hash.Write(peer.Peer.Peer.ID().Bytes())
791: 		hash.Write(txSender[:])
792: 		bc.tmp[i] = broadcastPeer{peer, hash.Sum64()}
793: 	}
794: 
795: 	// Sort by score.
796: 	slices.SortFunc(bc.tmp, func(a, b broadcastPeer) int {
797: 		return cmp.Compare(a.score, b.score)
798: 	})
799: 
800: 	// Take top n.
801: 	clear(bc.buffer)
802: 	n := int(math.Ceil(math.Sqrt(float64(len(bc.tmp)))))
803: 	for i := range n {
804: 		bc.buffer[bc.tmp[i].p] = struct{}{}
805: 	}
806: 	return bc.buffer
```

## eth/handler_eth.go lines 53-160
```
53: // AcceptTxs retrieves whether transaction processing is enabled on the node
54: // or if inbound transactions should simply be dropped.
55: func (h *ethHandler) AcceptTxs() bool {
56: 	return h.synced.Load()
57: }
58: 
59: // Handle is invoked from a peer's message handler when it receives a new remote
60: // message that the handler couldn't consume and serve itself.
61: func (h *ethHandler) Handle(peer *eth.Peer, packet eth.Packet) error {
62: 	// Consume any broadcasts and announces, forwarding the rest to the downloader
63: 	switch packet := packet.(type) {
64: 	case *eth.NewPooledTransactionHashesPacket72:
65: 		hashes, err := h.txFetcher.Notify(peer.ID(), peer.Version(), packet.Types, packet.Sizes, packet.Hashes)
66: 		if err != nil {
67: 			return err
68: 		}
69: 		if len(hashes) != 0 {
70: 			return h.blobFetcher.Notify(peer.ID(), hashes, packet.Mask)
71: 		}
72: 		return nil
73: 
74: 	case *eth.NewPooledTransactionHashesPacket71:
75: 		_, err := h.txFetcher.Notify(peer.ID(), peer.Version(), packet.Types, packet.Sizes, packet.Hashes)
76: 		return err
77: 
78: 	case *eth.TransactionsPacket:
79: 		txs, err := packet.Items()
80: 		if err != nil {
81: 			return fmt.Errorf("Transactions: %v", err)
82: 		}
83: 		if err := handleTransactions(peer, txs, true); err != nil {
84: 			return fmt.Errorf("Transactions: %v", err)
85: 		}
86: 		return h.txFetcher.Enqueue(peer.ID(), peer.Version(), txs, false)
87: 
88: 	case *eth.PooledTransactionsPacket:
89: 		txs, err := packet.List.Items()
90: 		if err != nil {
91: 			return fmt.Errorf("PooledTransactions: %v", err)
92: 		}
93: 		if err := handleTransactions(peer, txs, false); err != nil {
94: 			return fmt.Errorf("PooledTransactions: %v", err)
95: 		}
96: 		return h.txFetcher.Enqueue(peer.ID(), peer.Version(), txs, true)
97: 
98: 	case *eth.CellsResponse:
99: 		outer, err := packet.Cells.Items()
100: 		if err != nil {
101: 			return fmt.Errorf("Cells: %v", err)
102: 		}
103: 		cells := make([][]kzg4844.Cell, len(outer))
104: 		for i := range outer {
105: 			if outer[i].Len() > params.BlobTxMaxBlobs*kzg4844.CellsPerBlob {
106: 				return fmt.Errorf("Cells: cells per tx exceeded the possible maximum")
107: 			}
108: 			if cells[i], err = outer[i].Items(); err != nil {
109: 				return fmt.Errorf("Cells: %v", err)
110: 			}
111: 		}
112: 		return h.blobFetcher.Enqueue(peer.ID(), packet.Hashes, cells, packet.Mask)
113: 
114: 	default:
115: 		return fmt.Errorf("unexpected eth packet type: %T", packet)
116: 	}
117: }
118: 
119: // handleTransactions marks all given transactions as known to the peer
120: // and performs basic validations.
121: func handleTransactions(peer *eth.Peer, list []*types.Transaction, directBroadcast bool) error {
122: 	seen := make(map[common.Hash]struct{}, len(list))
123: 	for _, tx := range list {
124: 		if tx.Type() == types.BlobTxType {
125: 			if directBroadcast {
126: 				return errors.New("disallowed broadcast blob transaction")
127: 			} else {
128: 				// If we receive any blob transactions missing sidecars, or with
129: 				// sidecars that don't correspond to the versioned hashes reported
130: 				// in the header, disconnect from the sending peer.
131: 				if tx.BlobTxSidecar() == nil {
132: 					return errors.New("received sidecar-less blob transaction")
133: 				}
134: 				if err := tx.BlobTxSidecar().ValidateBlobCommitmentHashes(tx.BlobHashes()); err != nil {
135: 					return err
136: 				}
137: 				// eth72 delivers blob transactions without the blob payload,
138: 				// earlier versions with all blobs.
139: 				if blobs := len(tx.BlobTxSidecar().Blobs); peer.Version() >= eth.ETH72 {
140: 					if blobs != 0 {
141: 						return errors.New("received blob transaction with blob payload on eth72")
142: 					}
143: 				} else if blobs != len(tx.BlobHashes()) {
144: 					return errors.New("incorrect number of blobs (len(blobs) != len(vhashes))")
145: 				}
146: 			}
147: 		}
148: 
149: 		// Check for duplicates.
150: 		hash := tx.Hash()
151: 		if _, exists := seen[hash]; exists {
152: 			return fmt.Errorf("multiple copies of the same hash %v", hash)
153: 		}
154: 		seen[hash] = struct{}{}
155: 
156: 		// Mark as known.
157: 		peer.MarkTransaction(hash)
158: 	}
159: 	return nil
160: }
```

## eth/fetcher/tx_fetcher.go lines 40-89
```
40: const (
41: 	// maxTxAnnounces is the maximum number of unique transactions a peer
42: 	// can announce in a short time.
43: 	maxTxAnnounces = 4096
44: 
45: 	// maxTxRetrievals is the maximum number of transactions that can be fetched
46: 	// in one request. The rationale for picking 256 is to have a reasonabe lower
47: 	// bound for the transferred data (don't waste RTTs, transfer more meaningful
48: 	// batch sizes), but also have an upper bound on the sequentiality to allow
49: 	// using our entire peerset for deliveries.
50: 	//
51: 	// This number also acts as a failsafe against malicious announces which might
52: 	// cause us to request more data than we'd expect.
53: 	maxTxRetrievals = 256
54: 
55: 	// maxTxRetrievalSize is the max number of bytes that delivered transactions
56: 	// should weigh according to the announcements. The 128KB was chosen to limit
57: 	// retrieving a maximum of one blob transaction at a time to minimize hogging
58: 	// a connection between two peers.
59: 	maxTxRetrievalSize = 128 * 1024
60: 
61: 	// maxTxUnderpricedSetSize is the size of the underpriced transaction set that
62: 	// is used to track recent transactions that have been dropped so we don't
63: 	// re-request them.
64: 	maxTxUnderpricedSetSize = 32768
65: 
66: 	// maxTxUnderpricedTimeout is the max time a transaction should be stuck in the underpriced set.
67: 	maxTxUnderpricedTimeout = 5 * time.Minute
68: 
69: 	// txArriveTimeout is the time allowance before an announced transaction is
70: 	// explicitly requested.
71: 	txArriveTimeout = 500 * time.Millisecond
72: 
73: 	// txGatherSlack is the interval used to collate almost-expired announces
74: 	// with network fetches.
75: 	txGatherSlack = 100 * time.Millisecond
76: 
77: 	// addTxsBatchSize it the max number of transactions to add in a single batch from a peer.
78: 	addTxsBatchSize = 128
79: 
80: 	// txOnChainCacheLimit is number of on-chain transactions to keep in a cache to avoid
81: 	// re-fetching them soon after they are mined.
82: 	// Approx 1MB for 30 minutes of transactions at 18 tps
83: 	txOnChainCacheLimit = 32768
84: )
85: 
86: var (
87: 	// txFetchTimeout is the maximum allotted time to return an explicitly
88: 	// requested transaction.
89: 	txFetchTimeout = 5 * time.Second
```

## eth/fetcher/tx_fetcher.go lines 287-320
```
287: 	for i, hash := range hashes {
288: 		err := f.validateMeta(hash, kinds[i])
289: 		if errors.Is(err, txpool.ErrAlreadyKnown) {
290: 			if kinds[i] == types.BlobTxType {
291: 				blobFetchHashes = append(blobFetchHashes, hash)
292: 			}
293: 			duplicate++
294: 			continue
295: 		}
296: 		if err != nil {
297: 			continue
298: 		}
299: 
300: 		// check on chain as well (no need to check limbo separately, as chain checks limbo too)
301: 		if _, exist := f.txOnChainCache.Get(hash); exist {
302: 			onchain++
303: 			continue
304: 		}
305: 
306: 		if f.isKnownUnderpriced(hash) {
307: 			underpriced++
308: 			continue
309: 		}
310: 
311: 		unknownHashes = append(unknownHashes, hash)
312: 		if kinds[i] == types.BlobTxType {
313: 			blobFetchHashes = append(blobFetchHashes, hash)
314: 		}
315: 
316: 		// Transaction metadata has been available since eth68, and all
317: 		// legacy eth protocols (prior to eth68) have been deprecated.
318: 		// Therefore, metadata is always expected in the announcement.
319: 		unknownMetas = append(unknownMetas, txMetadata{kind: kinds[i], size: sizes[i], version: version})
320: 	}
```

## eth/fetcher/tx_fetcher.go lines 420-480
```
420: 		for j, err := range errs {
421: 			if err == nil {
422: 				accepted = append(accepted, batch[j].Hash())
423: 			}
424: 			if errors.Is(err, txpool.ErrKZGVerificationError) || errors.Is(err, txpool.ErrSidecarFormatError) {
425: 				// KZG verification failed, terminate transaction processing immediately.
426: 				// Since KZG verification is computationally expensive, this acts as a
427: 				// defensive measure against potential DoS attacks.
428: 				violation = err
429: 			}
430: 			added = append(added, batch[j].Hash())
431: 			size := uint32(batch[j].Size())
432: 			meta := txDeliveryMeta{
433: 				kind:            batch[j].Type(),
434: 				size:            size,
435: 				sizeWithoutBlob: size,
436: 			}
437: 			if sc := batch[j].BlobTxSidecar(); sc != nil {
438: 				if version >= eth.ETH72 {
439: 					// tx should be delivered without blobs
440: 					meta.size += blobPayloadSize(len(sc.Commitments))
441: 				} else {
442: 					meta.sizeWithoutBlob -= blobPayloadSize(len(sc.Commitments))
443: 				}
444: 			}
445: 			metas = append(metas, meta)
446: 			// Terminate the transaction processing if violation is encountered. All
447: 			// the remaining transactions in response will be silently discarded.
448: 			if violation != nil {
449: 				break
450: 			}
451: 		}
452: 		otherreject, nocapacity := f.handleAddErrors(hashes, errs, metrics)
453: 
454: 		// Notify the tracker which txs from this peer were accepted.
455: 		if f.onAccepted != nil && len(accepted) > 0 {
456: 			f.onAccepted(peer, accepted)
457: 		}
458: 		// If more than 25% of the batch was refused, sleep a bit to throttle
459: 		// the peer. Capacity refusals count towards this (the backpressure is
460: 		// intended) but are reported separately.
461: 		if refused := otherreject + nocapacity; refused > int64((len(hashes)+3)/4) {
462: 			if nocapacity > otherreject {
463: 				log.Debug("Peer delivering transactions faster than there is room for", "refused", nocapacity)
464: 			} else {
465: 				log.Debug("Peer delivering stale or invalid transactions", "rejected", otherreject)
466: 			}
467: 			time.Sleep(200 * time.Millisecond)
468: 		}
469: 		// If we encountered a protocol violation, disconnect this peer.
470: 		if violation != nil {
471: 			break
472: 		}
473: 	}
474: 	select {
475: 	case f.cleanup <- &txDelivery{origin: peer, hashes: added, metas: metas, direct: direct, violation: violation}:
476: 		return nil
477: 	case <-f.quit:
478: 		return errTerminated
479: 	}
480: }
```

## eth/fetcher/tx_fetcher.go lines 482-511
```
482: func (f *TxFetcher) handleAddErrors(txs []common.Hash, errs []error, metrics deliveryMetrics) (otherreject, nocapacity int64) {
483: 	var (
484: 		duplicate   int64
485: 		underpriced int64
486: 	)
487: 	for i, err := range errs {
488: 		// Track a few interesting failure types
489: 		switch {
490: 		case err == nil: // Noop, but need to handle to not count these
491: 
492: 		case errors.Is(err, txpool.ErrAlreadyKnown):
493: 			duplicate++
494: 
495: 		// Track the transaction hash if the price is too low for us.
496: 		// Avoid re-request this transaction when we receive another
497: 		// announcement.
498: 		case errors.Is(err, txpool.ErrUnderpriced) || errors.Is(err, txpool.ErrReplaceUnderpriced) || errors.Is(err, txpool.ErrTxGasPriceTooLow):
499: 			f.underpriced.Add(txs[i], f.realTime())
500: 			underpriced++
501: 
502: 		// Refused for lack of room, not for anything wrong with the tx. It is
503: 		// not added to the underpriced set, so it can be fetched again when
504: 		// announced again.
505: 		case errors.Is(err, txpool.ErrOutOfCapacity):
506: 			nocapacity++
507: 
508: 		default:
509: 			otherreject++
510: 		}
511: 	}
```

## eth/fetcher/tx_fetcher.go lines 575-594
```
575: 			// Drop part of the new announcements if there are too many accumulated.
576: 			// Note, we could but do not filter already known transactions here as
577: 			// the probability of something arriving between this call and the pre-
578: 			// filter outside is essentially zero.
579: 			used := len(f.waitslots[ann.origin]) + len(f.announces[ann.origin])
580: 			if used >= maxTxAnnounces {
581: 				// This can happen if a set of transactions are requested but not
582: 				// all fulfilled, so the remainder are rescheduled without the cap
583: 				// check. Should be fine as the limit is in the thousands and the
584: 				// request size in the hundreds.
585: 				txAnnounceDOSMeter.Mark(int64(len(ann.hashes)))
586: 				break
587: 			}
588: 			want := used + len(ann.hashes)
589: 			if want > maxTxAnnounces {
590: 				txAnnounceDOSMeter.Mark(int64(want - maxTxAnnounces))
591: 
592: 				ann.hashes = ann.hashes[:maxTxAnnounces-used]
593: 				ann.metas = ann.metas[:maxTxAnnounces-used]
594: 			}
```

## eth/fetcher/tx_fetcher.go lines 653-690
```
653: 				// If the transaction is already known to the fetcher, but not
654: 				// yet downloading, add the peer as an alternate origin in the
655: 				// waiting list.
656: 				if f.waitlist[hash] != nil {
657: 					// Ignore double announcements from the same peer. This is
658: 					// especially important if metadata is also passed along to
659: 					// prevent malicious peers flip-flopping good/bad values.
660: 					if _, ok := f.waitlist[hash][ann.origin]; ok {
661: 						continue
662: 					}
663: 					f.waitlist[hash][ann.origin] = struct{}{}
664: 
665: 					if waitslots := f.waitslots[ann.origin]; waitslots != nil {
666: 						waitslots[hash] = &txMetadataWithSeq{
667: 							txMetadata: ann.metas[i],
668: 							seq:        nextSeq(),
669: 						}
670: 					} else {
671: 						f.waitslots[ann.origin] = map[common.Hash]*txMetadataWithSeq{
672: 							hash: {
673: 								txMetadata: ann.metas[i],
674: 								seq:        nextSeq(),
675: 							},
676: 						}
677: 					}
678: 					continue
679: 				}
680: 				// Transaction unknown to the fetcher, insert it into the waiting list
681: 				f.waitlist[hash] = map[string]struct{}{ann.origin: {}}
682: 
683: 				// Assign the current timestamp as the wait time, but for blob transactions,
684: 				// skip the wait time since they are only announced.
685: 				if ann.metas[i].kind != types.BlobTxType {
686: 					f.waittime[hash] = f.clock.Now()
687: 				} else {
688: 					hasBlob = true
689: 					f.waittime[hash] = f.clock.Now() - mclock.AbsTime(txArriveTimeout)
690: 				}
```

## eth/fetcher/tx_fetcher.go lines 751-790
```
751: 		case <-timeoutTrigger:
752: 			// Clean up any expired retrievals and avoid re-requesting them from the
753: 			// same peer (either overloaded or malicious, useless in both cases). We
754: 			// could also penalize (Drop), but there's nothing to gain, and if could
755: 			// possibly further increase the load on it.
756: 			for peer, req := range f.requests {
757: 				if time.Duration(f.clock.Now()-req.time)+txGatherSlack > txFetchTimeout {
758: 					txRequestTimeoutMeter.Mark(int64(len(req.hashes)))
759: 
760: 					// Reschedule all the not-yet-delivered fetches to alternate peers
761: 					for _, hash := range req.hashes {
762: 						// Skip rescheduling hashes already delivered by someone else
763: 						if req.stolen != nil {
764: 							if _, ok := req.stolen[hash]; ok {
765: 								continue
766: 							}
767: 						}
768: 						// Move the delivery back from fetching to queued
769: 						if _, ok := f.announced[hash]; ok {
770: 							panic("announced tracker already contains alternate item")
771: 						}
772: 						if f.alternates[hash] != nil { // nil if tx was broadcast during fetch
773: 							f.announced[hash] = f.alternates[hash]
774: 						}
775: 						delete(f.announced[hash], peer)
776: 						if len(f.announced[hash]) == 0 {
777: 							delete(f.announced, hash)
778: 						}
779: 						delete(f.announces[peer], hash)
780: 						delete(f.alternates, hash)
781: 						delete(f.fetching, hash)
782: 					}
783: 					if len(f.announces[peer]) == 0 {
784: 						delete(f.announces, peer)
785: 					}
786: 					// Keep track of the request as dangling, but never expire
787: 					f.requests[peer].hashes = nil
788: 					txFetcherSlowPeers.Inc(1)
789: 				}
790: 			}
```

## eth/fetcher/tx_fetcher.go lines 798-850
```
798: 		case delivery := <-f.cleanup:
799: 			// Independent if the delivery was direct or broadcast, remove all
800: 			// traces of the hash from internal trackers. That said, compare any
801: 			// advertised metadata with the real ones and drop bad peers.
802: 			for i, hash := range delivery.hashes {
803: 				if _, ok := f.waitlist[hash]; ok {
804: 					for peer, txset := range f.waitslots {
805: 						if meta := txset[hash]; meta != nil {
806: 							if delivery.metas[i].kind != meta.kind {
807: 								log.Warn("Announced transaction type mismatch", "peer", peer, "tx", hash, "type", delivery.metas[i].kind, "ann", meta.kind)
808: 								f.dropPeer(peer)
809: 							} else if size := delivery.metas[i].sizeForVersion(meta.version); size != meta.size {
810: 								if math.Abs(float64(size)-float64(meta.size)) > 8 {
811: 									log.Warn("Announced transaction size mismatch", "peer", peer, "tx", hash, "size", size, "ann", meta.size)
812: 
813: 									// Announcing a size that disagrees with the transaction served is a
814: 									// protocol violation, so the peer is dropped. Due to the RLP vs consensus
815: 									// format messyness, a few bytes of wiggle-room are tolerated: a difference
816: 									// of 8 bytes or less is neither warned about nor dropped for, which is why
817: 									// this branch is guarded above.
818: 									//
819: 									// TODO(karalabe): Get rid of this relaxation when clients are proven stable.
820: 									f.dropPeer(peer)
821: 								}
822: 							}
823: 						}
824: 						delete(txset, hash)
825: 						if len(txset) == 0 {
826: 							delete(f.waitslots, peer)
827: 						}
828: 					}
829: 					delete(f.waitlist, hash)
830: 					delete(f.waittime, hash)
831: 				} else {
832: 					for peer, txset := range f.announces {
833: 						if meta := txset[hash]; meta != nil {
834: 							if delivery.metas[i].kind != meta.kind {
835: 								log.Warn("Announced transaction type mismatch", "peer", peer, "tx", hash, "type", delivery.metas[i].kind, "ann", meta.kind)
836: 								f.dropPeer(peer)
837: 							} else if size := delivery.metas[i].sizeForVersion(meta.version); size != meta.size {
838: 								if math.Abs(float64(size)-float64(meta.size)) > 8 {
839: 									log.Warn("Announced transaction size mismatch", "peer", peer, "tx", hash, "size", size, "ann", meta.size)
840: 
841: 									// Announcing a size that disagrees with the transaction served is a
842: 									// protocol violation, so the peer is dropped. Due to the RLP vs consensus
843: 									// format messyness, a few bytes of wiggle-room are tolerated: a difference
844: 									// of 8 bytes or less is neither warned about nor dropped for, which is why
845: 									// this branch is guarded above.
846: 									//
847: 									// TODO(karalabe): Get rid of this relaxation when clients are proven stable.
848: 									f.dropPeer(peer)
849: 								}
850: 							}
```

## eth/fetcher/tx_fetcher.go lines 933-937
```
933: 			// If we encountered a protocol violation, disconnect the peer
934: 			if delivery.violation != nil {
935: 				log.Warn("Disconnect peer for protocol violation", "peer", delivery.origin, "error", delivery.violation)
936: 				f.dropPeer(delivery.origin)
937: 			}
```

## eth/fetcher/blob_fetcher.go lines 43-62
```
43: var blobFetchTimeout = 5 * time.Second
44: var blobAvailabilityTimeout = 2 * time.Second
45: 
46: // DefaultFetchProbability is the default probability of fetching the full blob
47: // payload for the sparse blobpool.
48: const DefaultFetchProbability = 15
49: 
50: const (
51: 	availabilityThreshold = 2
52: 	maxPayloadRetrievals  = 128
53: 	maxPayloadAnnounces   = 4096
54: 
55: 	// maxCellRequests caps the burst of cell requests we can issue at once
56: 	// to a single peer. Worst case 256 * 6 = 1536 cells (~3 MB)
57: 	maxCellRequests = 256
58: 	// refillInterval is the gap between token refill. Combined with
59: 	// maxCellRequests and 2-minute buffer timeout, a peer's worst case
60: 	// buffered cells is about 16 MB
61: 	refillInterval = time.Second / 9
62: )
```

## core/txpool/blobpool/buffer.go lines 45-63
```
45: 	blobBufferExtendedCounter   = metrics.NewRegisteredCounter("blobpool/buffer/extended", nil)
46: 	blobBufferExtendFailCounter = metrics.NewRegisteredCounter("blobpool/buffer/extendfail", nil)
47: )
48: 
49: const (
50: 	bufferLifetime = 2 * time.Minute
51: 
52: 	// maxBufferedBytes caps the total bytes of transactions and cells held in
53: 	// the buffer. Cells are the larger part: a blobless eth/72 transaction is
54: 	// ~37KB at the maximum blob count, while its cells range from ~98KB (one
55: 	// node's custody) to ~786KB (full payload).
56: 	maxBufferedBytes = 128 * 1024 * 1024
57: 
58: 	// maxBufferedPeerBytes caps the bytes a single peer can hold in the buffer,
59: 	// so a peer whose deliveries never complete stalls on its own allowance
60: 	// instead of evicting everyone else. It matches the blob fetcher's per-peer
61: 	// request budget, so a peer serving cells as fast as requested fits in it.
62: 	maxBufferedPeerBytes = 16 * 1024 * 1024
63: )
```

## core/txpool/blobpool/blobpool.go lines 66-112
```
66: 	// txMaxSize is the maximum size a single transaction can have, including the
67: 	// blobs. Since blob transactions are pulled instead of pushed, and only a
68: 	// small metadata is kept in ram, the rest is on disk, there is no critical
69: 	// limit that should be enforced. Still, capping it to some sane limit can
70: 	// never hurt, which is aligned with maxBlobsPerTx constraint enforced internally.
71: 	txMaxSize = 1024 * 1024
72: 
73: 	// maxBlobsPerTx is the maximum number of blobs that a single transaction can
74: 	// carry. We choose a smaller limit than the protocol-permitted MaxBlobsPerBlock
75: 	// in order to ensure network and txpool stability.
76: 	// Note: if you increase this, validation will fail on txMaxSize.
77: 	maxBlobsPerTx = params.BlobTxMaxBlobs
78: 
79: 	// maxTxsPerAccount is the maximum number of blob transactions admitted from
80: 	// a single account. The limit is enforced to minimize the DoS potential of
81: 	// a private tx cancelling publicly propagated blobs.
82: 	//
83: 	// Note, transactions resurrected by a reorg are also subject to this limit,
84: 	// so pushing it down too aggressively might make resurrections non-functional.
85: 	maxTxsPerAccount = 16
86: 
87: 	// getRLPCacheSize is the byte budget of the cache of encoded
88: 	// GetPooledTransactions responses. It bounds the memory spent on serving
89: 	// the same blob transactions to multiple (legacy) peers.
90: 	getRLPCacheSize = 16 * 1024 * 1024
91: 
92: 	// pendingTransactionStore is the subfolder containing the currently queued
93: 	// blob transactions.
94: 	pendingTransactionStore = "queue"
95: 
96: 	// limboedTransactionStore is the subfolder containing the currently included
97: 	// but not yet finalized transaction blobs.
98: 	limboedTransactionStore = "limbo"
99: 
100: 	// storeVersion is the current slotter layout used for the billy.Database
101: 	// store.
102: 	storeVersion = 1
103: 
104: 	// gappedLifetime is the approximate duration for which nonce-gapped transactions
105: 	// are kept before being dropped. Since gapped is only a reorder buffer and it
106: 	// is expected that the original transactions were inserted in the mempool in
107: 	// nonce order, the duration is kept short to avoid DoS vectors.
108: 	gappedLifetime = 1 * time.Minute
109: 
110: 	// maxGappedTxs is the maximum number of gapped transactions kept overall.
111: 	// This is a safety limit to avoid DoS vectors.
112: 	maxGapped = 128
```

## core/txpool/legacypool/legacypool.go lines 45-57
```
45: const (
46: 	// txSlotSize is used to calculate how many data slots a single transaction
47: 	// takes up based on its size. The slots are used as DoS protection, ensuring
48: 	// that validating a new transaction remains a constant operation (in reality
49: 	// O(maxslots), where max slots are 4 currently).
50: 	txSlotSize = 32 * 1024
51: 
52: 	// txMaxSize is the maximum size a single transaction can have. This field has
53: 	// non-trivial consequences: larger transactions are significantly harder and
54: 	// more expensive to propagate; larger transactions also take more resources
55: 	// to validate whether they fit into the pool or not.
56: 	txMaxSize = 4 * txSlotSize // 128KB
57: )
```

## eth/dropper.go lines 1-60
```
1: // Copyright 2025 The go-ethereum Authors
2: // This file is part of the go-ethereum library.
3: //
4: // The go-ethereum library is free software: you can redistribute it and/or modify
5: // it under the terms of the GNU Lesser General Public License as published by
6: // the Free Software Foundation, either version 3 of the License, or
7: // (at your option) any later version.
8: //
9: // The go-ethereum library is distributed in the hope that it will be useful,
10: // but WITHOUT ANY WARRANTY; without even the implied warranty of
11: // MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
12: // GNU Lesser General Public License for more details.
13: //
14: // You should have received a copy of the GNU Lesser General Public License
15: // along with the go-ethereum library. If not, see <http://www.gnu.org/licenses/>.
16: 
17: package eth
18: 
19: import (
20: 	"cmp"
21: 	mrand "math/rand"
22: 	"slices"
23: 	"sync"
24: 	"time"
25: 
26: 	"github.com/ethereum/go-ethereum/common"
27: 	"github.com/ethereum/go-ethereum/common/mclock"
28: 	"github.com/ethereum/go-ethereum/eth/txtracker"
29: 	"github.com/ethereum/go-ethereum/log"
30: 	"github.com/ethereum/go-ethereum/metrics"
31: 	"github.com/ethereum/go-ethereum/p2p"
32: )
33: 
34: const (
35: 	// Interval between peer drop events (uniform between min and max)
36: 	peerDropIntervalMin = 3 * time.Minute
37: 	// Interval between peer drop events (uniform between min and max)
38: 	peerDropIntervalMax = 7 * time.Minute
39: 	// Avoid dropping peers for some time after connection
40: 	doNotDropBefore = 10 * time.Minute
41: 	// How close to max should we initiate the drop timer. O should be fine,
42: 	// dropping when no more peers can be added. Larger numbers result in more
43: 	// aggressive drop behavior.
44: 	peerDropThreshold = 0
45: 	// Fraction of inbound/dialed peers to protect based on inclusion stats.
46: 	// The top inclusionProtectionFrac of each category (by score) are
47: 	// shielded from random dropping. 0.1 = top 10%.
48: 	inclusionProtectionFrac = 0.1
49: )
50: 
51: var (
52: 	// droppedInbound is the number of inbound peers dropped
53: 	droppedInbound = metrics.NewRegisteredMeter("eth/dropper/inbound", nil)
54: 	// droppedOutbound is the number of outbound peers dropped
55: 	droppedOutbound = metrics.NewRegisteredMeter("eth/dropper/outbound", nil)
56: 	// dropSkipped counts times a drop was attempted but no peer was dropped,
57: 	// for any reason (pool has headroom, all candidates trusted/static/young,
58: 	// or protected by inclusion stats).
59: 	dropSkipped = metrics.NewRegisteredMeter("eth/dropper/skipped", nil)
60: )
```

## eth/downloader/downloader.go lines 42-52
```
42: 
43: var (
44: 	MaxBlockFetch   = 128 // Number of blocks to be fetched per retrieval request
45: 	MaxHeaderFetch  = 192 // Number of block headers to be fetched per retrieval request
46: 	MaxReceiptFetch = 256 // Number of transaction receipts to allow fetching per request
47: 	MaxBALFetch     = 128 // Number of block access lists to allow fetching per request
48: 
49: 	maxQueuedHeaders           = 32 * 1024                        // [eth/62] Maximum number of headers to queue for import (DOS protection)
50: 	maxHeadersProcess          = 2048                             // Number of header download results to import at once into the chain
51: 	maxResultsProcess          = 2048                             // Number of content download results to import at once into the chain
52: 	fullMaxForkAncestry uint64 = params.FullImmutabilityThreshold // Maximum chain reorganisation (locally redeclared so tests can reduce it)
```

## eth/downloader/fetchers_concurrent.go lines 30-36
```
30: // timeoutGracePeriod is the amount of time to allow for a peer to deliver a
31: // response to a locally already timed out request. Timeouts are not penalized
32: // as a peer might be temporarily overloaded, however, they still must reply
33: // to each request. Failing to do so is considered a protocol violation.
34: var timeoutGracePeriod = 2 * time.Minute
35: 
36: // headStallFactor is the multiplier applied to the target round trip time to
```

## eth/downloader/fetchers_concurrent.go lines 210-219
```
210: 
211: 				if stale != nil {
212: 					if waited := time.Since(stale.Sent); waited > timeoutGracePeriod {
213: 						// Request has been in flight longer than the grace period
214: 						// permitted it, consider the peer malicious attempting to
215: 						// stall the sync.
216: 						peer.log.Warn("Peer stalling, dropping", "waited", common.PrettyDuration(waited))
217: 						d.dropPeer(peer.id)
218: 					}
219: 				}
```

## eth/downloader/skeleton.go lines 836-862
```
836: 	ttl := s.peers.rates.TargetTimeout()
837: 
838: 	timeoutTimer := time.NewTimer(ttl)
839: 	defer timeoutTimer.Stop()
840: 
841: 	select {
842: 	case <-req.cancel:
843: 		peer.log.Debug("Header request cancelled")
844: 		s.scheduleRevertRequest(req)
845: 
846: 	case <-timeoutTimer.C:
847: 		// Header retrieval timed out, update the metrics
848: 		peer.log.Warn("Header request timed out, dropping peer", "elapsed", ttl)
849: 		headerTimeoutMeter.Mark(1)
850: 		s.peers.rates.Update(peer.id, eth.BlockHeadersMsg, 0, 0)
851: 		s.scheduleRevertRequest(req)
852: 
853: 		// At this point we either need to drop the offending peer, or we need a
854: 		// mechanism to allow waiting for the response and not cancel it. For now
855: 		// lets go with dropping since the header sizes are deterministic and the
856: 		// beacon sync runs exclusive (downloader is idle) so there should be no
857: 		// other load to make timeouts probable. If we notice that timeouts happen
858: 		// more often than we'd like, we can introduce a tracker for the requests
859: 		// gone stale and monitor them. However, in that case too, we need a way
860: 		// to protect against malicious peers never responding, so it would need
861: 		// a second, hard-timeout mechanism.
862: 		s.drop(peer.id)
```

## eth/downloader/skeleton.go lines 1040-1064
```
1040: 	// If there's still a gap in the head of the scratch space, abort
1041: 	if s.scratchSpace[0] == nil {
1042: 		return false, false
1043: 	}
1044: 	// Try to consume any head headers, validating the boundary conditions
1045: 	batch := s.db.NewBatch()
1046: 	for s.scratchSpace[0] != nil {
1047: 		// Next batch of headers available, cross-reference with the subchain
1048: 		// we are extending and either accept or discard
1049: 		if s.progress.Subchains[0].Next != s.scratchSpace[0].Hash() {
1050: 			// Print a log messages to track what's going on
1051: 			tail := s.progress.Subchains[0].Tail
1052: 			want := s.progress.Subchains[0].Next
1053: 			have := s.scratchSpace[0].Hash()
1054: 
1055: 			log.Warn("Invalid skeleton headers", "peer", s.scratchOwners[0], "number", tail-1, "want", want, "have", have)
1056: 
1057: 			// The peer delivered junk, or at least not the subchain we are
1058: 			// syncing to. Free up the scratch space and assignment, reassign
1059: 			// and drop the original peer.
1060: 			for i := 0; i < requestHeaders; i++ {
1061: 				s.scratchSpace[i] = nil
1062: 			}
1063: 			s.drop(s.scratchOwners[0])
1064: 			s.scratchOwners[0] = ""
```

## p2p/msgrate/msgrate.go lines 40-80
```
40: const capacityOverestimation = 1.01
41: 
42: // rttMinEstimate is the minimal round trip time to target requests for. Since
43: // every request entails a 2 way latency + bandwidth + serving database lookups,
44: // it should be generous enough to permit meaningful work to be done on top of
45: // the transmission costs.
46: const rttMinEstimate = 2 * time.Second
47: 
48: // rttMaxEstimate is the maximal round trip time to target requests for. Although
49: // the expectation is that a well connected node will never reach this, certain
50: // special connectivity ones might experience significant delays (e.g. satellite
51: // uplink with 3s RTT). This value should be low enough to forbid stalling the
52: // pipeline too long, but large enough to cover the worst of the worst links.
53: const rttMaxEstimate = 20 * time.Second
54: 
55: // rttPushdownFactor is a multiplier to attempt forcing quicker requests than
56: // what the message rate tracker estimates. The reason is that message rate
57: // tracking adapts queries to the RTT, but multiple RTT values can be perfectly
58: // valid, they just result in higher packet sizes. Since smaller packets almost
59: // always result in stabler download streams, this factor hones in on the lowest
60: // RTT from all the functional ones.
61: const rttPushdownFactor = 0.9
62: 
63: // rttMinConfidence is the minimum value the roundtrip confidence factor may drop
64: // to. Since the target timeouts are based on how confident the tracker is in the
65: // true roundtrip, it's important to not allow too huge fluctuations.
66: const rttMinConfidence = 0.1
67: 
68: // ttlScaling is the multiplier that converts the estimated roundtrip time to a
69: // timeout cap for network requests. The expectation is that peers' response time
70: // will fluctuate around the estimated roundtrip, but depending in their load at
71: // request time, it might be higher than anticipated. This scaling factor ensures
72: // that we allow remote connections some slack but at the same time do enforce a
73: // behavior similar to our median peers.
74: const ttlScaling = 3
75: 
76: // ttlLimit is the maximum timeout allowance to prevent reaching crazy numbers
77: // if some unforeseen network events happen. As much as we try to hone in on
78: // the most optimal values, it doesn't make any sense to go above a threshold,
79: // even if everything is slow and screwy.
80: const ttlLimit = time.Minute
```

## p2p/server.go lines 40-64
```
40: 	"github.com/ethereum/go-ethereum/p2p/netutil"
41: 	"github.com/ethereum/go-ethereum/p2p/quic"
42: )
43: 
44: const (
45: 	defaultDialTimeout = 15 * time.Second
46: 
47: 	// Connectivity defaults.
48: 	defaultMaxPendingPeers = 50
49: 	defaultDialRatio       = 3
50: 
51: 	// This time limits inbound connection attempts per source IP.
52: 	inboundThrottleTime = 30 * time.Second
53: 
54: 	// This is the reconnection cooldown applied to a browser peer's source IP
55: 	// after it disconnects due to an invalid message.
56: 	browserInvalidThrottleTime = 5 * time.Minute
57: 
58: 	// Maximum time allowed for reading a complete message.
59: 	// This is effectively the amount of time a connection can be idle.
60: 	frameReadTimeout = 30 * time.Second
61: 
62: 	// Maximum amount of time allowed for writing a complete message.
63: 	frameWriteTimeout = 20 * time.Second
64: )
```

## p2p/server.go lines 539-560
```
539: func (srv *Server) MaxInboundConns() int {
540: 	return srv.MaxPeers - srv.MaxDialedConns()
541: }
542: 
543: func (srv *Server) MaxDialedConns() (limit int) {
544: 	if srv.NoDial || srv.MaxPeers == 0 {
545: 		return 0
546: 	}
547: 	if srv.DialRatio == 0 {
548: 		limit = srv.MaxPeers / defaultDialRatio
549: 	} else {
550: 		limit = srv.MaxPeers / srv.DialRatio
551: 	}
552: 	if limit == 0 {
553: 		limit = 1
554: 	}
555: 	return limit
556: }
557: 
558: func (srv *Server) setupListening() error {
559: 	if srv.ListenAddr != "" {
560: 		if err := srv.setupTCP(); err != nil {
```

## p2p/server.go lines 826-848
```
826: }
827: 
828: func (srv *Server) postHandshakeChecks(peers map[enode.ID]*Peer, inboundCount, browserCount int, browserIPs map[netip.Addr]int, c *conn) error {
829: 	// Browsers are limited by a separate MaxBrowserPeers budget and do not count
830: 	// against MaxPeers or MaxInboundConns.
831: 	switch {
832: 	case c.isBrowser() && browserCount >= srv.MaxBrowserPeers:
833: 		return DiscTooManyPeers
834: 	case c.isBrowser() && srv.MaxBrowserPeersPerIP > 0 && perIPBrowserExceeded(c, browserIPs, srv.MaxBrowserPeersPerIP):
835: 		return DiscTooManyPeers
836: 	case !c.isBrowser() && !c.is(trustedConn) && len(peers)-browserCount >= srv.MaxPeers:
837: 		return DiscTooManyPeers
838: 	case !c.isBrowser() && !c.is(trustedConn) && c.is(inboundConn) && inboundCount >= srv.MaxInboundConns():
839: 		return DiscTooManyPeers
840: 	case peers[c.node.ID()] != nil:
841: 		return DiscAlreadyConnected
842: 	case c.node.ID() == srv.localnode.ID():
843: 		return DiscSelf
844: 	default:
845: 		return nil
846: 	}
847: }
848: 
```

## p2p/server.go lines 945-964
```
945: func (srv *Server) checkInboundConn(remoteIP netip.Addr) error {
946: 	if !remoteIP.IsValid() {
947: 		// This case happens for internal test connections without remote address.
948: 		return nil
949: 	}
950: 	// Reject connections that do not match NetRestrict.
951: 	if srv.NetRestrict != nil && !srv.NetRestrict.ContainsAddr(remoteIP) {
952: 		return errors.New("not in netrestrict list")
953: 	}
954: 	// Reject Internet peers that try too often.
955: 	srv.inboundLock.Lock()
956: 	defer srv.inboundLock.Unlock()
957: 	now := srv.clock.Now()
958: 	srv.inboundHistory.expire(now, nil)
959: 	if !netutil.AddrIsLAN(remoteIP) && srv.inboundHistory.contains(remoteIP.String()) {
960: 		return errors.New("too many attempts")
961: 	}
962: 	srv.inboundHistory.add(remoteIP.String(), now.Add(inboundThrottleTime))
963: 	return nil
964: }
```

## p2p/peer.go lines 40-50
```
40: 
41: const (
42: 	baseProtocolVersion    = 5
43: 	baseProtocolLength     = uint64(16)
44: 	baseProtocolMaxMsgSize = 2 * 1024
45: 
46: 	snappyProtocolVersion = 5
47: 
48: 	pingInterval = 15 * time.Second
49: )
50: 
```

## p2p/transport.go lines 38-47
```
38: const (
39: 	// total timeout for encryption handshake and protocol
40: 	// handshake in both directions.
41: 	handshakeTimeout = 5 * time.Second
42: 
43: 	// This is the timeout for sending the disconnect reason.
44: 	// This is shorter than the usual timeout because we don't want
45: 	// to wait if the connection is known to be bad anyway.
46: 	discWriteTimeout = 1 * time.Second
47: )
```

## p2p/transport.go lines 199-206
```
199: func readProtocolHandshake(rw MsgReader, hs *devp2pProtocolHandshake) error {
200: 	msg, err := rw.ReadMsg()
201: 	if err != nil {
202: 		return err
203: 	}
204: 	if msg.Size > baseProtocolMaxMsgSize {
205: 		return errors.New("message too big")
206: 	}
```

## p2p/rlpx/rlpx.go lines 140-158
```
140: 	code, data, err = rlp.SplitUint64(frame)
141: 	if err != nil {
142: 		return 0, nil, 0, fmt.Errorf("invalid message code: %v", err)
143: 	}
144: 	wireSize = len(data)
145: 
146: 	// If snappy is enabled, verify and decompress message.
147: 	if c.snappyReadBuffer != nil {
148: 		var actualSize int
149: 		actualSize, err = snappy.DecodedLen(data)
150: 		if err != nil {
151: 			return code, nil, 0, err
152: 		}
153: 		if actualSize > maxUint24 {
154: 			return code, nil, 0, errPlainMessageTooLarge
155: 		}
156: 		c.snappyReadBuffer = growslice(c.snappyReadBuffer, actualSize)
157: 		data, err = snappy.Decode(c.snappyReadBuffer, data)
158: 	}
```

## p2p/rlpx/rlpx.go lines 230-240
```
230: 
231: func (h *sessionState) writeFrame(conn io.Writer, code uint64, data []byte) error {
232: 	h.wbuf.reset()
233: 
234: 	// Write header.
235: 	fsize := rlp.IntSize(code) + len(data)
236: 	if fsize > maxUint24 {
237: 		return errPlainMessageTooLarge
238: 	}
239: 	header := h.wbuf.appendZero(16)
240: 	putUint24(uint32(fsize), header)
```

## p2p/message.go lines 54-60
```
54: func (msg Msg) Decode(val interface{}) error {
55: 	s := rlp.NewStream(msg.Payload, uint64(msg.Size))
56: 	if err := s.Decode(val); err != nil {
57: 		return newPeerError(errInvalidMsg, "(code %x) (size %d) %v", msg.Code, msg.Size, err)
58: 	}
59: 	return nil
60: }
```

## rlp/decode.go lines 40-55
```
40: 
41: var (
42: 	ErrExpectedString   = errors.New("rlp: expected String or Byte")
43: 	ErrExpectedList     = errors.New("rlp: expected List")
44: 	ErrCanonInt         = errors.New("rlp: non-canonical integer format")
45: 	ErrCanonSize        = errors.New("rlp: non-canonical size information")
46: 	ErrElemTooLarge     = errors.New("rlp: element is larger than containing list")
47: 	ErrValueTooLarge    = errors.New("rlp: value size exceeds available input length")
48: 	ErrMoreThanOneValue = errors.New("rlp: input contains more than one value")
49: 
50: 	// internal errors
51: 	errNotInList     = errors.New("rlp: call of ListEnd outside of any list")
52: 	errNotAtEOL      = errors.New("rlp: call of ListEnd not positioned at EOL")
53: 	errUintOverflow  = errors.New("rlp: uint overflow")
54: 	errNoPointer     = errors.New("rlp: interface given to Decode must be a pointer")
55: 	errDecodeIntoNil = errors.New("rlp: pointer given to Decode must not be nil")
```

## eth/protocols/snap/handler.go lines 30-56
```
30: const (
31: 	// softResponseLimit is the target maximum size of replies to data retrievals.
32: 	softResponseLimit = 2 * 1024 * 1024
33: 
34: 	// maxCodeLookups is the maximum number of bytecodes to serve. This number is
35: 	// there to limit the number of disk lookups.
36: 	maxCodeLookups = 1024
37: 
38: 	// stateLookupSlack defines the ratio by how much a state response can exceed
39: 	// the requested limit in order to try and avoid breaking up contracts into
40: 	// multiple packages and proving them.
41: 	stateLookupSlack = 0.1
42: 
43: 	// maxTrieNodeLookups is the maximum number of state trie nodes to serve. This
44: 	// number is there to limit the number of disk lookups.
45: 	maxTrieNodeLookups = 1024
46: 
47: 	// maxAccessListLookups is the maximum number of BALs to server. This number
48: 	// is there to limit the number of disk lookups.
49: 	maxAccessListLookups = 1024
50: 
51: 	// maxTrieNodeTimeSpent is the maximum time we should spend on looking up trie nodes.
52: 	// If we spend too much time, then it's a fairly high chance of timing out
53: 	// at the remote side, which means all the work is in vain.
54: 	maxTrieNodeTimeSpent = 5 * time.Second
55: )
56: 
```

## eth/protocols/snap/handlers.go lines 55-60
```
55: // It is exposed to allow external packages to test protocol behavior.
56: func ServiceGetAccountRangeQuery(chain *core.BlockChain, req *GetAccountRangePacket) ([]*AccountData, [][]byte) {
57: 	if req.Bytes > softResponseLimit {
58: 		req.Bytes = softResponseLimit
59: 	}
60: 	// Retrieve the requested state and bail out if non existent
```

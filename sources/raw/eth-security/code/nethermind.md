# Code excerpts from NethermindEth/nethermind at commit 9f7193e51602998742c2dae5bdea6dfc464cfd1e (read 2026-11-27)

## src/Nethermind/Nethermind.Network/Timeouts.cs lines 6-17
```
6: namespace Nethermind.Network
7: {
8:     public static class Timeouts
9:     {
10:         public static readonly TimeSpan Eth = Synchronization.Timeouts.Eth;
11:         public static readonly TimeSpan Cleanup = Eth * 1.5;
12:         public static readonly TimeSpan P2PPing = TimeSpan.FromSeconds(3);
13:         public static readonly TimeSpan P2PHello = TimeSpan.FromSeconds(3);
14:         public static readonly TimeSpan Eth62Status = TimeSpan.FromSeconds(3);
15:         public static readonly TimeSpan Les3Status = TimeSpan.FromSeconds(3);
16:         public static readonly TimeSpan Handshake = TimeSpan.FromSeconds(3);
17:         public static readonly TimeSpan Disconnection = TimeSpan.FromSeconds(1);
```

## src/Nethermind/Nethermind.Synchronization/Timeouts.cs lines 1-15
```
1: // SPDX-FileCopyrightText: 2022 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: using System;
5: 
6: namespace Nethermind.Synchronization
7: {
8:     public class Timeouts
9:     {
10:         public static readonly TimeSpan Eth = TimeSpan.FromSeconds(10);
11:         public static readonly TimeSpan RefreshDifficulty = TimeSpan.FromSeconds(8);
12:         public static readonly TimeSpan DefaultFetchHeaderTimeout = TimeSpan.FromSeconds(2);
13:     }
14: }
```

## src/Nethermind/Nethermind.Network/ProtocolValidator.cs lines 81-133
```
81:         protected virtual bool ValidateEthProtocol(ISession session, ProtocolInitializedEventArgs eventArgs)
82:         {
83:             SyncPeerProtocolInitializedEventArgs syncPeerArgs = (SyncPeerProtocolInitializedEventArgs)eventArgs;
84:             if (!ValidateNetworkId(session, syncPeerArgs.NetworkId))
85:                 return false;
86: 
87:             if (!ValidateGenesisHash(session, syncPeerArgs))
88:                 return false;
89: 
90:             // The negotiated version, not the one the peer put in its status - that field is unvalidated,
91:             // so gating on it would let a peer opt out of fork ID validation by claiming an older version.
92:             if (!MustValidateForkId(syncPeerArgs.Subprotocol.ProtocolVersion))
93:                 return true;
94: 
95:             if (syncPeerArgs.ForkId is null)
96:             {
97:                 return Disconnect(session, DisconnectReason.MissingForkId, CompatibilityValidationType.MissingForkId, "missing fork id");
98:             }
99: 
100:             ValidationResult validationResult = _forkInfo.ValidateForkId(syncPeerArgs.ForkId.Value, _blockTree.Head?.Header);
101:             if (validationResult != ValidationResult.Valid)
102:             {
103:                 return Disconnect(session, DisconnectReason.InvalidForkId, CompatibilityValidationType.InvalidForkId, $"{validationResult}, network id {syncPeerArgs.NetworkId} fork id {syncPeerArgs.ForkId.Value}");
104:             }
105:             return true;
106:         }
107: 
108:         protected bool ValidateGenesisHash(ISession session, SyncPeerProtocolInitializedEventArgs syncPeerArgs)
109:         {
110:             if (syncPeerArgs.GenesisHash != _blockTree.Genesis.Hash)
111:                 return Disconnect(session, DisconnectReason.InvalidGenesis, CompatibilityValidationType.DifferentGenesis, "invalid genesis",
112:                     _logger.IsTrace ? $", different genesis hash: {syncPeerArgs.GenesisHash}, our: {_blockTree.Genesis.Hash}" : "");
113:             return true;
114:         }
115: 
116:         protected bool Disconnect(ISession session, DisconnectReason reason, CompatibilityValidationType type, string details, string traceDetails = "")
117:         {
118:             if (_logger.IsTrace) _logger.Trace($"Initiating disconnect with peer: {session.RemoteNodeId:hide}, {details:hide}{traceDetails:hide}");
119:             _nodeStatsManager.ReportFailedValidation(session.Node, type);
120:             session.InitiateDisconnect(reason, details);
121:             if (session.Node.IsStatic && _logger.IsWarn) _logger.Warn($"Disconnected an invalid static node: {session.Node.Host:hide}:{session.Node.Port:hide}, reason: {reason} ({details:hide}).");
122:             return false;
123:         }
124: 
125:         protected static bool ValidateP2PVersion(byte p2PVersion) => p2PVersion is 4 or 5;
126: 
127:         protected bool ValidateNetworkId(ISession session, ulong networkId)
128:         {
129:             if (networkId != _blockTree.NetworkId)
130:                 return Disconnect(session, DisconnectReason.InvalidNetworkId, CompatibilityValidationType.NetworkId, $"invalid network id - {networkId}",
131:                     _logger.IsTrace ? $", different networkId: {BlockchainIds.GetBlockchainName(networkId)}, our networkId: {BlockchainIds.GetBlockchainName(_blockTree.NetworkId)}" : "");
132:             return true;
133:         }
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V62/Eth62ProtocolHandler.cs lines 113-135
```
113:         protected override bool HandleMessageCore(ZeroPacket message)
114:         {
115:             int size = message.Content.Length;
116: 
117:             bool CanAcceptBlockGossip()
118:             {
119:                 if (_gossipPolicy.ShouldDisconnectGossipingNodes)
120:                 {
121:                     const string postFinalized = $"NewBlock message received after FIRST_FINALIZED_BLOCK PoS block. Disconnecting Peer.";
122:                     ReportIn(postFinalized, size);
123:                     Disconnect(DisconnectReason.GossipingInPoS, postFinalized);
124:                     return false;
125:                 }
126: 
127:                 if (_gossipPolicy.ShouldDiscardBlocks)
128:                 {
129:                     const string postTransition = $"NewBlock message received after TERMINAL_TOTAL_DIFFICULTY PoS block. Ignoring Message.";
130:                     ReportIn(postTransition, size);
131:                     return false;
132:                 }
133: 
134:                 return true;
135:             }
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V62/Eth62ProtocolHandler.cs lines 204-219
```
204:         protected void ThrowIfStatusWasNotReceived(int packetType)
205:         {
206:             if (!_statusReceived && packetType != Eth62MessageCode.Status)
207:             {
208:                 throw new SubprotocolException($"No {nameof(StatusMessage)} received prior to communication with {Node:c}.");
209:             }
210:         }
211: 
212:         private bool CanGossip => _gossipPolicy.CanGossipBlocks;
213: 
214:         private void Handle(StatusMessage status)
215:         {
216:             if (_statusReceived)
217:             {
218:                 throw new SubprotocolException($"{nameof(StatusMessage)} has already been received in the past");
219:             }
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V62/Eth62ProtocolHandler.cs lines 243-263
```
243:         private protected bool TryDeserializeTransactions<T>(ZeroPacket packet, [NotNullWhen(true)] out T? message, Func<T, TransactionsMessage> getTransactions, bool pooledResponse = false)
244:             where T : P2PMessage
245:         {
246:             message = null;
247:             RlpReader ctx = new(packet.Content.Span);
248:             if (typeof(T) == typeof(V66.Messages.PooledTransactionsMessage))
249:             {
250:                 ctx = ctx.EnterSequence(out _);
251:                 ctx.DecodeLong();
252:             }
253:             int transactionCount = TransactionsMessageSerializer.ReadTransactionCount(ref ctx);
254:             InboundTransactionBudget.Reservation? reservation = _transactionBudget.TryReserve(packet.Content.Length, transactionCount);
255:             if (reservation is null)
256:             {
257:                 // Locally discarded responses cannot be judged for usefulness. As with scheduler rejection,
258:                 // resetting both sampling windows avoids false penalties but also discards unrelated evidence.
259:                 if (pooledResponse)
260:                     IgnorePooledTransactionResponse();
261:                 ReportIn("Transaction message ignored, inbound byte budget exhausted", packet.Content.Length);
262:                 return false;
263:             }
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V62/Eth62ProtocolHandler.cs lines 307-316
```
307:         protected void Handle(TransactionsMessage msg)
308:         {
309:             // EIP-4844: blob transactions are only announced, never broadcast.
310:             if (ContainsBlobTransaction(msg.Transactions.AsSpan()))
311:             {
312:                 ReturnUnsubmittedTransactions(msg.Transactions.AsSpan());
313:                 msg.Transactions.Dispose();
314:                 Disconnect(DisconnectReason.InvalidTxOrUncle, "blob transaction in a Transactions broadcast");
315:                 return;
316:             }
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V62/TxFloodController.cs lines 1-330
```
1: // SPDX-FileCopyrightText: 2025 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: using Nethermind.Core;
5: using Nethermind.Core.Collections;
6: using Nethermind.Core.Crypto;
7: using Nethermind.Logging;
8: using Nethermind.Stats.Model;
9: using Nethermind.TxPool;
10: using System;
11: using System.Buffers.Binary;
12: using System.Collections.Generic;
13: using System.Runtime.CompilerServices;
14: using System.Security.Cryptography;
15: using System.Threading;
16: 
17: namespace Nethermind.Network.P2P.Subprotocols.Eth.V62
18: {
19:     internal class TxFloodController
20:     {
21:         private const int MinimumPooledTransactionRequests = 4_096;
22:         private const int PooledTransactionRequestSampleCapacity = 128;
23:         private const int UnproductivePooledTransactionReturnPercent = 8;
24:         private const int PooledTransactionReturnConfidenceStandardDeviations = 3;
25:         private const int UnproductivePooledTransactionWindowLimit = 2;
26:         private const int MaximumPooledTransactionsPerResponse = 256;
27:         private const int RetainedCreditedFingerprintCapacity = 4_096;
28: 
29:         private readonly Eth62ProtocolHandler _protocolHandler;
30:         private readonly ITimestamper _timestamper;
31:         private readonly ILogger _logger;
32:         private readonly Random _random;
33:         private readonly byte[] _pooledTransactionFingerprintKey;
34:         private readonly TimeSpan _checkInterval = TimeSpan.FromSeconds(60);
35:         private readonly Lock _accountingLock = new();
36:         private PooledTransactionSample _currentPooledTransactionSample = new(PooledTransactionRequestSampleCapacity);
37:         private PooledTransactionSample _previousPooledTransactionSample = new(PooledTransactionRequestSampleCapacity);
38:         private DateTime _checkpoint;
39:         private long _notAcceptedSinceLastCheck;
40:         private long _deferredSinceLastCheck;
41:         private int _unproductivePooledTransactionWindows;
42:         private bool _isLegacyDowngraded;
43:         private bool _isLegacyDisconnectRequested;
44:         private bool _isInvalidTransactionDisconnectRequested;
45:         private bool _isPooledTransactionDowngraded;
46: 
47:         public TxFloodController(Eth62ProtocolHandler protocolHandler, ITimestamper timestamper, ILogger logger, Random? random = null)
48:         {
49:             _protocolHandler = protocolHandler ?? throw new ArgumentNullException(nameof(protocolHandler));
50:             _timestamper = timestamper ?? throw new ArgumentNullException(nameof(timestamper));
51:             _logger = logger;
52:             _random = random ?? Random.Shared;
53:             _pooledTransactionFingerprintKey = RandomNumberGenerator.GetBytes(32);
54:             _checkpoint = _timestamper.UtcNow;
55:         }
56: 
57:         internal bool IsDowngraded
58:         {
59:             get
60:             {
61:                 lock (_accountingLock)
62:                 {
63:                     return _isLegacyDowngraded || _isPooledTransactionDowngraded;
64:                 }
65:             }
66:         }
67: 
68:         internal long RequestedPooledTransactionHashes
69:         {
70:             get
71:             {
72:                 lock (_accountingLock)
73:                 {
74:                     return _currentPooledTransactionSample.RequestedHashes
75:                         + _previousPooledTransactionSample.RequestedHashes;
76:                 }
77:             }
78:         }
79: 
80:         public void Report(AcceptTxResult accepted)
81:         {
82:             DisconnectRequest? disconnectRequest;
83:             lock (_accountingLock)
84:             {
85:                 disconnectRequest = ResetIfElapsed();
86: 
87:                 // A peer may relay valid work within its own, higher validation headroom.
88:                 // A budget mismatch alone cannot establish abuse, so it neither throttles nor
89:                 // disconnects the peer. Rejections for hard limits still count below.
90:                 if (!accepted && accepted != AcceptTxResult.FrameTxVerifyGasTooHigh)
91:                 {
92:                     if (accepted == AcceptTxResult.Invalid)
93:                     {
94:                         if (!_isInvalidTransactionDisconnectRequested && disconnectRequest is null)
95:                         {
96:                             _isInvalidTransactionDisconnectRequested = true;
97:                             disconnectRequest = new(
98:                                 DisconnectReason.InvalidTxReceived,
99:                                 "invalid tx",
100:                                 "invalid tx received");
101:                         }
102:                     }
103:                     else if (accepted == AcceptTxResult.InvalidBlobProofs)
104:                     {
105:                         if (_logger.IsTrace) TraceDowngrading("invalid blob proofs");
106:                         _isLegacyDowngraded = true;
107:                     }
108:                     else
109:                     {
110:                         _notAcceptedSinceLastCheck++;
111:                         if (accepted == AcceptTxResult.FrameSimulationDeferred) _deferredSinceLastCheck++;
112: 
113:                         if (!_isLegacyDowngraded && _notAcceptedSinceLastCheck / _checkInterval.TotalSeconds > 10)
114:                         {
115:                             if (_logger.IsTrace) TraceDowngrading("tx flooding");
116:                             _isLegacyDowngraded = true;
117:                         }
118:                         // Load this node shed itself is throttled by the downgrade above but never disconnects:
119:                         // the subtraction is what keeps it out of the count, and the clause additionally keeps
120:                         // a deferral from being the report a disconnect is attributed to.
121:                         else if (!_isLegacyDisconnectRequested
122:                             && accepted != AcceptTxResult.FrameSimulationDeferred
123:                             && (_notAcceptedSinceLastCheck - _deferredSinceLastCheck) / _checkInterval.TotalSeconds > 100)
124:                         {
125:                             _isLegacyDisconnectRequested = true;
126:                             disconnectRequest ??= new(
127:                                 DisconnectReason.TxFlooding,
128:                                 $"tx flooding {_notAcceptedSinceLastCheck - _deferredSinceLastCheck}/{_checkInterval.TotalSeconds}",
129:                                 "tx flooding");
130:                         }
131:                     }
132:                 }
133:             }
134: 
135:             DisconnectIfRequested(disconnectRequest);
136: 
137:             [MethodImpl(MethodImplOptions.NoInlining)]
138:             void TraceDowngrading(string reason) =>
139:                 _logger.Trace($"Downgrading {_protocolHandler} due to {reason}");
140:         }
141: 
142:         public void ReportPooledTransactionRequest(ReadOnlySpan<ValueHash256> hashes)
143:         {
144:             DisconnectRequest? disconnectRequest;
145:             lock (_accountingLock)
146:             {
147:                 disconnectRequest = ResetIfElapsed();
148: 
149:                 _currentPooledTransactionSample.ReportRequest(
150:                     hashes,
151:                     _random,
152:                     _pooledTransactionFingerprintKey);
153:             }
154: 
155:             DisconnectIfRequested(disconnectRequest);
156:         }
157: 
158:         public void ReportPooledTransactionsReturned(ReadOnlySpan<Transaction> transactions)
159:         {
160:             int transactionCount = Math.Min(
161:                 transactions.Length,
162:                 MaximumPooledTransactionsPerResponse);
163:             using ArrayPoolListRef<ulong> fingerprints = new(transactionCount);
164:             for (int i = 0; i < transactionCount; i++)
165:             {
166:                 Hash256? hash = transactions[i].Hash;
167:                 if (hash is not null)
168:                 {
169:                     fingerprints.Add(GetPooledTransactionFingerprint(
170:                         hash.ValueHash256,
171:                         _pooledTransactionFingerprintKey));
172:                 }
173:             }
174: 
175:             fingerprints.AsSpan().Sort();
176: 
177:             DisconnectRequest? disconnectRequest;
178:             lock (_accountingLock)
179:             {
180:                 disconnectRequest = ResetIfElapsed();
181: 
182:                 Span<ulong> unconsumed = fingerprints.AsSpan();
183:                 int unconsumedCount = _previousPooledTransactionSample.RemoveCredited(unconsumed);
184:                 if (unconsumedCount > 0
185:                     && !_previousPooledTransactionSample.TryReportResponse(
186:                         unconsumed[..unconsumedCount]))
187:                 {
188:                     unconsumedCount = _currentPooledTransactionSample.RemoveCredited(
189:                         unconsumed[..unconsumedCount]);
190:                     if (unconsumedCount > 0)
191:                     {
192:                         _currentPooledTransactionSample.TryReportResponse(
193:                             unconsumed[..unconsumedCount]);
194:                     }
195:                 }
196:             }
197: 
198:             DisconnectIfRequested(disconnectRequest);
199:         }
200: 
201:         public void ClearPooledTransactionRequests()
202:         {
203:             lock (_accountingLock)
204:             {
205:                 _currentPooledTransactionSample.Clear();
206:                 _previousPooledTransactionSample.Clear();
207:             }
208:         }
209: 
210:         private DisconnectRequest? ResetIfElapsed()
211:         {
212:             DateTime now = _timestamper.UtcNow;
213:             if (now >= _checkpoint + _checkInterval)
214:             {
215:                 int sampled = _previousPooledTransactionSample.Count;
216:                 int useful = _previousPooledTransactionSample.Useful;
217:                 bool evaluated =
218:                     _previousPooledTransactionSample.RequestedHashes >= MinimumPooledTransactionRequests
219:                     && sampled == PooledTransactionRequestSampleCapacity;
220:                 double expectedUseful = sampled * UnproductivePooledTransactionReturnPercent / 100.0;
221:                 double standardDeviation = Math.Sqrt(
222:                     sampled
223:                     * UnproductivePooledTransactionReturnPercent
224:                     * (100 - UnproductivePooledTransactionReturnPercent))
225:                     / 100.0;
226:                 bool unproductive = evaluated
227:                     && useful < expectedUseful
228:                         - PooledTransactionReturnConfidenceStandardDeviations * standardDeviation;
229: 
230:                 _checkpoint = now;
231:                 _notAcceptedSinceLastCheck = 0;
232:                 _deferredSinceLastCheck = 0;
233:                 _isLegacyDowngraded = false;
234:                 _isLegacyDisconnectRequested = false;
235:                 _isInvalidTransactionDisconnectRequested = false;
236:                 _previousPooledTransactionSample.Clear();
237:                 (_currentPooledTransactionSample, _previousPooledTransactionSample) =
238:                     (_previousPooledTransactionSample, _currentPooledTransactionSample);
239: 
240:                 if (!evaluated)
241:                 {
242:                     return null;
243:                 }
244: 
245:                 _isPooledTransactionDowngraded = unproductive;
246: 
247:                 if (unproductive)
248:                 {
249:                     _unproductivePooledTransactionWindows++;
250:                     if (_unproductivePooledTransactionWindows >= UnproductivePooledTransactionWindowLimit)
251:                     {
252:                         return new(
253:                             DisconnectReason.TxFlooding,
254:                             $"pooled transaction flooding: returned requested transactions in {useful} of {sampled} sampled request messages",
255:                             "unproductive pooled transaction announcements");
256:                     }
257:                 }
258:                 else
259:                 {
260:                     _unproductivePooledTransactionWindows = 0;
261:                 }
262:             }
263: 
264:             return null;
265:         }
266: 
267:         public bool IsAllowed()
268:         {
269:             bool isDowngraded;
270:             DisconnectRequest? disconnectRequest;
271:             lock (_accountingLock)
272:             {
273:                 disconnectRequest = ResetIfElapsed();
274:                 isDowngraded = _isLegacyDowngraded || _isPooledTransactionDowngraded;
275:             }
276: 
277:             DisconnectIfRequested(disconnectRequest);
278:             return !(IsEnabled && isDowngraded && 10 < _random.Next(0, 99));
279:         }
280: 
281:         public bool IsEnabled { get; set; } = true;
282: 
283:         private void DisconnectIfRequested(DisconnectRequest? request)
284:         {
285:             if (request is not { } disconnect)
286:             {
287:                 return;
288:             }
289: 
290:             if (_logger.IsTrace) TraceDisconnect(disconnect.TraceReason);
291:             _protocolHandler.Disconnect(disconnect.Reason, disconnect.Details);
292: 
293:             [MethodImpl(MethodImplOptions.NoInlining)]
294:             void TraceDisconnect(string reason) =>
295:                 _logger.Trace($"Disconnecting {_protocolHandler} due to {reason}");
296:         }
297: 
298:         private readonly record struct DisconnectRequest(
299:             DisconnectReason Reason,
300:             string Details,
301:             string TraceReason);
302: 
303:         private sealed class PooledTransactionSample(int capacity)
304:         {
305:             private SampledPooledTransactionRequest?[]? _requests;
306:             private Dictionary<ulong, int>? _creditedFingerprints;
307:             private bool _releaseCreditedFingerprintsOnClear;
308:             private long _seenRequests;
309:             private long _requestSequence;
310: 
311:             public int Count { get; private set; }
312:             public int Useful { get; private set; }
313:             public long RequestedHashes { get; private set; }
314: 
315:             public void ReportRequest(
316:                 ReadOnlySpan<ValueHash256> hashes,
317:                 Random random,
318:                 byte[] fingerprintKey)
319:             {
320:                 RequestedHashes += hashes.Length;
321:                 _seenRequests++;
322:                 _requestSequence++;
323: 
324:                 int index;
325:                 if (Count < capacity)
326:                 {
327:                     index = Count++;
328:                     _requests ??= new SampledPooledTransactionRequest?[capacity];
329:                 }
330:                 else
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/InboundTransactionBudget.cs lines 1-40
```
1: // SPDX-FileCopyrightText: 2026 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: using System;
5: using System.Collections;
6: using System.Collections.Generic;
7: using System.Runtime.CompilerServices;
8: using System.Threading;
9: using Nethermind.Consensus.Scheduler;
10: using Nethermind.Core;
11: using Nethermind.Core.Collections;
12: 
13: namespace Nethermind.Network.P2P.Subprotocols.Eth;
14: 
15: /// <summary>Limits transaction input retained by decoding and background submission.</summary>
16: /// <remarks>
17: /// Charges the larger of uncompressed wire bytes and estimated transaction overhead, with a floor per message.
18: /// Peers sharing a scheduler share the global limit. A reservation follows the owned list across rescheduling.
19: /// </remarks>
20: internal sealed class InboundTransactionBudget(IBackgroundTaskScheduler scheduler)
21: {
22:     internal const int GlobalLimit = 64 * 1024 * 1024;
23:     internal const int PeerLimit = 16 * 1024 * 1024;
24:     internal const int MinimumCharge = 4096;
25:     internal const int TransactionCharge = 768;
26:     private static readonly ConditionalWeakTable<IBackgroundTaskScheduler, SharedBudget> SharedBudgets = [];
27:     private readonly SharedBudget _shared = SharedBudgets.GetValue(scheduler, static _ => new());
28:     private int _used;
29: 
30:     internal Reservation? TryReserve(int bytes, int transactionCount = 0)
31:     {
32:         ArgumentOutOfRangeException.ThrowIfNegative(bytes);
33:         ArgumentOutOfRangeException.ThrowIfNegative(transactionCount);
34:         if (transactionCount > PeerLimit / TransactionCharge) return null;
35:         int charge = Math.Max(Math.Max(bytes, transactionCount * TransactionCharge), MinimumCharge);
36:         // Reject peers at their own limit before contending on the shared counter.
37:         if (!TryCharge(ref _used, charge, PeerLimit)) return null;
38:         if (!TryCharge(ref _shared.Used, charge, GlobalLimit))
39:         {
40:             Interlocked.Add(ref _used, -charge);
```

## src/Nethermind/Nethermind.Network.Stats/Model/DisconnectReason.cs lines 1-120
```
1: // SPDX-FileCopyrightText: 2022 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: namespace Nethermind.Stats.Model;
5: 
6: /// <summary>
7: /// Nethermind level disconnect reason. This is different than `EthDisconnectReason` as its more detailed, specific
8: /// to Nethermind and does not map 1-1 with ethereum disconnect message code. Useful for metrics, debugging and
9: /// peer disconnect delays.
10: /// Don't forget to add the corresponding Eth level disconnect reason in `DisconnectReasonExtension`.
11: /// </summary>
12: public enum DisconnectReason : byte
13: {
14:     // Connection related
15:     SessionIdAlreadyExists,
16:     ConnectionClosed,
17:     OutgoingConnectionFailed,
18:     DuplicatedConnection,
19:     PeerRemoved,
20:     TooManyPeers,
21:     HardLimitTooManyPeers,
22:     SessionAlreadyExist,
23:     ReplacingSessionWithOppositeDirection,
24:     OppositeDirectionCleanup,
25:     BackgroundTaskFailure,
26:     ConnectionReset,
27:     Exception,
28: 
29:     // Non sync, non connection related disconnect
30:     SnapServerNotImplemented,
31:     IncompatibleP2PVersion,
32:     InvalidNetworkId,
33:     InvalidGenesis,
34:     MissingForkId,
35:     InvalidForkId,
36:     ProtocolInitTimeout,
37:     TxFlooding,
38:     InvalidTxReceived,
39:     NoCapabilityMatched,
40:     ClientFiltered,
41:     AppClosing,
42:     DropWorstPeer,
43:     PeerRefreshFailed,
44:     GossipingInPoS,
45: 
46:     // Sync related
47:     ForwardSyncFailed,
48:     InvalidTxOrUncle,
49:     HeaderResponseTooLong,
50:     InconsistentHeaderBatch,
51:     UnexpectedHeaderHash,
52:     HeaderBatchOnDifferentBranch,
53:     UnexpectedParentHeader,
54:     InvalidHeader,
55:     InvalidReceiptRoot,
56:     EthSyncException,
57:     InvalidBlockRangeUpdate,
58:     MessageLimitsBreached,
59: 
60:     // These are from EthDisconnectReason that does not necessarily use in Nethermind.
61:     EthDisconnectRequested,
62:     TcpSubSystemError,
63:     BreachOfProtocol,
64:     UselessPeer,
65:     AlreadyConnected,
66:     NullNodeIdentityReceived,
67:     ClientQuitting,
68:     UnexpectedIdentity,
69:     IdentitySameAsSelf,
70:     ReceiveMessageTimeout,
71:     MultipleHeaderDependencies,
72: 
73:     // Try not to use this. Instead, create a new one.
74:     Other,
75: }
76: 
77: public static class DisconnectReasonExtension
78: {
79:     public static EthDisconnectReason ToEthDisconnectReason(this DisconnectReason disconnectReason) => disconnectReason switch
80:     {
81:         DisconnectReason.TooManyPeers => EthDisconnectReason.TooManyPeers,
82:         DisconnectReason.HardLimitTooManyPeers => EthDisconnectReason.TooManyPeers,
83:         DisconnectReason.SessionAlreadyExist or DisconnectReason.ReplacingSessionWithOppositeDirection or DisconnectReason.OppositeDirectionCleanup or DisconnectReason.DuplicatedConnection or DisconnectReason.SessionIdAlreadyExists => EthDisconnectReason.AlreadyConnected,
84:         DisconnectReason.ConnectionClosed or DisconnectReason.OutgoingConnectionFailed => EthDisconnectReason.TcpSubSystemError,
85:         DisconnectReason.IncompatibleP2PVersion => EthDisconnectReason.IncompatibleP2PVersion,
86:         // Chain-identity mismatches are protocol breaches so that even static nodes are disconnected from a wrong network.
87:         DisconnectReason.InvalidNetworkId or DisconnectReason.InvalidGenesis or DisconnectReason.MissingForkId or DisconnectReason.InvalidForkId => EthDisconnectReason.BreachOfProtocol,
88:         DisconnectReason.ClientFiltered => EthDisconnectReason.DisconnectRequested,
89:         DisconnectReason.ProtocolInitTimeout => EthDisconnectReason.ReceiveMessageTimeout,
90:         DisconnectReason.SnapServerNotImplemented or DisconnectReason.TxFlooding or DisconnectReason.NoCapabilityMatched => EthDisconnectReason.UselessPeer,
91:         DisconnectReason.DropWorstPeer => EthDisconnectReason.TooManyPeers,
92:         DisconnectReason.PeerRemoved or DisconnectReason.PeerRefreshFailed => EthDisconnectReason.DisconnectRequested,
93:         DisconnectReason.ForwardSyncFailed => EthDisconnectReason.DisconnectRequested,
94:         DisconnectReason.GossipingInPoS => EthDisconnectReason.BreachOfProtocol,
95:         DisconnectReason.AppClosing => EthDisconnectReason.ClientQuitting,
96:         DisconnectReason.InvalidTxOrUncle or DisconnectReason.HeaderResponseTooLong or DisconnectReason.InconsistentHeaderBatch or DisconnectReason.UnexpectedHeaderHash or DisconnectReason.HeaderBatchOnDifferentBranch or DisconnectReason.UnexpectedParentHeader or DisconnectReason.InvalidHeader or DisconnectReason.InvalidReceiptRoot or DisconnectReason.EthSyncException or DisconnectReason.InvalidBlockRangeUpdate => EthDisconnectReason.BreachOfProtocol,
97:         DisconnectReason.EthDisconnectRequested => EthDisconnectReason.DisconnectRequested,
98:         DisconnectReason.TcpSubSystemError => EthDisconnectReason.TcpSubSystemError,
99:         DisconnectReason.BreachOfProtocol => EthDisconnectReason.BreachOfProtocol,
100:         DisconnectReason.MessageLimitsBreached => EthDisconnectReason.BreachOfProtocol,
101:         DisconnectReason.UselessPeer => EthDisconnectReason.UselessPeer,
102:         DisconnectReason.AlreadyConnected => EthDisconnectReason.AlreadyConnected,
103:         DisconnectReason.NullNodeIdentityReceived => EthDisconnectReason.NullNodeIdentityReceived,
104:         DisconnectReason.ClientQuitting => EthDisconnectReason.ClientQuitting,
105:         DisconnectReason.UnexpectedIdentity => EthDisconnectReason.UnexpectedIdentity,
106:         DisconnectReason.IdentitySameAsSelf => EthDisconnectReason.IdentitySameAsSelf,
107:         DisconnectReason.ReceiveMessageTimeout => EthDisconnectReason.ReceiveMessageTimeout,
108:         DisconnectReason.MultipleHeaderDependencies => EthDisconnectReason.MultipleHeaderDependencies,
109:         DisconnectReason.ConnectionReset => EthDisconnectReason.TcpSubSystemError,
110:         DisconnectReason.InvalidTxReceived => EthDisconnectReason.Other,
111:         _ => EthDisconnectReason.Other,
112:     };
113: }
```

## src/Nethermind/Nethermind.Network.Stats/Model/EthDisconnectReason.cs lines 1-30
```
1: // SPDX-FileCopyrightText: 2022 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: namespace Nethermind.Stats.Model
5: {
6:     /// <summary>
7:     /// Eth network level disconnect reason
8:     /// </summary>
9:     public enum EthDisconnectReason : byte
10:     {
11:         DisconnectRequested = 0x00,
12:         TcpSubSystemError = 0x01,
13:         BreachOfProtocol = 0x02,
14:         UselessPeer = 0x03,
15:         TooManyPeers = 0x04,
16:         AlreadyConnected = 0x05,
17:         IncompatibleP2PVersion = 0x06,
18:         NullNodeIdentityReceived = 0x07,
19:         ClientQuitting = 0x08,
20:         UnexpectedIdentity = 0x09,
21:         IdentitySameAsSelf = 0x0a,
22:         ReceiveMessageTimeout = 0x0b,
23:         MultipleHeaderDependencies = 0x0c,
24:         Other = 0x10
25:     }
26: 
27:     public static class EthDisconnectReasonExtensions
28:     {
29:         public static DisconnectReason ToDisconnectReason(this EthDisconnectReason reason) => reason switch
30:         {
```

## src/Nethermind/Nethermind.Network.Stats/StatsParameters.cs lines 1-70
```
1: // SPDX-FileCopyrightText: 2022 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: using System;
5: using System.Collections.Generic;
6: using Nethermind.Stats.Model;
7: 
8: namespace Nethermind.Stats
9: {
10:     public class StatsParameters
11:     {
12:         private StatsParameters()
13:         {
14:             FailedConnectionDelays = new[] { 100, 200, 500, 1000, 2000, 5000, 10000, 15000, 30000, 60000, 60000 * 5 };
15:             DisconnectDelays = new[] { 100, 200, 500, 1000, 2000, 5000, 10000, 15000, 30000, 60000, 60000 * 5 };
16:         }
17: 
18:         public static StatsParameters Instance { get; } = new StatsParameters();
19: 
20:         public int[] FailedConnectionDelays { get; }
21: 
22:         public int[] DisconnectDelays { get; set; }
23: 
24:         public Dictionary<DisconnectReason, (TimeSpan ReconnectDelay, long ReputationScore)> LocalDisconnectParams { get; } = new()
25:         {
26:             // Its actually protocol init timeout, when status message is not received in time.
27:             { DisconnectReason.ReceiveMessageTimeout, (TimeSpan.FromMinutes(5), 0)},
28: 
29:             // Failed could be just timeout, or not synced.
30:             { DisconnectReason.PeerRefreshFailed, (TimeSpan.FromMinutes(5), -500)},
31: 
32:             { DisconnectReason.Other, (TimeSpan.Zero, -200)},
33: 
34:             // These are like, very bad
35:             { DisconnectReason.UnexpectedIdentity, (TimeSpan.FromMinutes(15), -10000) },
36:             { DisconnectReason.IncompatibleP2PVersion, (TimeSpan.FromMinutes(15), -10000) },
37:             { DisconnectReason.UselessPeer, (TimeSpan.FromMinutes(15), -10000) },
38:             { DisconnectReason.TxFlooding, (TimeSpan.FromMinutes(15), -10000) },
39:             { DisconnectReason.BreachOfProtocol, (TimeSpan.FromMinutes(15), -10000) },
40:             { DisconnectReason.MessageLimitsBreached, (TimeSpan.FromMinutes(15), -10000) }
41:         };
42: 
43:         public Dictionary<DisconnectReason, (TimeSpan ReconnectDelay, long ReputationScore)> RemoteDisconnectParams { get; } = new()
44:         {
45:             { DisconnectReason.ClientQuitting, (TimeSpan.FromMinutes(5), -1000) },
46:             { DisconnectReason.TooManyPeers, (TimeSpan.FromMinutes(1), -300) },
47: 
48:             { DisconnectReason.Other, (TimeSpan.Zero, -200)},
49: 
50:             // These are like, very bad
51:             { DisconnectReason.UnexpectedIdentity, (TimeSpan.FromMinutes(15), -10000) },
52:             { DisconnectReason.IncompatibleP2PVersion, (TimeSpan.FromMinutes(15), -10000) },
53:             { DisconnectReason.UselessPeer, (TimeSpan.FromMinutes(15), -10000) },
54:             { DisconnectReason.BreachOfProtocol, (TimeSpan.FromMinutes(15), -10000) },
55:             { DisconnectReason.AlreadyConnected, (TimeSpan.Zero, -10000) },
56:         };
57: 
58:         public Dictionary<NodeStatsEventType, (TimeSpan ReconnectDelay, long ReputationScore)> EventParams { get; } = new()
59:         {
60:             // Geth have 30 second reconnect delay. So its useless to try again before that.
61:             { NodeStatsEventType.Connecting, (TimeSpan.FromSeconds(30), 0) },
62: 
63:             { NodeStatsEventType.ConnectionFailedTargetUnreachable, (TimeSpan.FromMinutes(15), 0) },
64:             { NodeStatsEventType.ConnectionFailed, (TimeSpan.FromMinutes(5), -1000) },
65:             { NodeStatsEventType.SyncInitFailed, (TimeSpan.Zero, -300) },
66:             { NodeStatsEventType.SyncFailed, (TimeSpan.Zero, -500) },
67: 
68:             // These are positive
69:             { NodeStatsEventType.HandshakeCompleted, (TimeSpan.Zero, 10) },
70:             { NodeStatsEventType.P2PInitialized, (TimeSpan.Zero, 10) },
```

## src/Nethermind/Nethermind.Network.Stats/SyncLimits/NethermindSyncLimits.cs lines 1-15
```
1: // SPDX-FileCopyrightText: 2022 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: namespace Nethermind.Stats.SyncLimits
5: {
6:     public static class NethermindSyncLimits
7:     {
8:         public const int MaxHeaderFetch = 512; // Number of block headers to be fetched per retrieval request
9:         public const int MaxBodyFetch = 256; // Number of block bodies to be fetched per retrieval request
10:         public const int MaxReceiptFetch = 256; // Number of transaction receipts to allow fetching per request
11:         public const int MaxCodeFetch = 1024; // Number of contract codes to allow fetching per request
12:         public const int MaxHashesFetch = 16384; // Number of hashes to allow fetching per request
13:     }
14: }
```

## src/Nethermind/Nethermind.Serialization.Rlp/RlpLimit.cs lines 1-50
```
1: // SPDX-FileCopyrightText: 2025 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: using Nethermind.Core;
5: using Nethermind.Core.Extensions;
6: 
7: namespace Nethermind.Serialization.Rlp;
8: 
9: public partial record struct RlpLimit
10: {
11:     // We shouldn't allocate any single array bigger than 4M
12:     public static readonly RlpLimit DefaultLimit = new();
13:     public static readonly RlpLimit Bloom = For<Bloom>(Core.Bloom.ByteLength);
14:     public static readonly RlpLimit L4 = new(4);
15:     public static readonly RlpLimit L8 = new(8);
16:     public static readonly RlpLimit L32 = new(32);
17:     public static readonly RlpLimit L64 = new(64);
18:     public static readonly RlpLimit L65 = new(65);
19: 
20:     private const ulong DefaultMaxBlockGas = 1_000_000_000;
21: 
22:     /// <remarks>
23:     /// Should not be captured in a static readonly field - the value is set from
24:     /// client configuration during startup, type initializers can run before.
25:     /// </remarks>
26:     public static ulong MaxBlockGas { get; private set; } = DefaultMaxBlockGas;
27: 
28:     /// <summary>Maximum number of logs a single receipt may carry.</summary>
29:     /// <remarks>
30:     /// A log costs at least <see cref="GasCostOf.Log"/> and a receipt's logs all come from one
31:     /// transaction, whose gas cannot exceed the block's, so <see cref="MaxBlockGas"/> bounds the count.
32:     /// Clamped because the configured ceiling is unbounded; one below <see cref="int.MaxValue"/> so
33:     /// that the <c>Limit + 1</c> peek idiom cannot wrap. Recomputed by <see cref="InitMaxBlockGas"/>
34:     /// rather than derived per read - receipt decoding is a hot path.
35:     /// </remarks>
36:     public static RlpLimit ReceiptLogs { get; private set; } = ForReceiptLogs(DefaultMaxBlockGas);
37: 
38:     public static void InitMaxBlockGas(ulong maxBlockGas)
39:     {
40:         MaxBlockGas = maxBlockGas;
41:         ReceiptLogs = ForReceiptLogs(maxBlockGas);
42:     }
43: 
44:     private static RlpLimit ForReceiptLogs(ulong maxBlockGas) =>
45:         For<TxReceipt>((int)ulong.Min(maxBlockGas / GasCostOf.Log + 1, int.MaxValue - 1), nameof(TxReceipt.Logs));
46: 
47:     public RlpLimit() : this((int)4.MiB) { }
48: }
```

## src/Nethermind/Nethermind.Serialization.Rlp/BlockBodyDecoder.cs lines 19-30
```
19: public sealed class BlockBodyDecoder(IHeaderDecoder? headerDecoder = null) : RlpDecoder<BlockBody>
20: {
21:     public static RlpLimit TransactionsCountLimit => RlpLimit.For<BlockBody>(
22:         checked((int)(RlpLimit.MaxBlockGas / GasCostOf.TransactionEip2780 + 1)),
23:         nameof(BlockBody.Transactions)
24:     );
25: 
26:     public static readonly RlpLimit UnclesCountLimit = RlpLimit.For<BlockBody>(2, nameof(BlockBody.Uncles));
27: 
28:     // Actual consensus-level max is 16, see MAX_WITHDRAWALS_PER_PAYLOAD at https://github.com/ethereum/consensus-specs/blob/master/specs/capella/beacon-chain.md
29:     // Increased here for compatibility with execution spec tests and benchmarks
30:     public static readonly RlpLimit WithdrawalsCountLimit = RlpLimit.For<BlockBody>(64_000, nameof(BlockBody.Withdrawals));
```

## src/Nethermind/Nethermind.Network/P2P/ProtocolHandlers/ProtocolHandlerBase.cs lines 55-85
```
55: 
56:         protected T Deserialize<T>(byte[] data) where T : P2PMessage
57:         {
58:             int size = data.Length;
59:             try
60:             {
61:                 return _serializer.Deserialize<T>(data);
62:             }
63:             catch (RlpLimitException e)
64:             {
65:                 HandleRlpLimitException<T>(size, e);
66:                 throw;
67:             }
68:             catch (RlpReaderException e)
69:             {
70:                 HandleRlpException<T>(size, e);
71:                 throw;
72:             }
73:         }
74: 
75:         private void HandleRlpException<T>(int dataLength, RlpReaderException e) where T : P2PMessage
76:         {
77:             if (Logger.IsTrace) TraceRlpException(typeof(T).Name, e);
78:             if (Logger.IsTrace || NetworkDiagTracer.IsEnabled) ReportIn($"{typeof(T).Name} - Deserialization exception", dataLength);
79:         }
80: 
81:         private void HandleRlpLimitException<T>(int dataLength, RlpLimitException e) where T : P2PMessage
82:         {
83:             Session.InitiateDisconnect(DisconnectReason.MessageLimitsBreached, e.Message);
84:             if (Logger.IsTrace) TraceRlpLimitException(typeof(T).Name, e);
85:             if (Logger.IsTrace || NetworkDiagTracer.IsEnabled) ReportIn($"{typeof(T).Name} - Deserialization limit exception", dataLength);
```

## src/Nethermind/Nethermind.Network/P2P/ProtocolHandlers/ZeroNettyP2PHandler.cs lines 38-62
```
38:     protected override void ChannelRead0(IChannelHandlerContext ctx, NettyBufferPacket input)
39:     {
40:         IByteBuffer content = input.Buffer;
41:         int readableBytes = content.ReadableBytes;
42:         if (!SnappyDecoder.IsWithinSizeLimit(readableBytes))
43:         {
44:             _session.InitiateDisconnect(DisconnectReason.BreachOfProtocol, "Max message size exceeded");
45:             return;
46:         }
47:         if (SnappyEnabled)
48:         {
49:             ReadOnlyMemory<byte> snappyInput = content.Array.AsMemory(content.ArrayOffset + content.ReaderIndex, readableBytes);
50:             int uncompressedLength;
51:             try
52:             {
53:                 if (!SnappyDecoder.TryGetUncompressedLength(snappyInput, out uncompressedLength, _logger))
54:                 {
55:                     _session.InitiateDisconnect(DisconnectReason.BreachOfProtocol, "Max message size exceeded");
56:                     return;
57:                 }
58:             }
59:             catch (InvalidFrameException exception)
60:             {
61:                 throw exception.ToCorruptedFrameException();
62:             }
```

## src/Nethermind/Nethermind.Network/P2P/ProtocolHandlers/ZeroNettyP2PHandler.cs lines 176-200
```
176:         {
177:             if (_logger.IsTrace) TraceCommunicationError(exception);
178:         }
179:         else
180:         {
181:             if (_logger.IsDebug) _logger.Debug($"Error in communication with {GetClientId(_session):hide}: {exception:hide}");
182:         }
183: 
184:         if (exception is IInternalNethermindException)
185:         {
186:             // Do nothing as we don't want to drop peer for internal issue.
187:         }
188:         else if (_session?.Node?.IsStatic != true && _session?.Node?.IsTrusted != true)
189:         {
190:             DisconnectReason reason = exception switch
191:             {
192:                 SocketException { SocketErrorCode: SocketError.ConnectionReset } => DisconnectReason.ConnectionReset,
193:                 RlpLimitException => DisconnectReason.MessageLimitsBreached,
194:                 _ => DisconnectReason.Exception,
195:             };
196:             _session.InitiateDisconnect(reason, $"Error in communication with {GetClientId(_session)} ({exception.GetType().Name}): {exception.Message}");
197:         }
198:         else
199:         {
200:             base.ExceptionCaught(context, exception);
```

## src/Nethermind/Nethermind.Network/P2P/ProtocolHandlers/ZeroProtocolHandlerBase.cs lines 30-40
```
30:         public void HandleMessage(ZeroPacket message)
31:         {
32:             BeforeHandleMessage(message);
33:             if (!HandleMessageCore(message))
34:             {
35:                 string details = $"Unknown message type {message.PacketType} received on protocol {ProtocolCode}/{ProtocolVersion}";
36:                 if (Logger.IsDebug) Logger.Debug($"{Session:hide} {details:hide}");
37:                 Session.InitiateDisconnect(DisconnectReason.BreachOfProtocol, details);
38:             }
39:         }
40: 
```

## src/Nethermind/Nethermind.Network/P2P/ProtocolHandlers/ZeroProtocolHandlerBase.cs lines 66-122
```
66:         private async Task<Task<TResponse>> HandleResponseInner<TRequest, TResponse>(
67:             Request<TRequest, TResponse> request,
68:             TransferSpeedType speedType,
69:             Func<TRequest, string> describeRequestFunc,
70:             CancellationToken token
71:         )
72:         {
73:             Task<TResponse> task = request.CompletionSource.Task;
74: 
75:             using CancellationTokenSource delayCancellation = new();
76:             using CancellationTokenSource compositeCancellation = CancellationTokenSource.CreateLinkedTokenSource(token, delayCancellation.Token);
77:             CancellationToken cancellationToken = compositeCancellation.Token;
78: 
79:             Task firstTask = await Task.WhenAny(task, Task.Delay(Timeouts.Eth, cancellationToken));
80: 
81:             if (ReferenceEquals(firstTask, task))
82:             {
83:                 delayCancellation.Cancel();
84: 
85:                 if (task.IsCompletedSuccessfully)
86:                 {
87:                     long elapsed = request.FinishMeasuringTime();
88:                     long bytesPerMillisecond = (long)((decimal)request.ResponseSize / Math.Max(1, elapsed));
89:                     if (Logger.IsTrace) Logger.Trace($"{this:hide} speed is {request.ResponseSize}/{elapsed} = {bytesPerMillisecond}");
90:                     StatsManager.ReportTransferSpeedEvent(Session.Node, speedType, bytesPerMillisecond);
91:                 }
92:                 else
93:                 {
94:                     StatsManager.ReportTransferSpeedEvent(Session.Node, speedType, 0L);
95:                     if (Logger.IsTrace) Logger.Trace($"{Session:hide} Request {(task.IsCanceled ? "cancelled" : "failed")}: {describeRequestFunc(request.Message)}");
96:                 }
97:             }
98:             else
99:             {
100:                 // TrySetCanceled first: if it succeeds we own the TCS and need to
101:                 // dispose any late-arriving response. If it fails, the response was
102:                 // already set by Handle() and the caller owns the data — registering
103:                 // a disposal continuation would dispose data the caller still holds.
104:                 if (request.CompletionSource.TrySetCanceled(cancellationToken))
105:                 {
106:                     _ = task.ContinueWith(static t =>
107:                     {
108:                         if (t.IsCompletedSuccessfully)
109:                         {
110:                             t.Result.TryDispose();
111:                         }
112:                     }, CancellationToken.None);
113:                 }
114: 
115:                 StatsManager.ReportTransferSpeedEvent(Session.Node, speedType, 0L);
116: 
117:                 if (Logger.IsTrace) TraceRequestTimeout(describeRequestFunc(request.Message));
118:             }
119: 
120:             return task;
121:         }
122: 
```

## src/Nethermind/Nethermind.Network/P2P/ProtocolHandlers/P2PProtocolHandler.cs lines 36-44
```
36:     : ProtocolHandlerBase(session, nodeStatsManager, serializer, backgroundTaskScheduler, logManager), IPingSender, IP2PProtocolHandler
37: {
38:     private const int MaxCapabilityCount = 64;
39:     /// <summary>
40:     /// Maximum size of a base protocol (p2p) message in bytes (2 KiB).
41:     /// </summary>
42:     public static readonly long BaseProtocolMaxMsgSize = 2.KiB;
43: 
44:     private TaskCompletionSource<Packet> _pongCompletionSource;
```

## src/Nethermind/Nethermind.Network/P2P/ProtocolHandlers/SyncPeerProtocolHandlerBase.cs lines 32-46
```
32: {
33:     public abstract class SyncPeerProtocolHandlerBase : ZeroProtocolHandlerBase, ISyncPeer
34:     {
35:         protected const int MaxReceiptsLookups = 2 * NethermindSyncLimits.MaxReceiptFetch;
36:         private static readonly int MaxRequestIdLength = Rlp.LengthOf(ulong.MaxValue);
37: 
38:         internal static ulong SoftOutgoingMessageSizeLimit = 2UL.MiB;
39:         internal static ulong HardOutgoingReceiptsMessageSizeLimit = 10UL.MiB;
40:         internal static ulong HardOutgoingBodiesMessageSizeLimit = 15UL.MiB;
41:         // The size limits can end a response early, so blocks are read ahead a window at a time, not all at once.
42:         protected const int ServingPrefetchWindow = 16;
43:         public Node Node => Session.Node;
44:         public string? ClientId => Node.ClientId;
45:         public virtual UInt256? TotalDifficulty { get; set; } = UInt256.Zero; // for compatibility with old code, which relies on 0 being the default value
46:         public PublicKey Id => Node.Id;
```

## src/Nethermind/Nethermind.Network/P2P/ProtocolHandlers/SyncPeerProtocolHandlerBase.cs lines 340-360
```
340:             return resp;
341:         }
342: 
343:         protected Task<BlockHeadersMessage> FulfillBlockHeadersRequest(GetBlockHeadersMessage msg, CancellationToken cancellationToken)
344:         {
345:             if (msg.MaxHeaders > 1024)
346:             {
347:                 throw new EthSyncException("Incoming headers request for more than 1024 headers");
348:             }
349: 
350:             int maxHeaders = (int)msg.MaxHeaders;
351:             int skip = (int)msg.Skip;
352:             if ((ulong)msg.Skip > int.MaxValue)
353:             {
354:                 // A skip above int.MaxValue is not served: only the first header is, which is also what geth returns
355:                 // while no block lies that far away. Narrowed to an int, such a skip would be negative: a step of zero
356:                 // repeats the first header, and a wrapped one walks a forward request back.
357:                 maxHeaders = Math.Min(maxHeaders, 1);
358:                 skip = 0;
359:             }
360: 
```

## src/Nethermind/Nethermind.Network/P2P/MessageDictionary.cs lines 22-90
```
22: public class MessageDictionary<T66Msg, TData>(ProtocolHandlerBase handler, TimeSpan? oldRequestThreshold = null, CancellationToken cancellationToken = default)
23:     where T66Msg : P2PMessage, IEth66Message
24: {
25:     // The limit is largely to prevent unexpected OOM.
26:     // But the side effect is that if the peer did not respond with the message, eventually it will throw
27:     // InvalidOperationException.
28:     private const int MaxConcurrentRequest = 32;
29:     private const int ExpiredRequestCacheCapacity = 128;
30: 
31:     // It could be that we had some kind of temporary connection loss, so once in a while we need to check really old
32:     // request. This is to prevent getting stuck on concurrent request limit and prevent potential memory leak.
33:     // The timeout is higher than Timeouts.Eth because it could be than the peer is delayed by only a few second.
34:     // If that is the case, and this throw due to unrecognized request id, the peer will get disconnected, which
35:     // we don't want to do too much as that decrease number of peers.
36:     private static readonly TimeSpan DefaultOldRequestThreshold = Timeouts.Cleanup;
37: 
38:     private readonly TimeSpan _oldRequestThreshold = oldRequestThreshold ?? DefaultOldRequestThreshold;
39:     private readonly Dictionary<long, Request<T66Msg, TData>> _requests = [with(MaxConcurrentRequest)];
40:     private ClockCache<long, byte>? _expiredRequests;
41:     private readonly Lock _lock = new();
42:     private readonly CancellationToken _cancellationToken = cancellationToken;
43:     private Task _cleanOldRequestTask = Task.CompletedTask;
44:     private int _requestCount;
45: 
46:     public void Send(Request<T66Msg, TData> request)
47:     {
48:         bool accepted = false;
49:         bool tooMany = false;
50: 
51:         using (Lock.Scope scope = _lock.EnterScope())
52:         {
53:             if (_requestCount >= MaxConcurrentRequest)
54:             {
55:                 tooMany = true;
56:             }
57:             else if (!_requests.ContainsKey(request.Message.RequestId))
58:             {
59:                 _expiredRequests?.Delete(request.Message.RequestId);
60:                 _requests.Add(request.Message.RequestId, request);
61:                 _requestCount++;
62:                 request.StartMeasuringTime();
63:                 accepted = true;
64:             }
65:         }
66: 
67:         if (!accepted)
68:         {
69:             request.Message.TryDispose();
70:             if (tooMany)
71:             {
72:                 ThrowTooManyOutstandingRequests();
73:             }
74: 
75:             return;
76:         }
77: 
78:         handler.Send(request.Message);
79: 
80:         using (Lock.Scope scope = _lock.EnterScope())
81:         {
82:             if (_cleanOldRequestTask.IsCompleted)
83:             {
84:                 _cleanOldRequestTask = CleanOldRequests();
85:             }
86:         }
87: 
88:         [StackTraceHidden, DoesNotReturn]
89:         static void ThrowTooManyOutstandingRequests() => throw new ConcurrencyLimitReachedException($"Concurrent request limit reached. Message type: {typeof(T66Msg)}");
90:     }
```

## src/Nethermind/Nethermind.Network/P2P/MessageDictionary.cs lines 185-215
```
185:     /// Claims a response while retaining only the request lookup under the dictionary gate.
186:     /// </summary>
187:     /// <remarks>
188:     /// A known expired response consumes its one-use tombstone and can be discarded without deserializing the payload.
189:     /// </remarks>
190:     internal ResponseScope BeginResponse(ReadOnlySpan<byte> content)
191:     {
192:         using (Lock.Scope scope = _lock.EnterScope())
193:         {
194:             if (!Eth66RequestId.TryPeek(content, out long id))
195:             {
196:                 ThrowNotRequested();
197:             }
198: 
199:             if (_requests.Remove(id, out Request<T66Msg, TData>? request))
200:             {
201:                 _requestCount--;
202:                 return new ResponseScope(request, id, expired: false);
203:             }
204: 
205:             if (_expiredRequests?.Delete(id) == true)
206:             {
207:                 return new ResponseScope(null, id, expired: true);
208:             }
209: 
210:             ThrowNotRequested();
211:         }
212: 
213:         throw new InvalidOperationException();
214:     }
215: 
```

## src/Nethermind/Nethermind.Network/P2P/Utils/BackgroundTaskSchedulerWrapper.cs lines 157-169
```
157:     private static void HandleBackgroundTaskFailure(ProtocolHandlerBase handler, Exception e)
158:     {
159:         DisconnectReason disconnectReason = e switch
160:         {
161:             EthSyncException => DisconnectReason.EthSyncException,
162:             RlpLimitException => DisconnectReason.MessageLimitsBreached,
163:             RlpReaderException => DisconnectReason.BreachOfProtocol,
164:             _ => DisconnectReason.BackgroundTaskFailure
165:         };
166: 
167:         handler.Session.InitiateDisconnect(disconnectReason, e.Message);
168:         if (handler.Logger.IsDebug) handler.Logger.Debug($"Failure running background task on session {handler.Session:hide}, {e:hide}");
169:     }
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V65/Eth65ProtocolHandler.cs lines 50-67
```
50:         public override byte ProtocolVersion => EthVersions.Eth65;
51: 
52:         private const int MaxNumberOfTxsInOneMsg = 256;
53:         private static readonly ObjectPool<HashSet<ValueHash256>> ResponseHashesPool =
54:             new DefaultObjectPool<HashSet<ValueHash256>>(new ResponseHashesPolicy(), maximumRetained: 16);
55: 
56:         private sealed class ResponseHashesPolicy : PooledObjectPolicy<HashSet<ValueHash256>>
57:         {
58:             public override HashSet<ValueHash256> Create() => [with(MaxNumberOfTxsInOneMsg)];
59: 
60:             public override bool Return(HashSet<ValueHash256> hashes)
61:             {
62:                 hashes.Clear();
63:                 return true;
64:             }
65:         }
66:         private static readonly int PooledTransactionsResponseSoftLimit = (int)2.MiB;
67: 
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V65/Eth65ProtocolHandler.cs lines 139-170
```
139:         internal ValueTask<PooledTransactionsMessage> FulfillPooledTransactionsRequest(GetPooledTransactionsMessage msg, CancellationToken cancellationToken)
140:         {
141:             int maxResponseCount = Math.Min(msg.Hashes.Count, MaxNumberOfTxsInOneMsg);
142:             ArrayPoolList<Transaction> txsToSend = [with(maxResponseCount)];
143:             ArrayPoolList<PooledTransactionsMessage.EncodedTransaction>? encodedTxsToSend = null;
144: 
145:             // Once a response is non-empty, enforce the eth spec's 256-hash soft limit. If the
146:             // first 256 hashes miss, keep scanning without growing the deduplication set.
147:             HashSet<ValueHash256> seenHashes = ResponseHashesPool.Get();
148:             try
149:             {
150:                 // Eth/68 and later use the 2 MiB pooled-transactions soft response limit from the devp2p eth capability.
151:                 int packetSizeLeft = ProtocolVersion >= EthVersions.Eth68
152:                     ? PooledTransactionsResponseSoftLimit
153:                     : TransactionsMessage.MaxPacketSize;
154:                 int responseCount = 0;
155:                 foreach (ref readonly ValueHash256 hash in msg.Hashes.AsSpan())
156:                 {
157:                     if (cancellationToken.IsCancellationRequested) break;
158: 
159:                     if (seenHashes.Count >= MaxNumberOfTxsInOneMsg && responseCount > 0)
160:                     {
161:                         break;
162:                     }
163: 
164:                     if (seenHashes.Count < MaxNumberOfTxsInOneMsg && !seenHashes.Add(hash))
165:                     {
166:                         continue;
167:                     }
168: 
169:                     int txSize;
170:                     Transaction? responseTx = null;
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V66/Eth66ProtocolHandler.cs lines 98-110
```
98:                 case Eth66MessageCode.PooledTransactions:
99:                     if (CanReceiveTransactions)
100:                     {
101:                         if (!Eth66RequestId.TryPeek(message.Content.Span, out long requestId))
102:                             throw new SubprotocolException($"Could not read request ID from {nameof(PooledTransactionsMessage)}.");
103:                         if (Volatile.Read(ref _pooledTransactionRequests)?.Delete(requestId) != true)
104:                         {
105:                             ReportIn($"Uncorrelated {nameof(PooledTransactionsMessage)} response ignored", size);
106:                             return true;
107:                         }
108:                         if (!TryDeserializeTransactions(message, out PooledTransactionsMessage pooledTxMsg, static txMessage => txMessage.EthMessage, pooledResponse: true))
109:                             return true;
110:                         ReportIn(pooledTxMsg, size);
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V68/Eth68ProtocolHandler.cs lines 44-55
```
44: {
45:     private const int MaxPooledTransactionHashesPerRequest = 256;
46:     private static readonly int PooledTransactionsResponseSoftLimit = (int)2.MiB;
47: 
48:     protected readonly bool _blobSupportEnabled = txPoolConfig.BlobsSupport.IsEnabled();
49:     protected readonly long _configuredMaxTxSize = txPoolConfig.MaxTxSize ?? long.MaxValue;
50: 
51:     protected readonly long _configuredMaxBlobTxSize = txPoolConfig.MaxBlobTxSize is null
52:         ? long.MaxValue
53:         : txPoolConfig.MaxBlobTxSize.Value + (long)specProvider.GetFinalMaxBlobGasPerBlock();
54: 
55:     // A fixed 8192 entries, allocated on the first announcement. Lossy: a lost shape
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V68/Eth68ProtocolHandler.cs lines 449-495
```
449: 
450:     protected override ValueTask HandleSlow(TransactionsRequest request, CancellationToken cancellationToken)
451:     {
452:         IOwnedReadOnlyList<Transaction> transactions = request.Transactions;
453:         ReadOnlySpan<Transaction> transactionsSpan = transactions.AsSpan();
454:         int startIdx = request.StartIndex;
455:         for (int i = startIdx; i < transactionsSpan.Length; i++)
456:         {
457:             if (!ValidateSizeAndType(transactionsSpan[i]))
458:             {
459:                 // [0, startIdx) were already handled in a prior scheduler slot.
460:                 ReturnUnsubmittedTransactions(transactionsSpan[startIdx..]);
461:                 transactions.Dispose();
462:                 throw new SubprotocolException("invalid pooled tx type or size");
463:             }
464:         }
465: 
466:         return base.HandleSlow(request, cancellationToken);
467:     }
468: 
469:     /// <remarks>
470:     /// Unlike <see cref="ValidateSizeAndType"/>, a matching announcement is not taken: it still describes this hash
471:     /// correctly, and the bounded cache evicts it.
472:     /// </remarks>
473:     private protected override bool MatchesAnnouncedShape(in ValueHash256 hash, TxType type, int size) =>
474:         !TryGetTxShape(in hash, out (int Size, TxType Type) txShape)
475:         || txShape.Size == size && txShape.Type == type;
476: 
477:     private bool ValidateSizeAndType(Transaction? tx)
478:         => tx is not null
479:         && !IsSparseBlobTransaction(tx)
480:         && (!TryTakeTxShape(tx.Hash!, out (int Size, TxType Type) txShape) || (MatchesAnnouncedTransactionSize(tx, txShape.Size) && tx.Type == txShape.Type));
481: 
482:     /// <summary>
483:     /// Checks a fetched pooled transaction against the size its announcement declared.
484:     /// </summary>
485:     protected static bool MatchesAnnouncedSize(Transaction tx, int announcedSize)
486:     {
487:         int actualSize = tx.GetLength();
488:         return actualSize == announcedSize
489:             || tx.SupportsBlobs
490:             && tx.NetworkWrapper is ShardBlobNetworkWrapper wrapper
491:             && GetGethBlobTransactionSizeEstimate(tx, wrapper) == announcedSize;
492:     }
493: 
494:     // geth estimates the network wrapper as the canonical transaction plus a separately wrapped sidecar.
495:     // https://github.com/ethereum/go-ethereum/blob/fdce1ff22f2c2bde0e6a8d1921168f4b7036781f/core/txpool/blobpool/blobpool.go#L174-L201
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V69/Eth69ProtocolHandler.cs lines 120-140
```
120:         NotifyProtocolInitialized(eventArgs);
121:     }
122: 
123:     private void Handle(BlockRangeUpdateMessage blockRangeUpdate)
124:     {
125:         if (blockRangeUpdate.EarliestBlock > blockRangeUpdate.LatestBlock)
126:         {
127:             Disconnect(
128:                 DisconnectReason.InvalidBlockRangeUpdate,
129:                 $"BlockRangeUpdate with earliest ({blockRangeUpdate.EarliestBlock}) > latest ({blockRangeUpdate.LatestBlock})."
130:             );
131:         }
132:         else if (blockRangeUpdate.LatestBlockHash.IsZero)
133:         {
134:             Disconnect(
135:                 DisconnectReason.InvalidBlockRangeUpdate,
136:                 "BlockRangeUpdate with latest block hash as zero."
137:             );
138:         }
139:         else
140:         {
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V70/Eth70ProtocolHandler.cs lines 300-340
```
300:         try
301:         {
302:             while (blockIndex < blockHashes.Count)
303:             {
304:                 using GetReceiptsMessage70 request = BuildRequest(blockHashes, blockIndex, firstBlockReceiptIndex, maxReceiptsPerBlock.AsMemory());
305:                 (ReceiptsMessage70 response, ulong size) = await SendRequest(request, token);
306: 
307:                 using (response)
308:                 {
309:                     totalResponseSize += size;
310: 
311:                     if (response.TxReceipts.Count == 0)
312:                     {
313:                         if (response.LastBlockIncomplete || firstBlockReceiptIndex > 0)
314:                         {
315:                             throw new SubprotocolException("Peer returned no progress for partial receipts");
316:                         }
317: 
318:                         break;
319:                     }
320: 
321:                     if (size > HardOutgoingReceiptsMessageSizeLimit)
322:                     {
323:                         throw new SubprotocolException($"Received eth/70 receipts response above hard limit ({size} bytes > {HardOutgoingReceiptsMessageSizeLimit} bytes)");
324:                     }
325: 
326:                     if (response.TxReceipts.Count > blockHashes.Count - blockIndex)
327:                     {
328:                         throw new SubprotocolException("Received more receipts than requested in eth/70 response");
329:                     }
330: 
331:                     if (response.LastBlockIncomplete && size < SoftOutgoingMessageSizeLimit / 4)
332:                     {
333:                         throw new SubprotocolException($"Received partial receipts response below minimum size ({size} bytes < {SoftOutgoingMessageSizeLimit / 4} bytes)");
334:                     }
335: 
336:                     IOwnedReadOnlyList<TxReceipt[]?> txReceipts = response.TxReceipts;
337:                     NetworkBlockReceipts? network = txReceipts as NetworkBlockReceipts;
338: 
339:                     for (int i = 0; i < txReceipts.Count; i++)
340:                     {
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V70/Eth70ProtocolHandler.cs lines 760-842
```
760:         if (transactionGasLimits is null)
761:         {
762:             return;
763:         }
764: 
765:         int deliveredReceiptsEnd = checked(firstReceiptIndex + deliveredReceiptCount);
766:         if (deliveredReceiptsEnd > transactionGasLimits.Length)
767:         {
768:             throw new SubprotocolException("Receipt count exceeds block transactions count");
769:         }
770: 
771:         if (isCompleteSegment && deliveredReceiptsEnd != transactionGasLimits.Length)
772:         {
773:             throw new SubprotocolException("Receipt count mismatch with block transactions count");
774:         }
775:     }
776: 
777:     private static void ValidateReceiptSizeAgainstTransactionGasLimit(
778:         ulong receiptSize,
779:         ulong[]? transactionGasLimits,
780:         int receiptIndex)
781:     {
782:         if (transactionGasLimits is null)
783:         {
784:             return;
785:         }
786: 
787:         if (receiptIndex >= transactionGasLimits.Length)
788:         {
789:             throw new SubprotocolException("Receipt count exceeds block transactions count");
790:         }
791: 
792:         ulong maxReceiptSize = GetReceiptSizeLimit(transactionGasLimits[receiptIndex]);
793:         if (receiptSize > maxReceiptSize)
794:         {
795:             throw new SubprotocolException("Receipt size exceeds transaction gas limit allowance");
796:         }
797:     }
798: 
799:     private static void ValidateTotalReceiptsSizeAgainstBlockGasLimit(ulong receiptsContentSize, ulong? blockGasLimit)
800:     {
801:         // No local header means no allowance to check; an empty list fits any allowance, even a zero gas limit's.
802:         if (blockGasLimit is not { } gasLimit || receiptsContentSize == 0)
803:         {
804:             return;
805:         }
806: 
807:         ulong blockReceiptsSize = GetBlockReceiptsSize(receiptsContentSize);
808:         ulong maxReceiptsSize = GetReceiptSizeLimit(gasLimit);
809:         if (blockReceiptsSize > maxReceiptsSize)
810:         {
811:             throw new SubprotocolException("Block receipts size exceeds block gas limit allowance");
812:         }
813:     }
814: 
815:     private static ulong GetReceiptSizeLimit(ulong gasLimit) => gasLimit / 8;
816: 
817:     private static void ValidateSegmentGasAgainstHeader(
818:         ulong actualGasUsed,
819:         ulong logsGas,
820:         ulong expectedGasUsed,
821:         bool isCompleteSegment,
822:         bool validateReceiptGasUpperBoundAgainstHeader,
823:         bool validateReceiptGasEqualToHeader)
824:     {
825:         if (validateReceiptGasUpperBoundAgainstHeader && expectedGasUsed > 0 && actualGasUsed > expectedGasUsed)
826:         {
827:             throw new SubprotocolException("Block gas used exceeds header value");
828:         }
829: 
830:         if (isCompleteSegment)
831:         {
832:             ulong gasUpperBound = validateReceiptGasUpperBoundAgainstHeader && expectedGasUsed > 0 ? expectedGasUsed : actualGasUsed;
833:             if (logsGas > gasUpperBound)
834:             {
835:                 throw new SubprotocolException("Logs gas exceeds block gas used");
836:             }
837: 
838:             if (validateReceiptGasEqualToHeader && expectedGasUsed > 0 && actualGasUsed != expectedGasUsed)
839:             {
840:                 throw new SubprotocolException("Block gas used mismatch between receipts and header");
841:             }
842:         }
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V72/Eth72ProtocolHandler.cs lines 76-96
```
76:     private const int RequestToAnnouncementRatioThreshold = 5;
77:     internal const int CellRequestBurstAllowance = MaxCellsRequestHashes;
78:     internal const int CellRequestBurstRefillPerSecond = CellRequestBurstAllowance / 4;
79:     private const int MaxCountedBlobAnnouncements = 4096;
80:     internal const int MaxUnansweredCellRequestRestores = 2;
81:     private const int MaxPendingCellRequests = 1024;
82:     internal const int MaxSentCellRequests = 2048;
83:     private const int MaxPendingCellRequestWork = 4096;
84:     private const int MaxSentCellRequestWork = 2048;
85:     private const int CellServeBurstMultiplier = 8;
86:     private const int CellServeRefillDivisor = 4;
87:     internal const int MaxCellsRequestHashes = 64;
88:     internal const int MaxCellsResponseHashes = MaxCellsRequestHashes;
89:     internal const int SoftCellsResponseBytes = 2 * 1024 * 1024;
90:     internal const int MaxCellsMessageBytes = 10 * 1024 * 1024;
91:     private static readonly TimeSpan CellRequestTtl = Timeouts.Eth;
92:     private static readonly TimeSpan CellResponseCorrelationTtl = Timeouts.Cleanup;
93:     private static readonly TimeSpan PartialCellResponseBackoff = TimeSpan.FromSeconds(5);
94:     private static readonly TimeSpan PendingCellStateTtl = TimeSpan.FromSeconds(15);
95:     internal static readonly TimeSpan SamplerProviderWait = TimeSpan.FromSeconds(2);
96:     private static readonly TimeSpan RequestToAnnouncementWarmup = TimeSpan.FromSeconds(60);
```

## src/Nethermind/Nethermind.Network/P2P/Subprotocols/Eth/V72/Eth72ProtocolHandler.cs lines 700-733
```
700:         long totalRequests = Interlocked.Add(ref _cellRequestsReceived, requestCount);
701:         DateTimeOffset now = _timestamper.UtcNowOffset;
702:         if (now < _requestRatioWarmupEndsAt)
703:         {
704:             return false;
705:         }
706: 
707:         long announcements = Volatile.Read(ref _blobAnnouncementsReceived);
708:         long excess;
709:         lock (_cellRequestRatioLock)
710:         {
711:             // A peer that fetches full blobs announces them back only after admission, so its bursts come before the
712:             // announcements. Excess requests drain over time, but idle time gives no credit beyond an empty bucket,
713:             // so only the excess from before this batch drains.
714:             long refill = (long)((now - _cellRequestBurstRefilledAt).TotalSeconds * CellRequestBurstRefillPerSecond);
715:             if (refill > 0)
716:             {
717:                 _cellRequestBurstRefilledAt += TimeSpan.FromSeconds((double)refill / CellRequestBurstRefillPerSecond);
718:                 long previousExcess = totalRequests - requestCount - _forgivenCellRequests - announcements * RequestToAnnouncementRatioThreshold;
719:                 _forgivenCellRequests += Math.Min(refill, Math.Max(0, previousExcess));
720:             }
721: 
722:             excess = totalRequests - _forgivenCellRequests - announcements * RequestToAnnouncementRatioThreshold;
723:         }
724: 
725:         if (excess < CellRequestBurstAllowance)
726:         {
727:             return false;
728:         }
729: 
730:         Disconnect(
731:             DisconnectReason.UselessPeer,
732:             $"Sparse blob cell request-to-announce ratio exceeded: requests {totalRequests}, announcements {announcements}.");
733:         return true;
```

## src/Nethermind/Nethermind.Network/Rlpx/SnappyParameters.cs lines 1-12
```
1: // SPDX-FileCopyrightText: 2022 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: using Nethermind.Core;
5: 
6: namespace Nethermind.Network.Rlpx
7: {
8:     public static class SnappyParameters
9:     {
10:         public const int MaxSnappyLength = 16 * MemorySizes.MiB;
11:     }
12: }
```

## src/Nethermind/Nethermind.Network/Rlpx/Frame.cs lines 10-20
```
10:         public const int MacSize = 16;
11: 
12:         public const int HeaderSize = 16;
13: 
14:         public const int BlockSize = 16;
15: 
16:         public const int DefaultMaxFrameSize = BlockSize * 64;
17: 
18:         [MethodImpl(MethodImplOptions.AggressiveInlining)]
19:         public static int CalculatePadding(int size) => size % BlockSize == 0 ? 0 : BlockSize - size % BlockSize;
20:     }
```

## src/Nethermind/Nethermind.Network.Core/NodeFilter.cs lines 1-40
```
1: // SPDX-FileCopyrightText: 2025 Demerzel Solutions Limited
2: // SPDX-License-Identifier: LGPL-3.0-only
3: 
4: using System;
5: using System.Net;
6: using System.Runtime.CompilerServices;
7: using System.Runtime.InteropServices;
8: using System.Threading;
9: using Nethermind.Core.Caching;
10: using Nethermind.Core.Extensions;
11: 
12: namespace Nethermind.Network;
13: 
14: /// <summary>
15: /// Capacity-bounded filter that rejects repeat connection attempts from the same address (or address bucket)
16: /// for a short timeout window. Use <see cref="AcceptAll"/> when filtering is disabled.
17: /// </summary>
18: public sealed class NodeFilter
19: {
20:     private static readonly long DefaultTimeoutMs = (long)TimeSpan.FromMinutes(5).TotalMilliseconds;
21: 
22:     /// <summary>
23:     /// A filter that always accepts every address. Used when filtering is disabled.
24:     /// </summary>
25:     public static readonly NodeFilter AcceptAll = new();
26: 
27:     private readonly ClockCache<IpSubnetKey, LastSeen>? _cache;
28:     private readonly Lock _lock = new();
29:     private readonly bool _exactMatchOnly;
30:     private readonly ParsedIPAddress? _parsedCurrentIp;
31:     private readonly long _timeoutMs;
32:     // Null in production: entries are timed with Environment.TickCount64. Tests pass a manual clock.
33:     private readonly TimeProvider? _timeProvider;
34: 
35:     private NodeFilter() { }
36: 
37:     public NodeFilter(int size, bool exactMatchOnly, IPAddress? currentIp)
38:         : this(size, exactMatchOnly, currentIp, DefaultTimeoutMs) { }
39: 
40:     internal NodeFilter(int size, bool exactMatchOnly, IPAddress? currentIp, long timeoutMs, TimeProvider? timeProvider = null)
```

## src/Nethermind/Nethermind.Network/Rlpx/RlpxHost.cs lines 120-128
```
120:             _shutdownCloseTimeout = TimeSpan.FromMilliseconds(networkConfig.RlpxHostShutdownCloseTimeoutMs);
121:             _privilegedIpProvider = privilegedIpProvider;
122:             _nodeFilter = NodeFilter.Create(networkConfig.MaxActivePeers, networkConfig.FilterPeersByRecentIp, networkConfig.FilterPeersBySameSubnet, ips.ExternalIp);
123:         }
124: 
125:         // Privileged addresses (static and trusted nodes) bypass the recent-IP filter so they can always connect.
126:         public bool ShouldContact(IPAddress ip, bool exactOnly = false)
127:             => _privilegedIpProvider.IsPrivileged(ip) || _nodeFilter.TryAccept(ip, exactOnly);
128: 
```

## src/Nethermind/Nethermind.Network/Rlpx/RlpxHost.cs lines 450-462
```
450:         /// Primary outgoing endpoints are recorded by <see cref="ShouldContact"/> before <see cref="ConnectAsync"/>;
451:         /// fallback endpoints are checked without mutation and recorded only after connecting.
452:         /// </summary>
453:         private bool ShouldRejectInbound(ISession session, IChannel channel, IPAddress? inboundRemoteIp)
454:         {
455:             if (session.Direction == ConnectionDirection.In && inboundRemoteIp is not null)
456:             {
457:                 if (!_privilegedIpProvider.IsPrivileged(inboundRemoteIp) && !_nodeFilter.TryAccept(inboundRemoteIp))
458:                 {
459:                     if (_logger.IsTrace) _logger.Trace($"|NetworkTrace| Rejecting inbound connection from filtered IP {inboundRemoteIp:hide}");
460:                     _ = channel.CloseAsync();
461:                     return true;
462:                 }
```

## src/Nethermind/Nethermind.Network/PeerManager.cs lines 120-128
```
120:         private int AvailableActivePeersCount => MaxActivePeers - _peerPool.ActivePeers.Count;
121: 
122:         /// <summary>
123:         /// Allow some incoming peer connection before disconnecting. This is to allow the protocol to be initialized
124:         /// before disconnecting through <see cref="IProtocolValidator"/> so that disconnect message is sent properly
125:         /// </summary>
126:         private int MaxActivePeerMargin = 10;
127: 
128:         /// <summary>
```

## src/Nethermind/Nethermind.Network/PeerManager.cs lines 975-1012
```
975:             if (session.Direction == ConnectionDirection.In)
976:             {
977:                 lock (_sessionLock)
978:                 {
979:                     if (!_sessions.TryGetValue(session, out AdmissionState state) || state != AdmissionState.AwaitingHello) return;
980:                     _sessions[session] = AdmissionState.Accepted;
981:                     _incomingSessionsAwaitingHello--;
982:                     ProcessIncomingConnection(session);
983:                 }
984:             }
985: 
986:             // The margin-admitted overflow is shed here, now that the P2P protocol can carry a proper
987:             // disconnect message. Static and trusted peers are must-keep and exempt from the capacity cap.
988:             if (!session.Node.IsStatic && !session.Node.IsTrusted && ActivePeersCount > MaxActivePeers)
989:             {
990:                 session.InitiateDisconnect(DisconnectReason.TooManyPeers, $"{ActivePeersCount}");
991:             }
992:         }
993: 
994:         private void ProcessIncomingConnection(ISession session)
995:         {
996:             if (_logger.IsTrace) TraceProcessingIncoming();
997: 
998:             // if we have already initiated connection before
999:             if (_peerPool.ActivePeers.TryGetValue(session.RemoteNodeId, out Peer existingActivePeer))
1000:             {
1001:                 AddSession(session, existingActivePeer);
1002:                 return;
1003:             }
1004: 
1005:             if (!session.Node.IsStatic && !session.Node.IsTrusted && ActivePeersCount >= MaxActivePeers + MaxActivePeerMargin)
1006:             {
1007:                 if (_logger.IsTrace) TraceHardLimitDisconnect();
1008:                 session.InitiateDisconnect(DisconnectReason.HardLimitTooManyPeers, $"{ActivePeersCount}");
1009:                 return;
1010:             }
1011: 
1012:             try
```

## src/Nethermind/Nethermind.Network/PeerManager.cs lines 1335-1350
```
1335:                 if (session.Direction == ConnectionDirection.In)
1336:                 {
1337:                     if (state != AdmissionState.AwaitingHandshake) return;
1338:                     Node? poolNode = _peerPool.TryGet(session.Node.Id, out Peer existingPeer) ? existingPeer.Node : null;
1339:                     bool isPrivileged = poolNode is { IsStatic: true } or { IsTrusted: true };
1340: 
1341:                     // A privileged id may exceed the cap with one pending session, so false claims of it stay bounded.
1342:                     // The flags are copied only after this check, as privileged nodes are exempt from this disconnect.
1343:                     if (_incomingSessionsAwaitingHello >= (long)MaxActivePeers + MaxActivePeerMargin
1344:                         && (!isPrivileged || IsAwaitingHello(session.Node.Id)))
1345:                     {
1346:                         session.InitiateDisconnect(DisconnectReason.HardLimitTooManyPeers, "pending inbound handshakes");
1347:                         return;
1348:                     }
1349: 
1350:                     _incomingSessionsAwaitingHello++;
```

## src/Nethermind/Nethermind.Synchronization/Peers/SyncPeerPool.cs lines 105-140
```
105:             if (_logger.IsDebug) _logger.Debug($"PeerMaxCount: {PeerMaxCount}, PriorityPeerMaxCount: {PriorityPeerMaxCount}, AllocationSlots: {slots}");
106:         }
107: 
108:         public void ReportNoSyncProgress(PeerInfo peerInfo, AllocationContexts allocationContexts) => ReportWeakPeer(peerInfo, allocationContexts);
109: 
110:         public void ReportBreachOfProtocol(PeerInfo? peerInfo, DisconnectReason disconnectReason, string details)
111:         {
112:             /* since the allocations can have the peers dynamically changed
113:              * it may be hard for the external classes to ensure that the peerInfo is not null at the time when they report
114:              * so we decide to check for null here and not consider the scenario to be exceptional
115:              */
116:             if (peerInfo is not null)
117:             {
118:                 _stats.ReportSyncEvent(peerInfo.SyncPeer.Node, NodeStatsEventType.SyncFailed);
119:                 peerInfo.SyncPeer.Disconnect(disconnectReason, details);
120:             }
121:         }
122: 
123:         public void ReportWeakPeer(PeerInfo? weakPeer, AllocationContexts allocationContexts)
124:         {
125:             if (weakPeer is null)
126:             {
127:                 /* it may have just got disconnected and in such case the allocation would be nullified
128:                  * in such case there is no need to talk about whether the peer is good or bad
129:                  */
130:                 return;
131:             }
132: 
133:             AllocationContexts sleeps = weakPeer.IncreaseWeakness(allocationContexts);
134:             if (sleeps != AllocationContexts.None)
135:             {
136:                 weakPeer.PutToSleep(sleeps, DateTime.UtcNow);
137:             }
138:         }
139: 
140:         public async Task<int?> EstimateRequestLimit(RequestType requestType, IPeerAllocationStrategy allocationStrategy, AllocationContexts context, CancellationToken token)
```

## src/Nethermind/Nethermind.Synchronization/Peers/SyncPeerPool.cs lines 525-622
```
525:         }
526: 
527:         internal void DropUselessPeers(bool force = false)
528:         {
529:             if (!force && DateTime.UtcNow - _lastUselessPeersDropTime < TimeSpan.FromSeconds(30))
530:                 return;
531: 
532:             if (_logger.IsTrace) _logger.Trace($"Reviewing {PeerCount} peer usefulness");
533: 
534:             int peersDropped = 0;
535:             _lastUselessPeersDropTime = DateTime.UtcNow;
536: 
537:             if (PeerCount >= PeerMaxCount)
538:             {
539:                 peersDropped += DropWorstPeer();
540:             }
541: 
542:             if (peersDropped > 0 && _logger.IsTrace) TraceDroppedUselessPeers(peersDropped);
543:         }
544: 
545:         [MethodImpl(MethodImplOptions.NoInlining)]
546:         private void TraceAddingPeer(ISyncPeer syncPeer) =>
547:             _logger.Trace($"Adding sync peer {syncPeer.Node?.ToString("c"):hide}");
548: 
549:         [MethodImpl(MethodImplOptions.NoInlining)]
550:         private void TraceRemovingPeer(ISyncPeer syncPeer) =>
551:             _logger.Trace($"Removing sync peer {syncPeer.Node?.ToString("c"):hide}");
552: 
553:         [MethodImpl(MethodImplOptions.NoInlining)]
554:         private void TracePeerCount() =>
555:             _logger.Trace($"PeerCount: {PeerCount}, PriorityPeerCount: {PriorityPeerCount}");
556: 
557:         [MethodImpl(MethodImplOptions.NoInlining)]
558:         private void TraceAddingToRefreshQueue(ISyncPeer syncPeer) =>
559:             _logger.Trace($"Adding {syncPeer.Node?.ToString("c"):hide} to refresh queue");
560: 
561:         [MethodImpl(MethodImplOptions.NoInlining)]
562:         private void TraceRefreshedPeerInfo(ISyncPeer syncPeer) =>
563:             _logger.Trace($"Refreshed peer info for {syncPeer:hide}.");
564: 
565:         [MethodImpl(MethodImplOptions.NoInlining)]
566:         private void TraceDroppedUselessPeers(int peersDropped) =>
567:             _logger.Trace($"Dropped {peersDropped} useless peers");
568: 
569:         private int DropWorstPeer()
570:         {
571:             string? IsPeerWorstWithReason(PeerInfo currentPeer, PeerInfo toCompare)
572:             {
573:                 if (toCompare.HeadNumber < currentPeer.HeadNumber)
574:                 {
575:                     return "LOWEST NUMBER";
576:                 }
577: 
578:                 if (toCompare.TotalDifficulty is not null &&
579:                     currentPeer.TotalDifficulty is not null &&
580:                     toCompare.TotalDifficulty < currentPeer.TotalDifficulty)
581:                 {
582:                     return "LOWEST DIFFICULTY";
583:                 }
584: 
585:                 if ((_stats.GetOrAdd(toCompare.SyncPeer.Node).GetAverageTransferSpeed(TransferSpeedType.Latency) ?? long.MaxValue) >
586:                     (_stats.GetOrAdd(currentPeer.SyncPeer.Node).GetAverageTransferSpeed(TransferSpeedType.Latency) ?? long.MaxValue))
587:                 {
588:                     return "HIGHEST PING";
589:                 }
590: 
591:                 return null;
592:             }
593: 
594:             bool canDropPriorityPeer = PriorityPeerCount >= PriorityPeerMaxCount;
595: 
596:             PeerInfo? worstPeer = null;
597:             string? worstReason = "DEFAULT";
598: 
599:             foreach (PeerInfo peerInfo in DroppablePeers)
600:             {
601:                 if (peerInfo.SyncPeer.IsPriority && !canDropPriorityPeer)
602:                 {
603:                     continue;
604:                 }
605: 
606:                 worstPeer ??= peerInfo;
607: 
608:                 string? peerWorstReason = IsPeerWorstWithReason(worstPeer, peerInfo);
609:                 if (peerWorstReason is not null)
610:                 {
611:                     worstPeer = peerInfo;
612:                     worstReason = peerWorstReason;
613:                 }
614:             }
615: 
616:             if (worstPeer is null)
617:             {
618:                 return 0;
619:             }
620: 
621:             worstPeer.SyncPeer.Disconnect(DisconnectReason.DropWorstPeer, $"PEER REVIEW / {worstReason}");
622:             return 1;
```

## src/Nethermind/Nethermind.TxPool/TransactionExtensions.cs lines 18-22
```
18:     public static class TransactionExtensions
19:     {
20:         private static readonly long MaxSizeOfTxForBroadcast = 4.KiB; //4KB, as in Geth https://github.com/ethereum/go-ethereum/pull/27618
21:         private static readonly ITransactionSizeCalculator _transactionSizeCalculator = new NetworkTransactionSizeCalculator(TxDecoder.Instance);
22: 
```

## src/Nethermind/Nethermind.TxPool/TransactionExtensions.cs lines 146-149
```
146:                 : tx.MaxFeePerBlobGas < currentPricePerBlobGas;
147: 
148:         public static bool CanBeBroadcast(this Transaction tx) => !tx.CarriesBlobs && tx.GetLength() <= MaxSizeOfTxForBroadcast;
149: 
```

## src/Nethermind/Nethermind.TxPool/TxBroadcaster.cs lines 108-150
```
108: 
109:         public bool Broadcast(Transaction tx, bool isPersistent)
110:         {
111:             if (isPersistent)
112:             {
113:                 return StartBroadcast(tx);
114:             }
115: 
116:             BroadcastOnce(tx);
117: 
118:             return true;
119:         }
120: 
121:         private bool StartBroadcast(Transaction tx)
122:         {
123:             // broadcast local tx only if MaxFeePerGas is not lower than configurable percent of current base fee
124:             // (70% by default). Otherwise only add to persistent txs and broadcast when tx will be ready for inclusion
125: 
126:             if (tx is not null
127:                 && (tx.MaxFeePerGas >= _baseFeeThreshold || tx.IsFree()))
128:             {
129:                 Transaction broadcastTx = PrecomputeBlobAnnouncement(tx);
130:                 if (_persistentTxs.TryInsert(tx.Hash, broadcastTx, out Transaction? removed)
131:                     && removed?.Hash != tx.Hash)
132:                 {
133:                     NotifyPeersAboutLocalTx(broadcastTx);
134:                     return true;
135:                 }
136:             }
137: 
138:             return false;
139:         }
140: 
141:         private void BroadcastOnce(Transaction tx)
142:         {
143:             Transaction broadcastTx = PrecomputeBlobAnnouncement(tx);
144:             lock (_accumulatedTxsLock)
145:             {
146:                 _accumulatedTemporaryTxs.Add(broadcastTx);
147:             }
148:         }
149: 
150:         private static Transaction PrecomputeBlobAnnouncement(Transaction tx) =>
```

## src/Nethermind/Nethermind.TxPool/TxBroadcaster.cs lines 360-412
```
360:             }
361:         }
362: 
363:         private void TimerOnElapsed(object? sender, EventArgs args)
364:         {
365:             [MethodImpl(MethodImplOptions.AggressiveInlining)]
366:             void NotifyPeers()
367:             {
368:                 lock (_accumulatedTxsLock)
369:                 {
370:                     (_accumulatedTemporaryTxs, _txsToSend) = (_txsToSend, _accumulatedTemporaryTxs);
371:                 }
372: 
373:                 if (_logger.IsTrace) _logger.Trace($"Broadcasting transactions to all peers");
374: 
375:                 try
376:                 {
377:                     NotifyAllPeers(_txsToSend, false);
378:                 }
379:                 finally
380:                 {
381:                     _txsToSend.Reset();
382:                 }
383:             }
384: 
385:             try
386:             {
387:                 // Don't broadcast txs while producing a block as it
388:                 // allocates a lot and we want to minimize GCs at this time
389:                 // also head about to change which could change the filter results
390:                 if (!_headInfo.IsProcessingBlock)
391:                 {
392:                     NotifyPeers();
393:                 }
394:             }
395:             finally
396:             {
397:                 _timer.Enabled = true;
398:             }
399:         }
400: 
401:         private bool CanGossipTransactions => _txGossipPolicy.CanGossipTransactions;
402: 
403:         private void NotifyAllPeers(IList<Transaction> txs, bool sendFullTx)
404:         {
405:             if (!CanGossipTransactions || _peers.IsEmpty) return;
406: 
407:             using ArrayPoolListRef<Transaction> gossipable = GetGossipable(txs);
408:             foreach ((_, ITxPoolPeer peer) in _peers)
409:             {
410:                 Notify(peer, gossipable.AsSpan(), sendFullTx);
411:             }
412:         }
```

## src/Nethermind/Nethermind.TxPool/RetryCache.cs lines 20-35
```
20:     where TMessage : INew<TResourceId, TMessage>
21:     where TResourceId : struct, IEquatable<TResourceId>, IHash64bit<TResourceId>
22: {
23:     private const int DefaultTimeoutMs = 3500;
24:     private const int DefaultRequestingCacheSize = 1024;
25:     private const int DefaultMaxRetryRequests = 4;
26:     private const int DefaultMaxPendingResourcesPerHandler = 4096;
27:     private const int DefaultTrackedHandlerCapacity = 50;
28:     private const int DefaultExpiringQueueLimit = DefaultMaxPendingResourcesPerHandler * DefaultTrackedHandlerCapacity;
29:     internal const int DefaultOverflowRequestLimit = 500_000;
30:     private const int MaxRetryResourcesPerTick = 256;
31:     private const int MaxStaleQueueEntriesPerTick = 32_768;
32:     private const int AdmissionLockCount = 64;
33:     private const int MaxRetainedHandlerBags = 2048;
34: 
35:     private readonly int _timeoutMs;
```

## src/Nethermind/Nethermind.TxPool/ITxPoolConfig.cs lines 86-104
```
86:     ulong FrameTxWidthCap { get; set; }
87: 
88:     [ConfigItem(DefaultValue = "131072",
89:         Description = "The max number of cached hashes of already known transactions. Keep it well above `Size` + `PersistentBlobStorageSize`: a pooled transaction whose hash is evicted is fetched from peers again, and resubmitting it is rejected as an underpriced replacement. `0` disables the long-term cache, so hashes are only remembered until the next head.")]
90:     int HashCacheSize { get; set; }
91: 
92:     [ConfigItem(DefaultValue = "null",
93:         Description = "The max transaction gas allowed.")]
94: 
95:     ulong? GasLimit { get; set; }
96: 
97:     [ConfigItem(DefaultValue = "131072",
98:         Description = "The max transaction size allowed, in bytes.")]
99:     long? MaxTxSize { get; set; }
100: 
101:     [ConfigItem(DefaultValue = "1048576",
102:         Description = "The max blob transaction size allowed, excluding blobs, in bytes.")]
103:     long? MaxBlobTxSize { get; set; }
104: 
```

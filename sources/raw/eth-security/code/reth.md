# Code excerpts from paradigmxyz/reth at commit 856ba66e1478c880436355f80102a4c99a310180 (read 2026-11-27)

## crates/net/network-types/src/peers/reputation.rs lines 1-45
```
1: //! Peer reputation management
2: 
3: /// The default reputation of a peer
4: pub const DEFAULT_REPUTATION: Reputation = 0;
5: 
6: /// The minimal unit we're measuring reputation
7: const REPUTATION_UNIT: i32 = -1024;
8: 
9: /// The reputation value below which new connection from/to peers are rejected.
10: pub const BANNED_REPUTATION: i32 = 50 * REPUTATION_UNIT;
11: 
12: /// The reputation change to apply to a peer that dropped the connection.
13: const REMOTE_DISCONNECT_REPUTATION_CHANGE: i32 = 4 * REPUTATION_UNIT;
14: 
15: /// The reputation change to apply to a peer that we failed to connect to.
16: pub const FAILED_TO_CONNECT_REPUTATION_CHANGE: i32 = 25 * REPUTATION_UNIT;
17: 
18: /// The reputation change to apply to a peer that failed to respond in time.
19: const TIMEOUT_REPUTATION_CHANGE: i32 = 4 * REPUTATION_UNIT;
20: 
21: /// The reputation change to apply to a peer that sent a bad message.
22: const BAD_MESSAGE_REPUTATION_CHANGE: i32 = 16 * REPUTATION_UNIT;
23: 
24: /// The reputation change applies to a peer that has sent a transaction (full or hash) that we
25: /// already know about and have already previously received from that peer.
26: ///
27: /// Note: this appears to be quite common in practice, so by default this is 0, which doesn't
28: /// apply any changes to the peer's reputation, effectively ignoring it.
29: const ALREADY_SEEN_TRANSACTION_REPUTATION_CHANGE: i32 = 0;
30: 
31: /// The reputation change to apply to a peer which violates protocol rules: minimal reputation
32: const BAD_PROTOCOL_REPUTATION_CHANGE: i32 = i32::MIN;
33: 
34: /// The reputation change to apply to a peer that sent a bad announcement.
35: // todo: current value is a hint, needs to be set properly
36: const BAD_ANNOUNCEMENT_REPUTATION_CHANGE: i32 = REPUTATION_UNIT;
37: 
38: /// The maximum reputation change that can be applied to a trusted peer.
39: /// This is used to prevent a single bad message from a trusted peer to cause a significant change.
40: /// This gives a trusted peer more leeway when interacting with the node, which is useful for in
41: /// custom setups. By not setting this to `0` we still allow trusted peer penalization but less than
42: /// untrusted peers.
43: pub const MAX_TRUSTED_PEER_REPUTATION_CHANGE: Reputation = 2 * REPUTATION_UNIT;
44: 
45: /// Returns `true` if the given reputation is below the [`BANNED_REPUTATION`] threshold
```

## crates/net/network-types/src/peers/reputation.rs lines 173-188
```
173: impl Default for ReputationChangeWeights {
174:     fn default() -> Self {
175:         Self {
176:             bad_block: BAD_MESSAGE_REPUTATION_CHANGE,
177:             bad_transactions: BAD_MESSAGE_REPUTATION_CHANGE,
178:             already_seen_transactions: ALREADY_SEEN_TRANSACTION_REPUTATION_CHANGE,
179:             bad_message: BAD_MESSAGE_REPUTATION_CHANGE,
180:             timeout: TIMEOUT_REPUTATION_CHANGE,
181:             bad_protocol: BAD_PROTOCOL_REPUTATION_CHANGE,
182:             failed_to_connect: FAILED_TO_CONNECT_REPUTATION_CHANGE,
183:             dropped: REMOTE_DISCONNECT_REPUTATION_CHANGE,
184:             bad_announcement: BAD_ANNOUNCEMENT_REPUTATION_CHANGE,
185:         }
186:     }
187: }
188: 
```

## crates/net/network-types/src/peers/config.rs lines 10-30
```
10: #[cfg(feature = "serde")]
11: use jiff::fmt::serde::unsigned_duration::friendly::compact;
12: 
13: /// Maximum number of available slots for outbound sessions.
14: pub const DEFAULT_MAX_COUNT_PEERS_OUTBOUND: u32 = 100;
15: 
16: /// Maximum number of available slots for inbound sessions.
17: pub const DEFAULT_MAX_COUNT_PEERS_INBOUND: u32 = 30;
18: 
19: /// Maximum number of available slots for concurrent outgoing dials.
20: ///
21: /// This restricts how many outbound dials can be performed concurrently.
22: pub const DEFAULT_MAX_COUNT_CONCURRENT_OUTBOUND_DIALS: usize = 30;
23: 
24: /// A temporary timeout for ips on incoming connection attempts.
25: pub const INBOUND_IP_THROTTLE_DURATION: Duration = Duration::from_secs(30);
26: 
27: /// The durations to use when a backoff should be applied to a peer.
28: ///
29: /// See also [`BackoffKind`].
30: #[derive(Debug, Clone, Copy, PartialEq, Eq)]
```

## crates/net/network-types/src/peers/config.rs lines 78-125
```
78:     }
79: }
80: 
81: impl Default for PeerBackoffDurations {
82:     fn default() -> Self {
83:         Self {
84:             low: Duration::from_secs(30),
85:             // 3min
86:             medium: Duration::from_secs(60 * 3),
87:             // 15min
88:             high: Duration::from_secs(60 * 15),
89:             // 1h
90:             max: Duration::from_secs(60 * 60),
91:         }
92:     }
93: }
94: 
95: /// Tracks stats about connected nodes
96: #[derive(Debug, Clone, PartialEq, Eq)]
97: #[cfg_attr(feature = "serde", derive(serde::Serialize, serde::Deserialize), serde(default))]
98: pub struct ConnectionsConfig {
99:     /// Maximum allowed outbound connections. Trusted peers are dialed regardless.
100:     pub max_outbound: usize,
101:     /// Maximum allowed inbound connections.
102:     pub max_inbound: usize,
103:     /// Maximum allowed concurrent outbound dials.
104:     #[cfg_attr(feature = "serde", serde(default))]
105:     pub max_concurrent_outbound_dials: usize,
106: }
107: 
108: impl Default for ConnectionsConfig {
109:     fn default() -> Self {
110:         Self {
111:             max_outbound: DEFAULT_MAX_COUNT_PEERS_OUTBOUND as usize,
112:             max_inbound: DEFAULT_MAX_COUNT_PEERS_INBOUND as usize,
113:             max_concurrent_outbound_dials: DEFAULT_MAX_COUNT_CONCURRENT_OUTBOUND_DIALS,
114:         }
115:     }
116: }
117: 
118: /// Default mean interval for the jittered peer rotation timer.
119: ///
120: /// The actual fire interval is uniformly random in `[mean * 3/5, mean * 7/5]`. With the default
121: /// of 5 minutes that gives a `[3 min, 7 min]` range, matching geth's peer dropper.
122: pub const DEFAULT_PEER_ROTATION_INTERVAL: Duration = Duration::from_mins(5);
123: 
124: /// Minimum connection uptime before a peer is eligible for rotation eviction.
125: pub const PEER_ROTATION_MIN_UPTIME: Duration = Duration::from_mins(10);
```

## crates/net/network-types/src/peers/config.rs lines 150-215
```
150:     ///
151:     /// Note: this does not apply to trusted peers.
152:     pub max_backoff_count: u8,
153:     /// Basic nodes to connect to.
154:     #[cfg_attr(feature = "serde", serde(skip))]
155:     pub basic_nodes: HashSet<NodeRecord>,
156:     /// Peers restored from a previous run, containing richer metadata than basic nodes.
157:     #[cfg_attr(feature = "serde", serde(skip))]
158:     pub persisted_peers: Vec<PersistedPeerInfo>,
159:     /// How long to ban bad peers.
160:     #[cfg_attr(feature = "serde", serde(with = "compact::required"))]
161:     pub ban_duration: Duration,
162:     /// Restrictions on `PeerIds` and Ips.
163:     #[cfg_attr(feature = "serde", serde(skip))]
164:     pub ban_list: BanList,
165:     /// Restrictions on connections.
166:     pub connection_info: ConnectionsConfig,
167:     /// How to weigh reputation changes.
168:     pub reputation_weights: ReputationChangeWeights,
169:     /// How long to backoff peers that we are failed to connect to for non-fatal reasons.
170:     ///
171:     /// The backoff duration increases with number of backoff attempts.
172:     pub backoff_durations: PeerBackoffDurations,
173:     /// How long to temporarily ban ips on incoming connection attempts.
174:     ///
175:     /// This acts as an IP based rate limit.
176:     #[cfg_attr(feature = "serde", serde(default, with = "compact::required"))]
177:     pub incoming_ip_throttle_duration: Duration,
178:     /// IP address filter for restricting network connections to specific IP ranges.
179:     ///
180:     /// Similar to geth's --netrestrict flag. If configured, only connections to/from
181:     /// IPs within the specified CIDR ranges will be allowed.
182:     #[cfg_attr(feature = "serde", serde(skip))]
183:     pub ip_filter: IpFilter,
184:     /// If true, discovered peers without a confirmed ENR [`ForkId`](alloy_eip2124::ForkId)
185:     /// (EIP-868) will not be added to the peer set until their fork ID is verified.
186:     ///
187:     /// This filters out peers from other networks that pollute the discovery table.
188:     pub enforce_enr_fork_id: bool,
189:     /// How often to rotate a random non-protected peer (inbound or outbound) to open a slot for
190:     /// new nodes. Set to `None` to disable rotation.
191:     #[cfg_attr(feature = "serde", serde(default, with = "compact::optional"))]
192:     pub peer_rotation_interval: Option<Duration>,
193: }
194: 
195: impl Default for PeersConfig {
196:     fn default() -> Self {
197:         Self {
198:             refill_slots_interval: Duration::from_millis(5_000),
199:             connection_info: Default::default(),
200:             reputation_weights: Default::default(),
201:             ban_list: Default::default(),
202:             // Ban peers for 12h
203:             ban_duration: Duration::from_secs(60 * 60 * 12),
204:             backoff_durations: Default::default(),
205:             trusted_nodes: Default::default(),
206:             trusted_nodes_only: false,
207:             trusted_nodes_resolution_interval: Duration::from_secs(60 * 60),
208:             basic_nodes: Default::default(),
209:             persisted_peers: Default::default(),
210:             max_backoff_count: 5,
211:             incoming_ip_throttle_duration: INBOUND_IP_THROTTLE_DURATION,
212:             ip_filter: IpFilter::default(),
213:             enforce_enr_fork_id: false,
214:             peer_rotation_interval: Some(DEFAULT_PEER_ROTATION_INTERVAL),
215:         }
```

## crates/net/network-types/src/session/config.rs lines 1-30
```
1: //! Configuration types for peer sessions manager.
2: 
3: use crate::peers::config::{DEFAULT_MAX_COUNT_PEERS_INBOUND, DEFAULT_MAX_COUNT_PEERS_OUTBOUND};
4: use std::time::Duration;
5: 
6: /// Default request timeout for a single request.
7: ///
8: /// This represents the amount of time we wait for a response until we consider it timed out.
9: pub const INITIAL_REQUEST_TIMEOUT: Duration = Duration::from_secs(20);
10: 
11: /// Default timeout after which a pending session attempt is considered failed.
12: pub const PENDING_SESSION_TIMEOUT: Duration = Duration::from_secs(20);
13: 
14: /// Default timeout after which we'll consider the peer to be in violation of the protocol.
15: ///
16: /// This is the time a peer has to answer a response.
17: pub const PROTOCOL_BREACH_REQUEST_TIMEOUT: Duration = Duration::from_secs(2 * 60);
18: 
19: /// The default maximum number of peers.
20: const DEFAULT_MAX_PEERS: usize =
21:     DEFAULT_MAX_COUNT_PEERS_OUTBOUND as usize + DEFAULT_MAX_COUNT_PEERS_INBOUND as usize;
22: 
23: /// The default session event buffer size.
24: ///
25: /// The actual capacity of the event channel will be `buffer + num sessions`.
26: /// With maxed out peers, this will allow for 3 messages per session (average)
27: const DEFAULT_SESSION_EVENT_BUFFER_SIZE: usize = DEFAULT_MAX_PEERS * 2;
28: 
29: /// Configuration options for peer session management.
30: #[derive(Debug, Clone, PartialEq, Eq)]
```

## crates/net/network/src/transactions/constants.rs lines 1-150
```
1: /* ==================== BROADCAST ==================== */
2: 
3: pub use reth_eth_wire_types::SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE;
4: 
5: /// Default soft limit for the byte size of a [`Transactions`](reth_eth_wire::Transactions)
6: /// broadcast message.
7: ///
8: /// Default is 128 KiB.
9: pub const DEFAULT_SOFT_LIMIT_BYTE_SIZE_TRANSACTIONS_BROADCAST_MESSAGE: usize = 128 * 1024;
10: 
11: /* ================ REQUEST-RESPONSE ================ */
12: 
13: /// Recommended soft limit for the number of hashes in a
14: /// [`GetPooledTransactions`](reth_eth_wire::GetPooledTransactions) request.
15: ///
16: /// Spec'd at 256 hashes (8 KiB).
17: ///
18: /// <https://github.com/ethereum/devp2p/blob/master/caps/eth.md#getpooledtransactions-0x09>
19: pub const SOFT_LIMIT_COUNT_HASHES_IN_GET_POOLED_TRANSACTIONS_REQUEST: usize = 256;
20: 
21: /// Soft limit for the byte size of a [`PooledTransactions`](reth_eth_wire::PooledTransactions)
22: /// response on assembling a [`GetPooledTransactions`](reth_eth_wire::GetPooledTransactions)
23: /// request.
24: ///
25: /// Spec'd at 2 MiB.
26: ///
27: /// <https://github.com/ethereum/devp2p/blob/master/caps/eth.md#protocol-messages>.
28: pub const SOFT_LIMIT_BYTE_SIZE_POOLED_TRANSACTIONS_RESPONSE: usize = 2 * 1024 * 1024;
29: 
30: /// Constants used by [`TransactionsManager`](super::TransactionsManager).
31: pub mod tx_manager {
32:     use super::SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE;
33: 
34:     /// Default limit for number of transactions to keep track of for a single peer.
35:     ///
36:     /// Default is 320 transaction hashes.
37:     pub const DEFAULT_MAX_COUNT_TRANSACTIONS_SEEN_BY_PEER: u32 = 10 * 1024 / 32;
38: 
39:     /// Default maximum pending pool imports to tolerate.
40:     ///
41:     /// Default is equivalent to the number of hashes in one full announcement, which is spec'd at
42:     /// 4096 hashes, so 4096 pending pool imports.
43:     pub const DEFAULT_MAX_COUNT_PENDING_POOL_IMPORTS: usize =
44:         SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE;
45: 
46:     /// Default maximum encoded byte size of pending pool imports to tolerate, including blob
47:     /// sidecars.
48:     ///
49:     /// Default is 256 MiB, which holds about 320 transactions carrying six blobs each.
50:     pub const DEFAULT_MAX_BYTE_SIZE_PENDING_POOL_IMPORTS: usize = 256 * 1024 * 1024;
51: 
52:     /// Default limit for number of bad imports to keep track of.
53:     ///
54:     /// Default is 100 KiB, i.e. 3 200 transaction hashes.
55:     pub const DEFAULT_MAX_COUNT_BAD_IMPORTS: u32 = 100 * 1024 / 32;
56: 
57:     /// Default memory limit (in bytes) for the channel between
58:     /// [`NetworkManager`](crate::NetworkManager) and
59:     /// [`TransactionsManager`](crate::transactions::TransactionsManager).
60:     ///
61:     /// Caps the total in-flight bytes of `NetworkTransactionEvent`s buffered between the two
62:     /// tasks. When the budget is exhausted, new events are dropped (see metric
63:     /// `total_dropped_tx_events_at_full_capacity`).
64:     pub const DEFAULT_TX_MANAGER_CHANNEL_MEMORY_LIMIT_BYTES: usize = 1024 * 1024 * 1024;
65: }
66: 
67: /// Constants used by [`TransactionFetcher`](super::TransactionFetcher).
68: pub mod tx_fetcher {
69:     use super::{
70:         SOFT_LIMIT_BYTE_SIZE_POOLED_TRANSACTIONS_RESPONSE,
71:         SOFT_LIMIT_COUNT_HASHES_IN_GET_POOLED_TRANSACTIONS_REQUEST,
72:         SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE,
73:     };
74:     use reth_network_types::peers::config::{
75:         DEFAULT_MAX_COUNT_PEERS_INBOUND, DEFAULT_MAX_COUNT_PEERS_OUTBOUND,
76:     };
77: 
78:     /// Default soft limit for the byte size of the expected
79:     /// [`PooledTransactions`](reth_eth_wire::PooledTransactions) response when packing a
80:     /// [`GetPooledTransactions`](reth_eth_wire::GetPooledTransactions) request. This is much
81:     /// smaller than the 2 MiB [`SOFT_LIMIT_BYTE_SIZE_POOLED_TRANSACTIONS_RESPONSE`] applied when
82:     /// assembling a response, so that a single request fetches at most about one blob transaction
83:     /// and doesn't hog the connection to a peer.
84:     ///
85:     /// Default is 128 KiB.
86:     pub const DEFAULT_SOFT_LIMIT_BYTE_SIZE_POOLED_TRANSACTIONS_RESP_ON_PACK_GET_POOLED_TRANSACTIONS_REQ: usize = 128 * 1024;
87: 
88:     /// Default maximum number of concurrent
89:     /// [`GetPooledTransactions`](reth_eth_wire::GetPooledTransactions) requests.
90:     ///
91:     /// Default is the sum of [`DEFAULT_MAX_COUNT_PEERS_INBOUND`] and
92:     /// [`DEFAULT_MAX_COUNT_PEERS_OUTBOUND`], which default to 30 and 100 peers respectively, so
93:     /// 130 requests.
94:     pub const DEFAULT_MAX_COUNT_CONCURRENT_REQUESTS: u32 =
95:         DEFAULT_MAX_COUNT_PEERS_INBOUND + DEFAULT_MAX_COUNT_PEERS_OUTBOUND;
96: 
97:     /// Default maximum number of concurrent
98:     /// [`GetPooledTransactions`](reth_eth_wire::GetPooledTransactions) requests per peer.
99:     ///
100:     /// Default is 1 request. With a single request at a time, the hashes a peer failed to deliver
101:     /// are known as soon as its response arrives and can be rescheduled immediately.
102:     pub const DEFAULT_MAX_COUNT_CONCURRENT_REQUESTS_PER_PEER: u8 = 1;
103: 
104:     /// Default maximum number of announced transaction hashes to keep track of, pending and
105:     /// inflight. Once reached, the peer tracking the most hashes gives up its oldest pending
106:     /// hash for a newly announced one.
107:     ///
108:     /// Default is 100 times the [`SOFT_LIMIT_COUNT_HASHES_IN_GET_POOLED_TRANSACTIONS_REQUEST`],
109:     /// which is 256 hashes, so 25 600 hashes.
110:     pub const DEFAULT_MAX_CAPACITY_CACHE_PENDING_FETCH: u32 =
111:         100 * SOFT_LIMIT_COUNT_HASHES_IN_GET_POOLED_TRANSACTIONS_REQUEST as u32;
112: 
113:     /// Default maximum number of tracked hashes a single peer can be a candidate for. Bounds the
114:     /// memory a single peer can occupy in the fetcher with its announcements.
115:     ///
116:     /// Default is one full announcement,
117:     /// [`SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE`], so 4096 hashes.
118:     pub const DEFAULT_MAX_COUNT_ANNOUNCED_HASHES_PER_PEER: u32 =
119:         SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE as u32;
120: 
121:     /// Maximum number of peers remembered as candidates for a single hash. The first eager
122:     /// sources are retained while later announcements replace the oldest fallback sources.
123:     ///
124:     /// Default is 8 peers.
125:     pub const MAX_COUNT_CANDIDATE_PEERS_PER_HASH: usize = 8;
126: 
127:     /// Maximum fetch attempts for a single hash, independent of candidate storage capacity.
128:     pub const MAX_FETCH_ATTEMPTS_PER_HASH: usize = 16;
129: 
130:     /// Number of candidates a hash is queued for right away. The remaining candidates only get
131:     /// the hash queued once one of these failed to deliver it, which keeps late announcements
132:     /// cheap while a hash is not given up on when its first announcers fail.
133:     ///
134:     /// Default is half of [`MAX_COUNT_CANDIDATE_PEERS_PER_HASH`], so 4 peers.
135:     pub const MAX_COUNT_EAGER_CANDIDATE_PEERS_PER_HASH: usize =
136:         MAX_COUNT_CANDIDATE_PEERS_PER_HASH / 2;
137: 
138:     /// Assumed byte size of a transaction whose size wasn't announced, used when packing
139:     /// requests.
140:     ///
141:     /// Default is [`SOFT_LIMIT_BYTE_SIZE_POOLED_TRANSACTIONS_RESPONSE`], which defaults to 2 MiB,
142:     /// divided by [`SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE`], which
143:     /// is spec'd at 4096 hashes, so 512 bytes.
144:     pub const AVERAGE_BYTE_SIZE_TX_ENCODED: usize =
145:         SOFT_LIMIT_BYTE_SIZE_POOLED_TRANSACTIONS_RESPONSE /
146:             SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE;
147: }
```

## crates/net/network/src/transactions/config.rs lines 85-105
```
85: /// Determines how new pending transactions are propagated to other peers in full.
86: #[derive(Debug, Clone, Copy, Default, PartialEq, Eq)]
87: #[cfg_attr(feature = "serde", derive(serde::Serialize, serde::Deserialize))]
88: pub enum TransactionPropagationMode {
89:     /// Send full transactions to sqrt of current peers.
90:     #[default]
91:     Sqrt,
92:     /// Always send transactions in full.
93:     All,
94:     /// Send full transactions to a maximum number of peers
95:     Max(usize),
96: }
97: 
98: impl TransactionPropagationMode {
99:     /// Returns the number of peers full transactions should be propagated to.
100:     pub(crate) fn full_peer_count(&self, peer_count: usize) -> usize {
101:         match self {
102:             Self::Sqrt => (peer_count as f64).sqrt().round() as usize,
103:             Self::All => peer_count,
104:             Self::Max(max) => peer_count.min(*max),
105:         }
```

## crates/net/network/src/transactions/config.rs lines 325-385
```
325: /// particularly concerning transaction types and other announcement metadata.
326: pub trait AnnouncementFilteringPolicy<N: NetworkPrimitives>:
327:     Send + Sync + Unpin + fmt::Debug + 'static
328: {
329:     /// Decides how to handle a transaction announcement based on its type, hash, and size.
330:     fn decide_on_announcement(&self, ty: u8, hash: &B256, size: usize) -> AnnouncementAcceptance;
331: }
332: 
333: /// A generic `AnnouncementFilteringPolicy` that enforces strict validation
334: /// of transaction type based on a generic type `T`.
335: #[derive(Debug, Clone, Default)]
336: #[non_exhaustive]
337: pub struct TypedStrictFilter;
338: 
339: impl<N: NetworkPrimitives> AnnouncementFilteringPolicy<N> for TypedStrictFilter {
340:     fn decide_on_announcement(&self, ty: u8, hash: &B256, size: usize) -> AnnouncementAcceptance {
341:         if N::PooledTransaction::is_type(ty) {
342:             AnnouncementAcceptance::Accept
343:         } else {
344:             tracing::trace!(target: "net::tx::policy::strict_typed",
345:                 %ty,
346:                 %size,
347:                 %hash,
348:                 "Invalid or unrecognized transaction type byte. Rejecting entry and recommending peer penalization."
349:             );
350:             AnnouncementAcceptance::Reject { penalize_peer: true }
351:         }
352:     }
353: }
354: 
355: /// Type alias for a `TypedStrictFilter`. This is the default strict announcement filter.
356: pub type StrictEthAnnouncementFilter = TypedStrictFilter;
357: 
358: /// An [`AnnouncementFilteringPolicy`] that permissively handles unknown type bytes
359: /// based on a given type `T` using `T::try_from(u8)`.
360: ///
361: /// If `T::try_from(ty)` succeeds, the announcement is accepted. Otherwise, it's ignored.
362: #[derive(Debug, Clone, Default)]
363: #[non_exhaustive]
364: pub struct TypedRelaxedFilter;
365: 
366: impl<N: NetworkPrimitives> AnnouncementFilteringPolicy<N> for TypedRelaxedFilter {
367:     fn decide_on_announcement(&self, ty: u8, hash: &B256, size: usize) -> AnnouncementAcceptance {
368:         if N::PooledTransaction::is_type(ty) {
369:             AnnouncementAcceptance::Accept
370:         } else {
371:             tracing::trace!(target: "net::tx::policy::relaxed_typed",
372:                 %ty,
373:                 %size,
374:                 %hash,
375:                 "Unknown transaction type byte. Ignoring entry."
376:             );
377:             AnnouncementAcceptance::Ignore
378:         }
379:     }
380: }
381: 
382: /// Type alias for `TypedRelaxedFilter`. This filter accepts known Ethereum transaction types and
383: /// ignores unknown ones without penalizing the peer.
384: pub type RelaxedEthAnnouncementFilter = TypedRelaxedFilter;
385: 
```

## crates/net/network/src/transactions/mod.rs lines 595-655
```
595:     /// - chain id mismatch
596:     /// - old legacy chain id
597:     /// - tx type not supported
598:     ///
599:     /// (and additionally for blobs txns...)
600:     ///
601:     /// - no blobs
602:     /// - too many blobs
603:     /// - invalid kzg proof
604:     /// - kzg error
605:     /// - not blob transaction (tx type mismatch)
606:     /// - wrong versioned kzg commitment hash
607:     fn on_bad_import(&mut self, err: PoolError) {
608:         let peers = self.transactions_by_peers.remove(&err.hash);
609: 
610:         if err.is_bad_blob_sidecar() {
611:             // Blob sidecar errors: penalize but do NOT cache the hash as bad.
612:             // The transaction may be valid — only the sidecar from this peer was wrong.
613:             // Using regular penalties means repeated offenders still get disconnected.
614:             //
615:             // Eth/72 peers cannot reach this path with an elided sidecar: their blob
616:             // transactions are dropped before import in `import_transactions`, so any sidecar
617:             // failure here means actual blob data failed validation.
618:             if let Some(peers) = peers {
619:                 for peer_id in peers {
620:                     self.report_peer_bad_transactions(peer_id);
621:                 }
622:             }
623:             return
624:         }
625: 
626:         // if we're _currently_ syncing, we ignore a bad transaction
627:         if !err.is_bad_transaction() || self.network.is_syncing() {
628:             return
629:         }
630:         // otherwise we penalize the peer that sent the bad transaction, with the assumption that
631:         // the peer should have known that this transaction is bad (e.g. violating consensus rules)
632:         if let Some(peers) = peers {
633:             for peer_id in peers {
634:                 self.report_peer_bad_transactions(peer_id);
635:             }
636:         }
637:         self.metrics.bad_imports.increment(1);
638:         self.bad_imports.insert(err.hash);
639:     }
640: 
641:     fn on_request_error(&self, peer_id: PeerId, req_err: RequestError) {
642:         let kind = match req_err {
643:             RequestError::UnsupportedCapability => ReputationChangeKind::BadProtocol,
644:             RequestError::Timeout => ReputationChangeKind::Timeout,
645:             RequestError::ChannelClosed | RequestError::ConnectionDropped => {
646:                 // peer is already disconnected
647:                 return
648:             }
649:             RequestError::BadResponse => return self.report_peer_bad_transactions(peer_id),
650:             RequestError::InvalidRequest => return,
651:         };
652:         self.report_peer(peer_id, kind);
653:     }
654: 
655:     #[inline]
```

## crates/net/network/src/transactions/mod.rs lines 715-810
```
715:                 ?msg,
716:                 "discarding announcement from inactive peer"
717:             );
718: 
719:             return
720:         };
721:         let client = peer.client_version.clone();
722: 
723:         if msg.is_empty() {
724:             self.report_peer(peer_id, ReputationChangeKind::BadAnnouncement);
725:             return
726:         }
727: 
728:         let Ok(mut announcement) =
729:             TransactionAnnouncement::from_message(&msg, &mut self.announcement_hashes)
730:         else {
731:             self.report_peer(peer_id, ReputationChangeKind::BadAnnouncement);
732:             return
733:         };
734:         let has_duplicates = announcement.len() != msg.len();
735: 
736:         // keep track of the transactions the peer knows
737:         let count_txns_already_seen_by_peer =
738:             msg.iter_hashes().filter(|hash| !peer.seen_transactions.insert(**hash)).count();
739:         drop(msg);
740:         if count_txns_already_seen_by_peer > 0 {
741:             // this may occur if transactions are sent or announced to a peer, at the same time as
742:             // the peer sends/announces those hashes to us. this is because, marking
743:             // txns as seen by a peer is done optimistically upon sending them to the
744:             // peer.
745:             self.metrics.messages_with_hashes_already_seen_by_peer.increment(1);
746:             self.metrics
747:                 .occurrences_hash_already_seen_by_peer
748:                 .increment(count_txns_already_seen_by_peer as u64);
749: 
750:             trace!(target: "net::tx",
751:                 %count_txns_already_seen_by_peer,
752:                 peer_id=format!("{peer_id:#}"),
753:                 ?client,
754:                 "Peer sent hashes that have already been marked as seen by peer"
755:             );
756: 
757:             self.report_already_seen(peer_id);
758:         }
759: 
760:         if has_duplicates {
761:             self.report_peer(peer_id, ReputationChangeKind::BadAnnouncement);
762:         }
763: 
764:         // Exclude pending imports and known bad transactions before counting types and applying
765:         // policy. These cheap checks shrink the batch before acquiring the pool lock.
766:         let mut should_report_peer = false;
767:         let mut tx_types_counter = TxTypesCounter::default();
768:         let has_eth68_metadata = announcement.version().has_eth68_metadata();
769: 
770:         announcement.retain(|tx| {
771:             if self.transactions_by_peers.contains_key(&tx.hash) ||
772:                 self.bad_imports.contains(&tx.hash)
773:             {
774:                 return false
775:             }
776:             let (ty_byte, size_val) = tx.metadata.map_or((0, 0), |metadata| {
777:                 match TxType::try_from(metadata.tx_type) {
778:                     Ok(tx_type) => tx_types_counter.increase_by_tx_type(tx_type),
779:                     Err(_) => tx_types_counter.increase_other(),
780:                 }
781:                 (metadata.tx_type, metadata.size)
782:             });
783: 
784:             let decision = self
785:                 .policies
786:                 .announcement_filter()
787:                 .decide_on_announcement(ty_byte, &tx.hash, size_val);
788: 
789:             match decision {
790:                 AnnouncementAcceptance::Accept => true,
791:                 AnnouncementAcceptance::Ignore => false,
792:                 AnnouncementAcceptance::Reject { penalize_peer } => {
793:                     if penalize_peer {
794:                         should_report_peer = true;
795:                     }
796:                     false
797:                 }
798:             }
799:         });
800: 
801:         if has_eth68_metadata {
802:             self.announced_tx_types_metrics.update_eth68_announcement_metrics(tx_types_counter);
803:         }
804: 
805:         if should_report_peer {
806:             self.report_peer(peer_id, ReputationChangeKind::BadAnnouncement);
807:         }
808: 
809:         // Filter out hashes already in the pool.
810:         //
```

## crates/net/network/src/transactions/mod.rs lines 1158-1172
```
1158:                 return
1159:             }
1160: 
1161:             let limit = GetPooledTransactionLimit::ResponseSizeSoftLimit(
1162:                 self.config
1163:                     .transaction_fetcher_config
1164:                     .soft_limit_byte_size_pooled_transactions_response,
1165:             );
1166:             // serve at most the soft limit of hashes, partial responses are allowed
1167:             request.0.truncate(SOFT_LIMIT_COUNT_HASHES_IN_GET_POOLED_TRANSACTIONS_REQUEST);
1168:             // eth/72 peers fetch blobs with `GetCells`.
1169:             let transactions = if peer.version.is_eth72_or_newer() {
1170:                 self.pool.get_pooled_transaction_elements_without_blobs(request.0, limit)
1171:             } else {
1172:                 self.pool.get_pooled_transaction_elements(request.0, limit)
```

## crates/net/network/src/transactions/mod.rs lines 1335-1360
```
1335:                 if !self.accepts_incoming_from(&peer_id) {
1336:                     trace!(target: "net::tx", peer_id=format!("{peer_id:#}"), policy=?self.config.ingress_policy, "Ignoring full transactions from peer blocked by ingress policy");
1337:                     return;
1338:                 }
1339: 
1340:                 // ensure we didn't receive any blob transactions as these are disallowed to be
1341:                 // broadcasted in full
1342: 
1343:                 let has_blob_txs = msg.has_eip4844();
1344: 
1345:                 let non_blob_txs = msg
1346:                     .into_iter()
1347:                     .map(N::PooledTransaction::try_from)
1348:                     .filter_map(Result::ok)
1349:                     .collect();
1350: 
1351:                 self.import_transactions(peer_id, non_blob_txs, TransactionSource::Broadcast);
1352: 
1353:                 if has_blob_txs {
1354:                     debug!(target: "net::tx", ?peer_id, "received bad full blob transaction broadcast");
1355:                     self.report_peer_bad_transactions(peer_id);
1356:                 }
1357:             }
1358:             NetworkTransactionEvent::IncomingPooledTransactionHashes { peer_id, msg } => {
1359:                 if !self.accepts_incoming_from(&peer_id) {
1360:                     trace!(target: "net::tx", peer_id=format!("{peer_id:#}"), policy=?self.config.ingress_policy, "Ignoring transaction hashes from peer blocked by ingress policy");
```

## crates/net/network/src/transactions/mod.rs lines 1448-1465
```
1448: 
1449:         // Eth/72 and later `PooledTransactions` responses elide blob payloads from type 3
1450:         // transactions per EIP-8070, so their sidecars can never validate. Drop them before
1451:         // touching the pool; geth equivalently diverts these bodies into a buffer that is
1452:         // completed with cells fetched via `GetCells`, which is not implemented yet.
1453:         if version >= EthVersion::Eth72 {
1454:             let len_before = transactions.len();
1455:             transactions.retain(|tx| !tx.is_eip4844());
1456:             let dropped = len_before - transactions.len();
1457:             if dropped > 0 {
1458:                 trace!(target: "net::tx",
1459:                     peer_id=format!("{peer_id:#}"),
1460:                     dropped,
1461:                     "dropped blob transactions from sparse blobpool response, cell fetching not implemented"
1462:                 );
1463:             }
1464:         }
1465: 
```

## crates/net/network/src/transactions/mod.rs lines 2060-2090
```
2060:     /// exceed the soft maximum target byte size. The limit is soft, meaning if one single
2061:     /// transaction goes over the limit, it will be broadcasted in its own [`Transactions`]
2062:     /// message. The same pattern is followed in filling a [`GetPooledTransactions`] request in
2063:     /// [`TransactionFetcher::dispatch`].
2064:     ///
2065:     /// If the transaction is unsuitable for broadcast or would exceed the softlimit, it is appended
2066:     /// to list of pooled transactions, (e.g. 4844 transactions).
2067:     /// See also [`SignedTransaction::is_broadcastable_in_full`].
2068:     fn push(&mut self, transaction: &PropagateTransaction) {
2069:         // Do not send full 4844 transaction hashes to peers.
2070:         //
2071:         //  Nodes MUST NOT automatically broadcast blob transactions to their peers.
2072:         //  Instead, those transactions are only announced using
2073:         //  `NewPooledTransactionHashes` messages, and can then be manually requested
2074:         //  via `GetPooledTransactions`.
2075:         //
2076:         // From: <https://eips.ethereum.org/EIPS/eip-4844#networking>
2077:         if !transaction.is_broadcastable_in_full() {
2078:             self.pooled.push(transaction);
2079:             return
2080:         }
2081: 
2082:         let new_size = self.total_size + transaction.propagation_size();
2083:         if new_size > DEFAULT_SOFT_LIMIT_BYTE_SIZE_TRANSACTIONS_BROADCAST_MESSAGE &&
2084:             self.total_size > 0
2085:         {
2086:             // transaction does not fit into the message
2087:             self.pooled.push(transaction);
2088:             return
2089:         }
2090: 
```

## crates/net/network/src/transactions/fetcher.rs lines 1-50
```
1: //! Fetches transactions that peers announced with `NewPooledTransactionHashes`.
2: //!
3: //! The [`TransactionFetcher`] tracks every announced hash that is not known yet, together with the
4: //! peers that announced it, and turns those announcements into `GetPooledTransactions` requests.
5: //!
6: //! # Model
7: //!
8: //! Every tracked hash is in exactly one of two states:
9: //!
10: //! - _pending_: waiting for one of the peers that announced it, its _candidates_, to become idle
11: //! - _fetching_: part of exactly one inflight request
12: //!
13: //! A hash remembers the peers that announced it as candidates. Each peer keeps a FIFO queue of
14: //! hashes to request, and the first peers to announce a hash get it queued right away. Later
15: //! announcers are only remembered, so that a hash is not given up on when the first announcers
16: //! fail to deliver it, without costing a queue entry per announcement. A request for an idle peer
17: //! is built by draining its queue in the order the announcements were processed, skipping hashes
18: //! that are being fetched from another peer or are not tracked anymore, until the request is
19: //! full. Packing a request is therefore proportional to the request size and independent of the
20: //! total number of pending hashes. FIFO refers to the fetcher's input order; callers may
21: //! reorder or deduplicate hashes within a wire announcement.
22: //!
23: //! When a request resolves, delivered hashes are dropped from tracking. Undelivered hashes go back
24: //! to pending and are queued for their remaining candidates, most recent announcers first, or are
25: //! dropped if none remain. The responding peer is dropped as a candidate for every undelivered
26: //! hash that precedes the last delivered hash of the request, treating it as skipped, and for
27: //! all requested hashes if the response was empty or the request failed.
28: //! Undelivered hashes after the last delivered hash keep the peer as a candidate only if it
29: //! delivered at least half of the request, treating that tail as potentially truncated. This is
30: //! a retry heuristic: transaction counts do not establish whether the response reached a byte
31: //! limit. Requiring half the request limits repeated low-progress retries. A dropped peer's later
32: //! announcements of the hash are ignored while it is tracked, so it cannot take retries from
33: //! candidates that were not asked yet.
34: //!
35: //! Request timeouts are enforced by the peer's session, which resolves the request with
36: //! [`RequestError::Timeout`], so the fetcher does not run any timers. A first timeout is retried
37: //! once when the responding peer is the only remaining source; otherwise another source is tried.
38: //!
39: //! # Bounds
40: //!
41: //! - a configurable number of inflight requests per peer, one by default, and a global inflight
42: //!   request limit
43: //! - a per peer limit on the number of tracked hashes it is a candidate for, so a single peer
44: //!   cannot flood the fetcher with announcements
45: //! - a global limit on the number of tracked hashes, at which the peer tracking the most hashes
46: //!   gives up its oldest pending hash, so a group of peers flooding the fetcher evicts its own
47: //!   hashes rather than everyone else's
48: //! - a fixed number of candidates per hash and a separate fetch-attempt limit, so remembering
49: //!   recent fallback sources does not allow unlimited retries
50: 
```

## crates/net/network/src/transactions/fetcher.rs lines 830-855
```
830:         self.mark_ready(key, QueuePosition::Back);
831: 
832:         match outcome {
833:             Ok((transactions, unsolicited)) => {
834:                 if unsolicited > 0 {
835:                     self.metrics.unsolicited_transactions.increment(unsolicited as u64);
836:                     trace!(target: "net::tx",
837:                         peer_id=format!("{peer_id:#}"),
838:                         unsolicited,
839:                         "received transactions in `PooledTransactions` response that weren't requested"
840:                     );
841:                 }
842:                 if !transactions.is_empty() {
843:                     self.metrics.fetched_transactions.increment(transactions.len() as u64);
844:                     FetchEvent::TransactionsFetched {
845:                         peer_id,
846:                         version,
847:                         client_version,
848:                         transactions,
849:                         report_peer: unsolicited > 0,
850:                     }
851:                 } else if unsolicited > 0 {
852:                     // the peer only sent transactions we didn't ask for
853:                     FetchEvent::FetchError { peer_id, error: RequestError::BadResponse }
854:                 } else {
855:                     trace!(target: "net::tx",
```

## crates/net/network/src/session/active.rs lines 55-110
```
55: /// peer.
56: ///
57: /// Updates are only sent when the block height has advanced by at least one epoch (32 blocks)
58: /// since the last update. The interval is set to one epoch duration in seconds.
59: pub(super) const RANGE_UPDATE_INTERVAL: Duration = EPOCH_DURATION;
60: 
61: // Constants for timeout updating.
62: 
63: /// Minimum timeout value
64: const MINIMUM_TIMEOUT: Duration = Duration::from_secs(2);
65: 
66: /// Maximum timeout value
67: const MAXIMUM_TIMEOUT: Duration = INITIAL_REQUEST_TIMEOUT;
68: /// How much the new measurements affect the current timeout (X percent)
69: const SAMPLE_IMPACT: f64 = 0.1;
70: /// Amount of RTTs before timeout
71: const TIMEOUT_SCALING: u32 = 3;
72: 
73: /// Restricts the number of queued outgoing messages for larger responses:
74: ///  - Block Bodies
75: ///  - Receipts
76: ///  - Headers
77: ///  - `PooledTransactions`
78: ///
79: /// With proper softlimits in place (2MB) this targets 10MB (4+1 * 2MB) of outgoing response data.
80: ///
81: /// This parameter serves as backpressure for reading additional requests from the remote.
82: /// Once we've queued up more responses than this, the session should prioritize message flushing
83: /// before reading any more messages from the remote peer, throttling the peer.
84: const MAX_QUEUED_OUTGOING_RESPONSES: usize = 4;
85: 
86: /// Capacity above which the drained outgoing message queue is shrunk back to its steady-state
87: /// size, see [`QueuedOutgoingMessages::shrink_to_fit`].
88: const SHRINK_CAPACITY_THRESHOLD: usize = 64;
89: 
90: /// Maximum number of messages read from the connection per session poll before the task yields
91: /// back to the scheduler, see the receive loop in the session's `Future` impl.
92: ///
93: /// Message decoding is CPU intensive, so the budget bounds how long a single busy session can
94: /// occupy the executor thread. Small tx gossip messages dominate under load and are cheap to
95: /// decode individually, so the budget is sized such that their per-poll fixed costs (draining
96: /// command channels, advancing the sink, flushing the transport) amortize over a larger batch.
97: const RECEIVE_MESSAGE_BUDGET: usize = 16;
98: 
99: /// Soft limit for the total number of buffered outgoing broadcast items (e.g. transaction hashes).
100: ///
101: /// Many small broadcast messages carrying a single tx hash each are equivalent in cost to one
102: /// message carrying many hashes. This limit counts individual items (hashes, transactions, blocks)
103: /// rather than messages, so that many small messages don't trigger aggressive drops unnecessarily.
104: const MAX_QUEUED_BROADCAST_ITEMS: usize = 4096;
105: 
106: /// Shared counter for in-flight broadcast items (tx hashes, transactions, blocks) across the
107: /// bounded command channel, unbounded overflow channel, and session outgoing queue.
108: ///
109: /// Wrapped in a newtype so the backing storage can be changed later (e.g. to track memory) without
110: /// touching every call-site.
```

## crates/net/network/src/session/active.rs lines 315-335
```
315: 
316:                 OnIncomingMessageOutcome::Ok
317:             }};
318:         }
319: 
320:         match msg {
321:             message @ EthMessage::Status(_) => OnIncomingMessageOutcome::BadMessage {
322:                 error: EthStreamError::EthHandshakeError(EthHandshakeError::StatusNotInHandshake),
323:                 message,
324:             },
325:             EthMessage::NewBlockHashes(msg) => {
326:                 self.try_emit_broadcast(PeerMessage::NewBlockHashes(msg)).into()
327:             }
328:             EthMessage::NewBlock(msg) => {
329:                 let block = NewBlockMessage {
330:                     hash: msg.block().header().hash_slow(),
331:                     block: Arc::new(*msg),
332:                 };
333:                 self.try_emit_broadcast(PeerMessage::NewBlock(block)).into()
334:             }
335:             EthMessage::Transactions(msg) => {
```

## crates/net/network/src/session/active.rs lines 410-440
```
410:                 }
411:                 on_response!(resp, GetCells)
412:             }
413:             EthMessage::BlockRangeUpdate(msg) => {
414:                 // Validate that earliest <= latest according to the spec
415:                 if msg.earliest > msg.latest {
416:                     return OnIncomingMessageOutcome::BadMessage {
417:                         error: EthStreamError::InvalidMessage(MessageError::Other(format!(
418:                             "invalid block range: earliest ({}) > latest ({})",
419:                             msg.earliest, msg.latest
420:                         ))),
421:                         message: EthMessage::BlockRangeUpdate(msg),
422:                     };
423:                 }
424: 
425:                 // Validate that the latest hash is not zero
426:                 if msg.latest_hash.is_zero() {
427:                     return OnIncomingMessageOutcome::BadMessage {
428:                         error: EthStreamError::InvalidMessage(MessageError::Other(
429:                             "invalid block range: latest_hash cannot be zero".to_string(),
430:                         )),
431:                         message: EthMessage::BlockRangeUpdate(msg),
432:                     };
433:                 }
434: 
435:                 if let Some(range_info) = self.range_info.as_ref() {
436:                     range_info.update(msg.earliest, msg.latest, msg.latest_hash);
437:                 }
438: 
439:                 OnIncomingMessageOutcome::Ok
440:             }
```

## crates/net/network/src/session/active.rs lines 740-760
```
740:     /// Checks for _internally_ timed out requests.
741:     ///
742:     /// If a requests misses its deadline, then it is timed out internally.
743:     /// If a request misses the `protocol_breach_request_timeout` then this session is considered in
744:     /// protocol violation and will close.
745:     ///
746:     /// Returns `true` if a peer missed the `protocol_breach_request_timeout`, in which case the
747:     /// session should be terminated.
748:     #[must_use]
749:     fn check_timed_out_requests(&mut self, now: Instant) -> bool {
750:         for (id, req) in &mut self.inflight_requests {
751:             if req.is_timed_out(now) {
752:                 if req.is_waiting() {
753:                     debug!(target: "net::session", ?id, remote_peer_id=?self.remote_peer_id, "timed out outgoing request");
754:                     req.timeout();
755:                 } else if now - req.timestamp > self.protocol_breach_request_timeout {
756:                     return true
757:                 }
758:             }
759:         }
760: 
```

## crates/net/network/src/session/active.rs lines 970-1000
```
970:                                     }
971:                                     EthSnapMessage::Snap(msg) => this.on_incoming_snap_message(msg),
972:                                 };
973:                                 match outcome {
974:                                     OnIncomingMessageOutcome::Ok => {
975:                                         // handled successfully
976:                                         progress = true;
977:                                     }
978:                                     OnIncomingMessageOutcome::BadMessage { error, message } => {
979:                                         debug!(target: "net::session", %error, msg=?message, remote_peer_id=?this.remote_peer_id, "received invalid protocol message");
980:                                         this.on_bad_message();
981:                                         return this
982:                                             .try_disconnect(DisconnectReason::ProtocolBreach, cx)
983:                                     }
984:                                     OnIncomingMessageOutcome::NoCapacity(msg) => {
985:                                         // failed to send due to lack of capacity
986:                                         this.pending_message_to_session = Some(msg);
987:                                     }
988:                                 }
989:                             }
990:                             Err(err) => {
991:                                 debug!(target: "net::session", %err, remote_peer_id=?this.remote_peer_id, "failed to receive message");
992:                                 if err.is_protocol_breach() {
993:                                     this.on_bad_message();
994:                                     return this.try_disconnect(DisconnectReason::ProtocolBreach, cx)
995:                                 }
996:                                 return this.close_on_error(err, cx)
997:                             }
998:                         }
999:                     }
1000:                 }
```

## crates/net/network/src/import.rs lines 85-93
```
85: ///
86: /// Block propagation over devp2p is invalid in POS: [EIP-3675](https://eips.ethereum.org/EIPS/eip-3675#devp2p)
87: #[derive(Debug, Default)]
88: #[non_exhaustive]
89: pub struct ProofOfStakeBlockImport;
90: 
91: impl<B> BlockImport<B> for ProofOfStakeBlockImport {
92:     fn on_new_block(&mut self, _peer_id: PeerId, _incoming_block: NewBlockEvent<B>) {}
93: 
```

## crates/net/network/src/peers.rs lines 45-50
```
45: use tokio_stream::wrappers::UnboundedReceiverStream;
46: use tracing::{trace, warn};
47: 
48: /// Bound admission-time throttling independently of long-lived security bans.
49: const MAX_INCOMING_IP_THROTTLE_ENTRIES: u32 = 16_384;
50: 
```

## crates/net/network/src/peers.rs lines 355-415
```
355: 
356:     /// Invoked when a new _incoming_ tcp connection is accepted.
357:     ///
358:     /// returns an error if the inbound ip address is on the ban list
359:     pub(crate) fn on_incoming_pending_session(
360:         &mut self,
361:         addr: IpAddr,
362:     ) -> Result<(), InboundConnectionError> {
363:         // Check if the IP is in the allowed ranges (netrestrict)
364:         if !self.ip_filter.is_allowed(&addr) {
365:             trace!(target: "net", ?addr, "Rejecting connection from IP not in allowed ranges");
366:             return Err(InboundConnectionError::IpBanned)
367:         }
368: 
369:         if self.ban_list.is_banned_ip(&addr) ||
370:             self.incoming_ip_throttle
371:                 .get(&addr)
372:                 .is_some_and(|until| *until > std::time::Instant::now())
373:         {
374:             return Err(InboundConnectionError::IpBanned)
375:         }
376: 
377:         // check if we even have slots for a new incoming connection
378:         if !self.connection_info.has_in_capacity() {
379:             if self.trusted_peer_ids.is_empty() {
380:                 // if we don't have any incoming slots and no trusted peers, we don't accept any new
381:                 // connections
382:                 return Err(InboundConnectionError::ExceedsCapacity)
383:             }
384: 
385:             // there's an edge case here where no incoming connections besides from trusted peers
386:             // are allowed (max_inbound == 0), in which case we still need to allow new pending
387:             // incoming connections until all trusted peers are connected.
388:             let num_idle_trusted_peers = self.num_idle_trusted_peers();
389:             if num_idle_trusted_peers <= self.trusted_peer_ids.len() {
390:                 // we still want to limit concurrent pending connections
391:                 let max_inbound =
392:                     self.trusted_peer_ids.len().max(self.connection_info.config.max_inbound);
393:                 if self.connection_info.num_pending_in < max_inbound {
394:                     // Rate limit these admissions as well, otherwise a single host could keep
395:                     // the pending slots occupied once the inbound slots are taken.
396:                     self.throttle_incoming_ip(addr);
397:                     self.connection_info.inc_pending_in();
398:                     return Ok(())
399:                 }
400:             }
401: 
402:             // all trusted peers are either connected or connecting
403:             return Err(InboundConnectionError::ExceedsCapacity)
404:         }
405: 
406:         // also cap the incoming connections we can process at once
407:         if !self.connection_info.has_in_pending_capacity() {
408:             return Err(InboundConnectionError::ExceedsCapacity)
409:         }
410: 
411:         // apply the rate limit
412:         self.throttle_incoming_ip(addr);
413: 
414:         self.connection_info.inc_pending_in();
415:         Ok(())
```

## crates/net/network/src/peers.rs lines 612-668
```
612:     ///
613:     /// If the peer is a trusted peer, it will be exempt from reputation slashing for certain
614:     /// reputation changes that can be attributed to network conditions. If the peer is a
615:     /// trusted peer, it will also be less strict with the reputation slashing.
616:     pub(crate) fn apply_reputation_change(&mut self, peer_id: &PeerId, rep: ReputationChangeKind) {
617:         trace!(target: "net::peers", ?peer_id, reputation=?rep, "applying reputation change");
618: 
619:         let reputation_change = if rep.is_reset() {
620:             None
621:         } else {
622:             let reputation_change = self.reputation_weights.change(rep).as_i32();
623:             if reputation_change == 0 {
624:                 return
625:             }
626:             Some(reputation_change)
627:         };
628: 
629:         let outcome = if let Some(peer) = self.peers.get_mut(peer_id) {
630:             if let Some(mut reputation_change) = reputation_change {
631:                 if peer.is_trusted() || peer.is_static() {
632:                     // exempt trusted and static peers from reputation slashing for
633:                     if matches!(
634:                         rep,
635:                         ReputationChangeKind::Dropped |
636:                             ReputationChangeKind::BadAnnouncement |
637:                             ReputationChangeKind::Timeout |
638:                             ReputationChangeKind::AlreadySeenTransaction
639:                     ) {
640:                         return
641:                     }
642: 
643:                     // also be less strict with the reputation slashing for trusted peers
644:                     if reputation_change < MAX_TRUSTED_PEER_REPUTATION_CHANGE {
645:                         // this caps the reputation change to the maximum allowed for trusted peers
646:                         reputation_change = MAX_TRUSTED_PEER_REPUTATION_CHANGE;
647:                     }
648:                 }
649:                 peer.apply_reputation(reputation_change, rep)
650:             } else {
651:                 peer.reset_reputation()
652:             }
653:         } else {
654:             return
655:         };
656: 
657:         match outcome {
658:             ReputationChangeOutcome::None => {}
659:             ReputationChangeOutcome::Ban => {
660:                 self.ban_peer(*peer_id);
661:             }
662:             ReputationChangeOutcome::Unban => self.unban_peer(*peer_id),
663:             ReputationChangeOutcome::DisconnectAndBan => {
664:                 self.queued_actions.push_back(PeerAction::Disconnect {
665:                     peer_id: *peer_id,
666:                     reason: Some(DisconnectReason::DisconnectRequested),
667:                 });
668:                 self.ban_peer(*peer_id);
```

## crates/net/network/src/error.rs lines 108-245
```
108: 
109: impl SessionError for EthStreamError {
110:     fn merits_discovery_ban(&self) -> bool {
111:         match self {
112:             Self::P2PStreamError(P2PStreamError::HandshakeError(
113:                 P2PHandshakeError::HelloNotInHandshake |
114:                 P2PHandshakeError::NonHelloMessageInHandshake,
115:             )) => true,
116:             Self::EthHandshakeError(err) => {
117:                 #[expect(clippy::match_same_arms)]
118:                 match err {
119:                     EthHandshakeError::NoResponse => {
120:                         // this happens when the conn simply stalled
121:                         false
122:                     }
123:                     EthHandshakeError::InvalidFork(_) => {
124:                         // this can occur when the remote or our node is running an outdated client,
125:                         // we shouldn't treat this as fatal, because the node can come back online
126:                         // with an updated version any time
127:                         false
128:                     }
129:                     _ => true,
130:                 }
131:             }
132:             _ => false,
133:         }
134:     }
135: 
136:     fn is_fatal_protocol_error(&self) -> bool {
137:         match self {
138:             Self::P2PStreamError(err) => {
139:                 matches!(
140:                     err,
141:                     P2PStreamError::HandshakeError(
142:                         P2PHandshakeError::NoSharedCapabilities |
143:                             P2PHandshakeError::HelloNotInHandshake |
144:                             P2PHandshakeError::NonHelloMessageInHandshake |
145:                             P2PHandshakeError::Disconnected(
146:                                 DisconnectReason::UselessPeer |
147:                                     DisconnectReason::IncompatibleP2PProtocolVersion |
148:                                     DisconnectReason::ProtocolBreach
149:                             )
150:                     ) | P2PStreamError::UnknownReservedMessageId(_) |
151:                         P2PStreamError::UnknownSubprotocolMessageId(_) |
152:                         P2PStreamError::EmptyProtocolMessage |
153:                         P2PStreamError::ParseSharedCapability(_) |
154:                         P2PStreamError::CapabilityNotShared |
155:                         P2PStreamError::Disconnected(
156:                             DisconnectReason::UselessPeer |
157:                                 DisconnectReason::IncompatibleP2PProtocolVersion |
158:                                 DisconnectReason::ProtocolBreach
159:                         ) |
160:                         P2PStreamError::MismatchedProtocolVersion { .. }
161:                 )
162:             }
163:             Self::EthHandshakeError(err) => {
164:                 #[expect(clippy::match_same_arms)]
165:                 match err {
166:                     EthHandshakeError::NoResponse => {
167:                         // this happens when the conn simply stalled
168:                         false
169:                     }
170:                     EthHandshakeError::InvalidFork(_) => {
171:                         // this can occur when the remote or our node is running an outdated client,
172:                         // we shouldn't treat this as fatal, because the node can come back online
173:                         // with an updated version any time
174:                         false
175:                     }
176:                     _ => true,
177:                 }
178:             }
179:             _ => false,
180:         }
181:     }
182: 
183:     fn should_backoff(&self) -> Option<BackoffKind> {
184:         if let Some(err) = self.as_io() {
185:             return err.should_backoff()
186:         }
187: 
188:         if let Some(err) = self.as_disconnected() {
189:             return match err {
190:                 DisconnectReason::TooManyPeers |
191:                 DisconnectReason::AlreadyConnected |
192:                 DisconnectReason::PingTimeout |
193:                 DisconnectReason::DisconnectRequested |
194:                 DisconnectReason::TcpSubsystemError => Some(BackoffKind::Low),
195: 
196:                 DisconnectReason::ProtocolBreach |
197:                 DisconnectReason::UselessPeer |
198:                 DisconnectReason::IncompatibleP2PProtocolVersion |
199:                 DisconnectReason::NullNodeIdentity |
200:                 DisconnectReason::ClientQuitting |
201:                 DisconnectReason::UnexpectedHandshakeIdentity |
202:                 DisconnectReason::ConnectedToSelf |
203:                 DisconnectReason::SubprotocolSpecific => {
204:                     // These are considered fatal, and are handled by the
205:                     // [`SessionError::is_fatal_protocol_error`]
206:                     Some(BackoffKind::High)
207:                 }
208:             }
209:         }
210: 
211:         // This only checks for a subset of error variants, the counterpart of
212:         // [`SessionError::is_fatal_protocol_error`]
213:         match self {
214:             // timeouts
215:             Self::EthHandshakeError(EthHandshakeError::NoResponse) |
216:             Self::P2PStreamError(
217:                 P2PStreamError::HandshakeError(P2PHandshakeError::NoResponse) |
218:                 P2PStreamError::PingTimeout,
219:             ) => Some(BackoffKind::Low),
220:             // malformed or abusive messages
221:             Self::P2PStreamError(
222:                 P2PStreamError::Rlp(_) |
223:                 P2PStreamError::UnknownReservedMessageId(_) |
224:                 P2PStreamError::UnknownSubprotocolMessageId(_) |
225:                 P2PStreamError::UnknownDisconnectReason(_) |
226:                 P2PStreamError::MessageTooBig { .. } |
227:                 P2PStreamError::SubprotocolMessageTooBig { .. } |
228:                 P2PStreamError::EmptyProtocolMessage |
229:                 P2PStreamError::InvalidPingPongPayload(_) |
230:                 P2PStreamError::TooManyPings |
231:                 P2PStreamError::PingerError(_) |
232:                 P2PStreamError::Snap(_),
233:             ) => Some(BackoffKind::Medium),
234:             Self::P2PStreamError(P2PStreamError::SubprotocolInboundBufferFull { .. }) => {
235:                 Some(BackoffKind::Low)
236:             }
237:             Self::EthHandshakeError(EthHandshakeError::InvalidFork(_)) => {
238:                 // the remote can come back online after updating client version, so we can back off
239:                 // for a bit
240:                 Some(BackoffKind::Medium)
241:             }
242:             _ => None,
243:         }
244:     }
245: }
```

## crates/net/network/src/eth_requests.rs lines 50-120
```
50: // Limits: <https://github.com/ethereum/go-ethereum/blob/b0d44338bbcefee044f1f635a84487cbbd8f0538/eth/protocols/eth/handler.go#L34-L56>
51: 
52: /// Maximum number of receipts to serve.
53: ///
54: /// Used to limit lookups.
55: pub const MAX_RECEIPTS_SERVE: usize = 1024;
56: 
57: /// Maximum number of block headers to serve.
58: ///
59: /// Used to limit lookups.
60: pub const MAX_HEADERS_SERVE: usize = 1024;
61: 
62: /// Maximum number of block headers to serve.
63: ///
64: /// Used to limit lookups. With 24KB block sizes nowadays, the practical limit will always be
65: /// `SOFT_RESPONSE_LIMIT`.
66: pub const MAX_BODIES_SERVE: usize = 1024;
67: 
68: /// Maximum number of block access lists to serve.
69: ///
70: /// Used to limit lookups.
71: pub const MAX_BLOCK_ACCESS_LISTS_SERVE: usize = 1024;
72: 
73: /// Maximum number of cell lookups to serve.
74: ///
75: /// Used to limit lookups.
76: pub const MAX_CELLS_SERVE: usize = 1024;
77: 
78: /// Maximum number of bytecode lookups to serve.
79: ///
80: /// Used to limit lookups.
81: pub const MAX_BYTE_CODES_SERVE: usize = 1024;
82: 
83: /// Maximum number of storage range account lookups to serve.
84: pub const MAX_STORAGE_RANGE_ACCOUNTS_SERVE: usize = 1024;
85: 
86: /// Maximum size of replies to data retrievals: 2MB
87: pub const SOFT_RESPONSE_LIMIT: usize = 2 * 1024 * 1024;
88: 
89: /// Maximum number of `snap/2` account and storage range requests served at once.
90: ///
91: /// Serving an old root can rewind the trie block by block, so these requests run off the handler
92: /// task and are capped to keep them from starving other blocking work.
93: const MAX_CONCURRENT_STATE_RANGE_REQUESTS: usize = 2;
94: 
95: /// Maximum number of `snap/2` range requests waiting for a serving slot, one per peer.
96: ///
97: /// They wait because snap clients read an empty response as the root being unavailable, and then
98: /// leave the peer alone until they retry.
99: const MAX_QUEUED_STATE_RANGE_REQUESTS: usize = 16;
100: 
101: /// How long a `snap/2` range request may wait for a serving slot before it is answered empty.
102: ///
103: /// A requester's timeout adapts down to two seconds and also covers transit and serving, so the
104: /// wait takes only a fraction of it. A slot is otherwise spent on a response nobody awaits.
105: const STATE_RANGE_REQUEST_QUEUE_TIMEOUT: Duration = Duration::from_millis(500);
106: 
107: /// Upper bound on the headers reserved once the first requested header resolves.
108: ///
109: /// Header responses are bound by [`MAX_HEADERS_SERVE`] rather than by size, so a full batch reaches
110: /// its final capacity within a few doublings while a batch that runs past the local tip wastes at
111: /// most this many slots.
112: const MAX_HEADERS_RESERVE: usize = 64;
113: 
114: /// Upper bound on the block bodies or receipt lists reserved once the first requested block
115: /// resolves.
116: ///
117: /// These responses are bound by [`SOFT_RESPONSE_LIMIT`], so the first block's size predicts how
118: /// many fit and this only caps the estimate for tiny blocks.
119: const MAX_BLOCKS_RESERVE: usize = 16;
120: 
```

## crates/net/network/src/eth_requests.rs lines 160-220
```
160: where
161:     N: NetworkPrimitives,
162:     C: BlockReader,
163: {
164:     /// Returns the list of requested headers
165:     fn get_headers_response(&self, request: GetBlockHeaders) -> Vec<C::Header> {
166:         let GetBlockHeaders { start_block, limit, skip, direction } = request;
167: 
168:         let mut headers = Vec::new();
169: 
170:         let mut block: BlockHashOrNumber = match start_block {
171:             BlockHashOrNumber::Hash(start) => start.into(),
172:             BlockHashOrNumber::Number(num) => {
173:                 let Some(hash) = self.client.block_hash(num).unwrap_or_default() else {
174:                     return headers
175:                 };
176:                 hash.into()
177:             }
178:         };
179: 
180:         let skip = skip as u64;
181:         let mut total_bytes = 0;
182: 
183:         for _ in 0..limit {
184:             if let Some(header) = self.client.header_by_hash_or_number(block).unwrap_or_default() {
185:                 let number = header.number();
186:                 let parent_hash = header.parent_hash();
187:                 let len = header.length();
188: 
189:                 if headers.is_empty() {
190:                     let count = limit.min(MAX_HEADERS_SERVE as u64) as usize;
191:                     headers.reserve(response_reserve_hint(count, len, MAX_HEADERS_RESERVE));
192:                 }
193: 
194:                 total_bytes += len;
195:                 headers.push(header);
196: 
197:                 if headers.len() >= MAX_HEADERS_SERVE || total_bytes > SOFT_RESPONSE_LIMIT {
198:                     break
199:                 }
200: 
201:                 match direction {
202:                     HeadersDirection::Rising => {
203:                         if let Some(next) = number.checked_add(1).and_then(|n| n.checked_add(skip))
204:                         {
205:                             block = next.into()
206:                         } else {
207:                             break
208:                         }
209:                     }
210:                     HeadersDirection::Falling => {
211:                         if skip > 0 {
212:                             // prevent under flows for block.number == 0 and `block.number - skip <
213:                             // 0`
214:                             if let Some(next) =
215:                                 number.checked_sub(1).and_then(|num| num.checked_sub(skip))
216:                             {
217:                                 block = next.into()
218:                             } else {
219:                                 break
220:                             }
```

## crates/net/eth-wire-types/src/message.rs lines 24-40
```
24: };
25: use alloy_rlp::{Decodable, Encodable, Header};
26: use core::fmt::Debug;
27: 
28: /// [`MAX_MESSAGE_SIZE`] is the maximum cap on the size of a protocol message.
29: // https://github.com/ethereum/go-ethereum/blob/30602163d5d8321fbc68afdcbbaf2362b2641bde/eth/protocols/eth/protocol.go#L50
30: pub const MAX_MESSAGE_SIZE: usize = 10 * 1024 * 1024;
31: 
32: /// Multiplier applied to `max_message_size` to derive the in-memory budget for decoding
33: /// `Transactions` and `PooledTransactions` messages.
34: ///
35: /// Decoded transactions expand relative to their RLP encoding due to struct overhead and heap
36: /// allocations. With many peers in flight this can cause significant memory pressure, so we
37: /// stop decoding once the cumulative in-memory size of decoded transactions exceeds
38: /// `max_message_size * TX_MEMORY_BUDGET_MULTIPLIER`. Remaining transactions are silently dropped.
39: pub const TX_MEMORY_BUDGET_MULTIPLIER: usize = 2;
40: 
```

## crates/net/eth-wire-types/src/broadcast.rs lines 20-25
```
20: ///
21: /// Spec'd at 4096 hashes.
22: ///
23: /// <https://github.com/ethereum/devp2p/blob/master/caps/eth.md#newpooledtransactionhashes-0x08>
24: pub const SOFT_LIMIT_COUNT_HASHES_IN_NEW_POOLED_TRANSACTIONS_BROADCAST_MESSAGE: usize = 4096;
25: 
```

## crates/net/eth-wire/src/handshake.rs lines 100-200
```
100:         let their_msg_res = unauth.next().await;
101:         let their_msg = match their_msg_res {
102:             Some(Ok(msg)) => msg,
103:             Some(Err(e)) => return Err(EthStreamError::from(e)),
104:             None => {
105:                 unauth.disconnect(DisconnectReason::DisconnectRequested).await?;
106:                 return Err(EthStreamError::EthHandshakeError(EthHandshakeError::NoResponse));
107:             }
108:         };
109: 
110:         if their_msg.len() > MAX_MESSAGE_SIZE {
111:             unauth.disconnect(DisconnectReason::ProtocolBreach).await?;
112:             return Err(EthStreamError::MessageTooBig(their_msg.len()));
113:         }
114: 
115:         let version = status.version();
116:         let their_status_message = match ProtocolMessage::<EthNetworkPrimitives>::decode_status(
117:             version,
118:             &mut their_msg.as_ref(),
119:         ) {
120:             Ok(status) => status,
121:             Err(err) => {
122:                 debug!(
123:                     %err,
124:                     len = their_msg.len(),
125:                     msg = %hex::encode(log_prefix(&their_msg)),
126:                     "decode error in eth handshake"
127:                 );
128:                 unauth.disconnect(DisconnectReason::ProtocolBreach).await?;
129:                 return Err(EthStreamError::InvalidMessage(err));
130:             }
131:         };
132: 
133:         trace!("Validating incoming ETH status from peer");
134: 
135:         if status.genesis() != their_status_message.genesis() {
136:             unauth.disconnect(DisconnectReason::ProtocolBreach).await?;
137:             return Err(EthHandshakeError::MismatchedGenesis(
138:                 GotExpected { expected: status.genesis(), got: their_status_message.genesis() }
139:                     .into(),
140:             )
141:             .into());
142:         }
143: 
144:         if status.version() != their_status_message.version() {
145:             unauth.disconnect(DisconnectReason::ProtocolBreach).await?;
146:             return Err(EthHandshakeError::MismatchedProtocolVersion(GotExpected {
147:                 got: their_status_message.version(),
148:                 expected: status.version(),
149:             })
150:             .into());
151:         }
152: 
153:         if *status.chain() != *their_status_message.chain() {
154:             unauth.disconnect(DisconnectReason::ProtocolBreach).await?;
155:             return Err(EthHandshakeError::MismatchedChain(GotExpected {
156:                 got: *their_status_message.chain(),
157:                 expected: *status.chain(),
158:             })
159:             .into());
160:         }
161: 
162:         // Ensure peer's total difficulty is reasonable
163:         if let StatusMessage::Legacy(s) = &their_status_message &&
164:             s.total_difficulty.bit_len() > 160
165:         {
166:             unauth.disconnect(DisconnectReason::ProtocolBreach).await?;
167:             return Err(EthHandshakeError::TotalDifficultyBitLenTooLarge {
168:                 got: s.total_difficulty.bit_len(),
169:                 maximum: 160,
170:             }
171:             .into());
172:         }
173: 
174:         // Fork validation
175:         if let Err(err) = fork_filter
176:             .validate(their_status_message.forkid())
177:             .map_err(EthHandshakeError::InvalidFork)
178:         {
179:             unauth.disconnect(DisconnectReason::ProtocolBreach).await?;
180:             return Err(err.into());
181:         }
182: 
183:         if let StatusMessage::Eth69(s) = &their_status_message {
184:             if s.earliest > s.latest {
185:                 return Err(EthHandshakeError::EarliestBlockGreaterThanLatestBlock {
186:                     got: s.earliest,
187:                     latest: s.latest,
188:                 }
189:                 .into());
190:             }
191: 
192:             if s.blockhash.is_zero() {
193:                 return Err(EthHandshakeError::BlockhashZero.into());
194:             }
195:         }
196: 
197:         Ok(UnifiedStatus::from_message(their_status_message))
198:     }
199: }
```

## crates/net/eth-wire/src/p2pstream.rs lines 30-95
```
30: #[cfg(feature = "serde")]
31: use serde::{Deserialize, Serialize};
32: 
33: /// [`MAX_PAYLOAD_SIZE`] is the default maximum size of an uncompressed message payload.
34: /// This is defined in [EIP-706](https://eips.ethereum.org/EIPS/eip-706).
35: ///
36: /// See [`UnauthedP2PStream::with_max_payload_size`] to use a different limit.
37: pub const MAX_PAYLOAD_SIZE: usize = 16 * 1024 * 1024;
38: 
39: /// Maximum size of a decompressed `p2p` disconnect payload: [`DisconnectReason`] decodes at most
40: /// two bytes, a reason code optionally wrapped in a one-item list.
41: const MAX_DISCONNECT_PAYLOAD_SIZE: usize = 2;
42: 
43: /// Maximum number of bytes of a malformed peer message included in debug logs, so a peer cannot
44: /// turn one message into a multi-megabyte log record.
45: const MAX_LOGGED_PAYLOAD_SIZE: usize = 64;
46: 
47: /// [`MAX_RESERVED_MESSAGE_ID`] is the maximum message ID reserved for the `p2p` subprotocol. If
48: /// there are any incoming messages with an ID greater than this, they are subprotocol messages.
49: pub const MAX_RESERVED_MESSAGE_ID: u8 = 0x0f;
50: 
51: /// [`MAX_P2P_MESSAGE_ID`] is the maximum message ID in use for the `p2p` subprotocol.
52: const MAX_P2P_MESSAGE_ID: u8 = P2PMessageID::Pong as u8;
53: 
54: /// Snappy framed RLP empty list payload used by fixed `p2p` ping/pong control messages.
55: const SNAPPY_EMPTY_LIST_PAYLOAD: &[u8] = &[0x01, 0x00, EMPTY_LIST_CODE];
56: 
57: /// Wire-encoded `p2p` ping control message.
58: const SNAPPY_PING_MESSAGE: &[u8] = &[0x02, 0x01, 0x00, EMPTY_LIST_CODE];
59: 
60: /// Wire-encoded `p2p` pong control message.
61: const SNAPPY_PONG_MESSAGE: &[u8] = &[0x03, 0x01, 0x00, EMPTY_LIST_CODE];
62: 
63: /// [`HANDSHAKE_TIMEOUT`] determines the amount of time to wait before determining that a `p2p`
64: /// handshake has timed out.
65: pub const HANDSHAKE_TIMEOUT: Duration = Duration::from_secs(10);
66: 
67: /// [`PING_TIMEOUT`] determines the amount of time to wait before determining that a `p2p` ping has
68: /// timed out.
69: const PING_TIMEOUT: Duration = Duration::from_secs(15);
70: 
71: /// [`PING_INTERVAL`] determines the amount of time to wait between sending `p2p` ping messages
72: /// when the peer is responsive.
73: const PING_INTERVAL: Duration = Duration::from_secs(60);
74: 
75: /// Maximum number of incoming pings that can arrive in a burst.
76: const PING_TOKEN_BUCKET_CAPACITY: u8 = 5;
77: 
78: /// [`MAX_P2P_CAPACITY`] is the maximum number of messages that can be buffered to be sent in the
79: /// `p2p` stream.
80: ///
81: /// Note: this default is rather low because it is expected that the [`P2PStream`] wraps an
82: /// [`ECIESStream`](reth_ecies::stream::ECIESStream) which internally already buffers a few MB of
83: /// encoded data.
84: const MAX_P2P_CAPACITY: usize = 2;
85: 
86: /// Maximum size of the reusable compression scratch buffer in [`P2PStream`], covering the snappy
87: /// worst case of typical broadcast messages (soft-capped around 128KiB).
88: ///
89: /// Messages with a larger compressed worst case are compressed through a one-off allocation
90: /// instead, so a single oversized message neither grows the scratch buffer for the connection's
91: /// lifetime nor causes shrink/regrow churn, see [`compress_frame`].
92: const MAX_COMPRESS_SCRATCH_SIZE: usize = 256 * 1024;
93: 
94: /// An un-authenticated [`P2PStream`]. This is consumed and returns a [`P2PStream`] after the
95: /// `Hello` handshake is completed.
```

## crates/net/eth-wire/src/p2pstream.rs lines 630-665
```
630:             if id == P2PMessageID::Ping as u8 || id == P2PMessageID::Pong as u8 {
631:                 validate_ping_pong_payload(&mut this.decoder, id, &bytes[1..])?;
632: 
633:                 if id == P2PMessageID::Ping as u8 {
634:                     // Use the timestamp of the first ping for every ping in this poll, so buffered
635:                     // pings form one burst. The tradeoff is that a poll that takes more than one
636:                     // second can reject a later ping. Considered acceptable.
637:                     let now = *ping_batch_time.get_or_insert_with(Instant::now);
638:                     if !this.ping_token_bucket.try_take(now) {
639:                         return Poll::Ready(Some(Err(P2PStreamError::TooManyPings)))
640:                     }
641: 
642:                     trace!("Received Ping, Sending Pong");
643:                     this.send_pong();
644:                     // This is required because the `Sink` may not be polled externally, and if
645:                     // that happens, the pong will never be sent.
646:                     cx.waker().wake_by_ref();
647:                 } else {
648:                     // if we were waiting for a pong, this will reset the pinger state
649:                     this.pinger.on_pong()?;
650:                 }
651:                 continue
652:             }
653: 
654:             if id > MAX_RESERVED_MESSAGE_ID && this.shared_capabilities.find_by_offset(id).is_none()
655:             {
656:                 return Poll::Ready(Some(Err(P2PStreamError::UnknownSubprotocolMessageId(id))))
657:             }
658: 
659:             // first check that the compressed message length does not exceed the max
660:             // payload size
661:             let decompressed_len = snap::raw::decompress_len(&bytes[1..])?;
662:             if decompressed_len > this.max_payload_size {
663:                 return Poll::Ready(Some(Err(P2PStreamError::MessageTooBig {
664:                     message_size: decompressed_len,
665:                     max_size: this.max_payload_size,
```

## crates/net/ecies/src/codec.rs lines 8-16
```
8: use tracing::{instrument, trace};
9: 
10: /// The max size that the initial handshake packet can be. Currently 2KiB.
11: const MAX_INITIAL_HANDSHAKE_SIZE: usize = 2048;
12: 
13: /// The largest frame body the 24-bit size field of an `RLPx` frame header can describe.
14: pub(crate) const MAX_FRAME_SIZE: usize = (1 << 24) - 1;
15: 
16: /// Tokio codec for ECIES
```

## crates/net/eth-wire/src/ethstream.rs lines 155-182
```
155:     }
156: 
157:     /// Decodes incoming bytes into an [`EthMessage`].
158:     ///
159:     /// A response is only decoded if it answers a request sent through [`Self::encode_message`]
160:     /// and carries at most as many items as that request asked for, see
161:     /// [`EthStreamError::UnsolicitedResponse`] and [`EthStreamError::ResponseExceedsRequest`].
162:     pub fn decode_message(&mut self, bytes: BytesMut) -> Result<EthMessage<N>, EthStreamError> {
163:         if bytes.len() > self.max_message_size {
164:             return Err(EthStreamError::MessageTooBig(bytes.len()));
165:         }
166: 
167:         if self.reject_block_announcements &&
168:             let Some(&id) = bytes.first() &&
169:             (id == EthMessageID::NewBlock.to_u8() || id == EthMessageID::NewBlockHashes.to_u8())
170:         {
171:             return Err(EthStreamError::UnsupportedMessage { message_id: id });
172:         }
173: 
174:         self.take_pending_response(&bytes)?;
175: 
176:         let msg = match ProtocolMessage::decode_message_with_tx_memory_budget(
177:             self.version,
178:             &mut bytes.as_ref(),
179:             self.max_message_size * TX_MEMORY_BUDGET_MULTIPLIER,
180:         ) {
181:             Ok(m) => m,
182:             Err(err) => {
```

## crates/transaction-pool/src/validate/constants.rs lines 1-14
```
1: /// [`TX_SLOT_BYTE_SIZE`] is used to calculate how many data slots a single transaction
2: /// takes up based on its byte size. The slots are used as `DoS` protection, ensuring
3: /// that validating a new transaction remains a constant operation (in reality
4: /// O(maxslots), where max slots are 4 currently).
5: pub const TX_SLOT_BYTE_SIZE: usize = 32 * 1024;
6: 
7: /// [`DEFAULT_MAX_TX_INPUT_BYTES`] is the default maximum size a single transaction can have. This
8: /// field has non-trivial consequences: larger transactions are significantly harder and
9: /// more expensive to propagate; larger transactions also take more resources
10: /// to validate whether they fit into the pool or not. Default is 4 times [`TX_SLOT_BYTE_SIZE`],
11: /// which defaults to 32 KiB, so 128 KiB.
12: pub const DEFAULT_MAX_TX_INPUT_BYTES: usize = 4 * TX_SLOT_BYTE_SIZE; // 128KB
```

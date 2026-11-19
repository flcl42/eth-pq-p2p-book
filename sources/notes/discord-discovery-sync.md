# Node discovery and chain synchronisation: decision history from the Eth R&D Discord

## 1. Scope

Covers the decisions recorded in the Eth R&D Discord (archive to 2026-10-09) on: Node Discovery v5 (why it replaced discv4, handshake, v5.0 to v5.1 wire change, FINDNODE by distance, TALKREQ, ENR, topic advertisement, NAT traversal, identity schemes, DoS/eclipse, lookup parameters); execution-layer sync (fast sync, beam sync, warp sync, snap/1, healing, snap/2 with block access lists); consensus-layer sync (range sync, checkpoint/weak-subjectivity sync, backfill, optimistic sync); history expiry (EIP-4444, era/era1/e2hs/erae/ere, eth/69, etha, Portal's history network) and the Portal Network's design and fate; light-client networking. Discord quotes are cross-checked against the specs and EIPs that were current on the research date. Research date: 2026-11-18.

Discord file paths below are relative to `sources/discord/archive/`. Raw copies of primary sources are in `sources/raw/discord-discovery-sync/`.

---

## 2. Timeline

### Discovery

| Date | Event | Source |
|---|---|---|
| 2019-08-04 | Felix Lange (fjl) rewrites the discv5 rationale and makes small spec changes (#108) | `gh api repos/ethereum/devp2p/commits?path=discv5` |
| 2019-10-22 | Spec recommends lookups over disjoint paths (#121) and session keys tied to the endpoint | same |
| 2019-11-05 | Age Manning adds the first wire test vectors (#123) | same |
| 2019-12-07 | devp2p #131: "type confusion of WHOAREYOU and handshake attempt" (AgeManning). This later drove the v5.1 packet redesign | https://github.com/ethereum/devp2p/issues/131 |
| 2020-01-17 | devp2p #136 "topic index design thread" opened | `raw/.../devp2p_issue136_topic_discovery.md` |
| 2020-02-27 | protolambda opens #discv5-focus. Status at that point: Lighthouse runs discv5 in production; Teku is integrating the Harmony implementation; Prysm supports it but does not use it actively; Nimbus has it; Trinity has a Python implementation | `discv5-focus.md` 2020-02-27 |
| 2020-03-05 to 03-11 | devp2p #141: zilm13's simulation finds discv5's FINDNODE(distance) slower than discv4's FindNeighbors(target). fjl refuses to go back to targets, and the multi-distance FINDNODE is proposed | `raw/.../devp2p_discv5_issues_selected.md` |
| 2020-03-09 | fjl: go-ethereum, Lighthouse and Trinity interoperate on the same spec | `discv5-focus.md` |
| 2020-05-20 | fjl posts devp2p #152 "new packet format proposal", which adds DPI resistance and fixes #131 | `discv5-focus.md`, `raw/.../devp2p_issue152_v5.1_packet_format.md` |
| 2020-05-26 | fjl's benchmark: "the additional AES doesn't make a difference" | `discv5-focus.md` |
| 2020-05-29 | fjl announces TALKREQ/TALKRESP for the "stable spec release" | `discv5-focus.md` |
| 2020-07-30 | fjl decides to keep RLP rather than move to SSZ | `discv5-focus.md` |
| 2020-08-16 | fjl: 5.1 is incompatible with 5.0; the topic algorithm in the spec "doesn't really work"; work on a PeerSim simulation begins | `discv5-focus.md` |
| 2020-09-30 | fjl moves `src-id` into `authdata`, which makes WHOAREYOU 32 bytes smaller | `discv5-focus.md` |
| 2020-10-07 | devp2p PR #157 "protocol version v5.1" merged | devp2p commit log |
| 2020-10-14 | fjl: geth v1.9.23 ships v5.1, "incompatible with 5.0" | `discv5-focus.md` |
| 2020-10-15 to 10-24 | Medalla testnet migrated to v5.1 with protolambda's "catdog" 5.0/5.1 bridge bootnode. Prysm merges v5.1 on 10-20 | `discv5-focus.md` |
| 2021-01-29 | fjl: geth enables discv5 for LES server nodes (ENRs with "eth"/"les" keys) | `discv5-focus.md` |
| 2021-03-19 | fjl and Piper Merriam debate putting uTP inside discv5 versus a separate protocol | `discv5-focus.md` |
| 2021-06-26 | fjl: topic research has moved to datahop/p2p-service-discovery; "design is almost finished"; next step is a paper | `discv5-focus.md` |
| 2022-05-05 | devp2p #207: Piper proposes NAT traversal through a rendezvous node (WIP) | `raw/.../devp2p_discv5_issues_selected.md` |
| 2023-03-31 | devp2p #226: the v5.2 tracking issue removes the topic index, adds NAT hole-punching messages and a "notification" packet type; fjl suggests adding ed25519 identities | same |
| 2023-05-23 | fjl: "The topic advertisement mechanism is not ready yet and I have removed it in v5.2" | devp2p #226 |
| 2023-10-17 | Michael Sproul (Lighthouse) relays Age Manning's view that topic discovery "isn't implemented yet (it's harder than you might think)" | `light-clients.md` 2023-10-17 |
| 2024 | DISC-NG paper (Król, ..., Felix Lange, Rivière) published at IEEE EuroS&P 2024 | references in `devp2p_discv5_discv5-rationale.md` |
| 2025-10-13 | cskiraly starts the EL discv5 migration tracker. fjl: "I really want to turn off discv4 by default" | `el-networking.md` |
| 2026-01-22 | Erigon: discv5 on, "discv4 is *off* in main" | `el-networking.md` |
| 2026-04-23 | Reth enables discv5 by default (reth PR 23686) | `el-networking.md` |
| 2026-06-08 | Spec fix: HKDF-Extract argument order (#271) | devp2p commit log |
| 2026-06-15 | Topic discovery spec merged (#270, Sergi Rene). This is DISC-NG-based TopDisc with REGTOPIC/REGCONFIRMATION/TOPICQUERY/TOPICNODES | devp2p commit log, `raw/.../devp2p_discv5_discv5-wire.md` |
| 2026-07-02 | fjl: "we recently merged the spec of the service discovery system" | `el-networking.md` |
| 2026-08-17 | Spec: re-send the existing WHOAREYOU challenge while a handshake is in progress (#278) | devp2p commit log |

### Execution-layer sync

| Date | Event | Source |
|---|---|---|
| 2020-03-20 | Piper posts "Merry-Go-Round sync" | https://ethresear.ch/t/merry-go-round-sync/7158 (`raw/.../ethresearch_7158.md`) |
| 2020-03-25 | Péter Szilágyi (karalabe) links the first snap protocol draft | `sync.md` |
| 2020-04-29 | Tomasz Stańczak (Nethermind) proposes GetNodeData(hash, count); Martin Holst Swende (holiman) pushes back; Jason Carver: "beam sync is staying" | `sync.md` |
| 2020-11-03 | snap/1 spec merged (devp2p #145) | devp2p commit log |
| 2020-11-13 | karalabe: geth wants to drop GetNodeData because it "locks in the database format" | `sync.md` |
| 2021-05-28 | Piper: "SNAP has been fully deployed" | `sync.md` |
| 2022-09-06 | holiman: mainnet snap sync timings (about 11 h to synced) | `snap-sync.md` |
| 2024-03-06 | Nethermind passes the hive snap tests (first non-geth snap server) | `snap-sync.md` |
| 2024-04-04 | Besu 24.4.0-RC2 ships a snap server behind a flag | `snap-sync.md` |
| 2024-04-29 | Nethermind 1.26.0 serves snap on mainnet | `snap-sync.md` |
| 2026-03-06 | EIP-8189 "snap/2 - BAL-Based State Healing" created | `raw/.../eip-8189.md` |
| 2026-03-16/17 | Message-ID and rollout debate for snap/2 | `block-access-lists.md` |
| 2026-07-01 | snap/2 spec merged in devp2p (#269) | devp2p commit log, `raw/.../devp2p_caps_snap.md` |
| 2026-11-01 | EIP-8189 last-call deadline | `eip-8189.md` front matter |

### History expiry and Portal

| Date | Event | Source |
|---|---|---|
| 2020-03-18 | #chain-history opens. Piper starts the DHT idea for headers, bodies and receipts | `chain-history.md` |
| 2020-04-04 | First "Alexandria" client, "heavily based on the protocol used by discovery v5" | `chain-history.md` |
| 2020-04-29 | Piper's ethresear.ch write-up on DHT and skip graph | https://ethresear.ch/t/7337 (`raw/.../ethresearch_7337.md`) |
| 2020-09-02 | Advertisements dropped in favour of "content stored at its location" (first time) | `chain-history.md` |
| 2021-03-03 | Piper: "The advertisement mechanic turned out to be flawed (massive bottleneck with little upside)" | `chain-history.md` |
| 2021-04-28 | Piper names the collection of networks the "portal network" | `portal-network.md` |
| 2021-11-02 | EIP-4444 created | `raw/.../eip-4444.md` |
| 2022-03-15 | #history-expiry channel opened by Alex Stokes (ralexstokes) | `history-expiry.md` |
| 2023-04-06 | Portal history content is being pushed into the network; Glados monitor online | `history-expiry.md` |
| 2023-11-20 | Breakout (pm #883): two-stage 4444, pre-merge first | `history-expiry.md` |
| 2024-01-31 | kolbyml exports all era1 files: 428 GB | `history-expiry.md` |
| 2024-11-17 | "agreement across all client teams to drop pre merge bodies and receipts on may 1st 2025" | `history-expiry.md` |
| 2024-12-23 | Piper: "broad agreement that we SHOULD NOT bump the version of the eth protocol" for 4444 | `history-expiry.md` |
| 2025-03-19 | e2store-format-specs repo created (era, era1, e2ss; e2hs and erb to follow) | `history-expiry.md` |
| 2025-04-08 | Breakout: eth/69 gets `earliestBlock`/`latestBlock` and a once-per-epoch announcement message | `history-expiry.md` |
| 2025-05-01 | Pre-merge history may be dropped (mainnet and Sepolia) | EIP-7642 text, `history-expiry.md` |
| 2025-06-02 | Jason Carver: "the Ethereum Foundation has dropped all direct support for Portal" | `portal-dev.md` |
| 2025-06-13 | Tim Beiko: EF stops maintaining Trin and Ultralight; Portal "decoupled from history expiry work". fjl: geth still pursues an integrated history network | `portal-dev.md` |
| 2025-06-22 / 07-02 | New "Finalized Chain History" sub-network proposed and specced; the old network is renamed "legacy history" | `portal-dev.md`, `raw/.../ethresearch_22658.md` |
| 2025-07-24 | EraE format draft (lightclient) | `history-expiry.md` |
| 2026-04-08 | Geth history-expiry status summary (s1na) | `history-expiry.md` |
| 2026-05-06 | `ere` spec merged (e2store-format-specs PR #16) with filename profiles `noproofs` and `noreceipts` | `history-expiry.md` |
| 2026-06 to 2026-08 | Clients converge on rolling expiry retaining 33,024 epochs | `history-expiry.md` |
| 2026-07-20 | #portal-dev and the Portal R&D channels archived for inactivity | `portal-dev.md`, `state-network.md` |

### Light clients and consensus-layer sync

| Date | Event | Source |
|---|---|---|
| 2021-12-16/17 | Light-client networking options debated: N-server, libp2p req/resp, Portal | `light-clients.md` |
| 2021-12 | Etan Kissling's libp2p light-client protocol PR (consensus-specs #2802) | `light-clients.md` |
| 2022-04-09 | Sproul: "the future of sync is proper state sync", no point limiting checkpoint sync to the start of the WS period | `apis.md` |
| 2022-05-23 | Nimbus implements the `_v0` light-client gossip and req/resp topics | `light-clients.md` |
| 2022-11-23 | g11tech: "les is broken post merge" | `light-clients.md` |

---

## 3. How it works

### 3.1 discv5 v5.1 wire format (current spec, `raw/.../devp2p_discv5_discv5-wire.md`)

- Transport is UDP. Maximum packet size is 1280 bytes and the minimum is 63 bytes. Recommended timeouts are 500 ms per request/response and 1 s for the handshake. Implementations "should not re-send packets".
- Packet layout: `packet = masking-iv || masked-header || message`. Then `masked-header = aesctr_encrypt(masking-key, masking-iv, header)` with `masking-key = dest-id[:16]` and `masking-iv` = 16 random bytes.
- `static-header = protocol-id || version || flag || nonce || authdata-size`. Here `protocol-id = "discv5"`, `version = 0x0001`, `flag` is a uint8 packet type, `nonce` is a uint96 and `authdata-size` is a uint16.
- `message = aesgcm_encrypt(initiator-key, nonce, message-pt, message-ad)` with `message-ad = masking-iv || header`. Keys are AES-128 and the GCM nonce is 12 bytes.
- Packet types:
  - `flag=0` ordinary message: `authdata = src-id` (32 bytes).
  - `flag=1` WHOAREYOU: `authdata = id-nonce (uint128) || enr-seq (uint64)`, so 24 bytes. The message is empty, and the `nonce` echoes the nonce of the packet that triggered it.
  - `flag=2` handshake: `authdata = src-id || sig-size || eph-key-size || id-signature || eph-pubkey || record`. For scheme "v4", sig-size = 64 and eph-key-size = 33 (compressed). The record may be omitted if `enr-seq` in WHOAREYOU is current, and must be sent if it is 0.
- Messages (RLP; `request-id` is an RLP byte array of at most 8 bytes):
  - PING 0x01 `[request-id, enr-seq]`
  - PONG 0x02 `[request-id, enr-seq, recipient-ip, recipient-port]`
  - FINDNODE 0x03 `[request-id, [distance1..n]]`
  - NODES 0x04 `[request-id, total, [ENR...]]`
  - TALKREQ 0x05 `[request-id, protocol, request]`
  - TALKRESP 0x06 `[request-id, response]`
  - REGTOPIC 0x07, REGCONFIRMATION 0x08, TOPICQUERY 0x09, TOPICNODES 0x0A (the topic messages were added back in June 2026, see §4.6).
- The limit of 16 records per FINDNODE, together with ENRs of up to 300 bytes, means a full answer is at least 4800 bytes. That is why NODES is split over several packets carrying `total`. On 2020-05-26 agemanning noted that up to 16 nodes "should be [sent] with 5 or less NODES packets" (`discv5-focus.md`).
- An unknown TALKREQ protocol must be answered with an empty TALKRESP. Felix's hive test caught ddht missing this on 2020-10-05 (`discv5-focus.md`).

### 3.2 Handshake and session keys (`raw/.../devp2p_discv5_discv5-theory.md`)

1. A sends a message packet. If A has no session it fills the packet with random data.
2. B cannot decrypt it and replies with WHOAREYOU (id-nonce, enr-seq). WHOAREYOU is small, which is the anti-amplification measure.
3. A generates an ephemeral key and computes `secret = ecdh(eph-key, B-static-pubkey)`. Then `kdf-info = "discovery v5 key agreement" || node-id-A || node-id-B`, `prk = HKDF-Extract(challenge-data, secret)`, `key-data = HKDF-Expand(prk, kdf-info)` giving 32 bytes, which become initiator-key and recipient-key. `challenge-data` is the WHOAREYOU packet's masking-iv plus header.
4. ID proof: `id-signature-input = "discovery v5 identity proof" || challenge-data || ephemeral-pubkey || node-id-B`, `id-signature = id_sign(sha256(id-signature-input))`.
5. B derives the same keys, verifies the signature and decrypts the message. Session keys are cached per (node-id, IP:port) in an LRU. The rationale says secrets must be kept "not just per node ID, but also per node IP" so the anti-amplification property holds.

The v5.0 handshake differed (`raw/.../devp2p_discv5-wire_v5.0.md`, spec at commit 22bbc028):
- `prk = HKDF-Extract(secret, id-nonce)` produced three keys: initiator, recipient and auth-resp-key.
- The signature was over `sha256("discovery-id-nonce" || id-nonce || ephemeral-key)`.
- The ID signature travelled inside an `auth-response` encrypted with auth-resp-key under a zero nonce, with `auth-scheme-name = "gcm"`.

Rationale numbers (`discv5-rationale.md`): the handshake takes about 500 µs on a 2014 laptop with secp256k1. Later packets in the session cost about 2 µs. In discv4, recovering the signature costs about 170 µs per packet, and a FINDNODE with an unknown node takes 7 packets and about 1.2 ms of crypto per side.

### 3.3 v5.0 packet format, and what v5.1 changed

v5.0 (`devp2p_discv5-wire_v5.0.md`):
- `tag = xor(sha256(dest-node-id), src-node-id)` was prefixed to every non-WHOAREYOU packet. The receiver recovered `src-node-id = xor(sha256(dest-node-id), tag)`.
- WHOAREYOU was `magic || [token, id-nonce, enr-seq]` with `magic = sha256(dest-node-id || "WHOAREYOU")` and a 32-byte id-nonce.
- The random packet was `tag || rlp_bytes(auth-tag) || random-data`, with at least 44 random bytes.
- The message packet was `tag || auth-header || message`, with `auth-header = [auth-tag, id-nonce, "gcm", ephemeral-pubkey, auth-response]` in plain RLP.
- FINDNODE took a single `distance`. Topic messages were REGTOPIC/TICKET/REGCONFIRMATION/TOPICQUERY.

Changes in v5.1:
- AES-CTR header masking keyed by dest-id.
- An explicit `protocol-id` and `version`. The `flag` byte replaces "is offset 32 an RLP list or a byte string" as the way to tell packet types apart.
- The id-nonce shrank to 16 bytes, and the masking IV is now included in the signed data (pipermerriam, `discv5-focus.md` 2020-09-22/23).
- The handshake header gained an `aes_gcm_nonce` field.
- The ephemeral key is 33 bytes compressed.
- `request-id` is treated as bytes, not an integer (fjl 2020-09-22: "Request IDs aren't numbers").
- `src-id` moved into authdata and was dropped from WHOAREYOU, which is 32 bytes smaller (fjl 2020-09-30).
- FINDNODE takes a list of distances.
- TALKREQ/TALKRESP added.

Piper's summary (2020-08-13, `discv5-focus.md`): "the wire protocol changed, but the overal application logic stays largely the same", and "one nice bonus in v5.1 is that it allows sharing the port with other protocols running on the same port (differentiation happening at the datagram level)".

### 3.4 Kademlia table and lookup (theory doc)

- k-buckets with `k = 16`. Lookup concurrency `α` is "implementation-defined ... typically 3".
- The lookup terminates when the k closest nodes seen have answered. The spec recommends disjoint-path lookups for resilience.
- Distance is `logdistance` (the log2 of the XOR distance). FINDNODE distance 0 returns the node's own record.
- From devp2p #141 (fjl 2020-03-09), agreed spec additions: "There needs to be a limit for FINDNODE requests to a specific node during lookup. Implementations must verify NODES distance. Implementations 'should' (not 'may') do lookup over disjoint paths."
- Revalidation: fjl on 2020-10-06: "It's sufficient to ping every 30s or so" (to Nimbus, whose revalidation schedule was "crazy").
- External-address detection: Lighthouse uses the majority of PONG `recipient-ip/port` "over a moving window of 10 peers" (agemanning 2020-11-30). Piper: "this must be mitigated against on the client side since ... a malicious node could just send you junk".

### 3.5 ENR (EIP-778, `raw/.../eip-778.md`, `devp2p_enr.md`)

- An RLP record `[signature, seq, k, v, ...]`. The identity scheme is named by key `id` ("v4" = secp256k1 with keccak256). In discv5, the node ID is keccak256 of the uncompressed public key.
- "The maximum encoded size of a node record is 300 bytes. Implementations should reject records larger than this size."
- A seq of 0 in WHOAREYOU means "I don't have your ENR". To fetch someone's record, send FINDNODE(0) (fjl, 2020-05-28).

### 3.6 snap/1 (devp2p `caps/snap.md` as of 2021, `raw/.../devp2p_caps_snap_v1_2021.md`)

- snap is a satellite protocol of `eth`. Messages:
  - GetAccountRange 0x00 `[reqID, rootHash, startingHash, limitHash, responseBytes]` / AccountRange 0x01 `[reqID, accounts, proof]`
  - GetStorageRanges 0x02 / StorageRanges 0x03
  - GetByteCodes 0x04 / ByteCodes 0x05
  - GetTrieNodes 0x06 / TrieNodes 0x07
- Accounts use a "slim" encoding: an empty list replaces the empty code hash and the empty root.
- Serving nodes must keep the last 128 blocks of snapshot state available (about 15 minutes).
- Range proofs: the server returns at least one account. If the range is empty, it returns the first account after `limitHash`. It proves the left edge (origin) and the last returned element, even when that element lies beyond `limitHash`. holiman (2023-09-19, `snap-sync.md`): "we already dug it up from db, and you want it, so better to deliver it than throw away, only to serve some useless exclusion proof on the right-hand side." For an empty tail only the origin exclusion proof is sent (an implementation detail: "the rhs and lhs proofs would contain the exact same nodes"). For storage ranges over several accounts, start and limit apply "only the first account" (holiman 2023-09-20).
- Healing: the pivot moves, so the downloaded leaves come from roots R0..Rn. GetTrieNodes then repairs the trie "fast-sync-style". Marius van der Wijden (2022-10-07): "The snapshot moves out from under you in 15 mins... Only smallish parts of the trie are invalidated by moving the pivot so you start healing the trie by only fetching these trie nodes with gettrienodes."

### 3.7 snap/2 (EIP-8189; devp2p spec merged 2026-07-01, `raw/.../devp2p_caps_snap.md`, `eip-8189.md`)

- Removes GetTrieNodes 0x06 / TrieNodes 0x07; those IDs are reserved. Adds GetBlockAccessLists 0x08 / BlockAccessLists 0x09.
- Algorithm:
  1. Pick a pivot P, typically HEAD-64.
  2. Bulk-download flat state at P.
  3. Fetch the BALs for P+1..P+K, verify each against `block_access_list_hash`, and apply the diffs.
  4. Repeat as the pivot moves.
  5. Rebuild the tries and verify the final root.
- Reorg past the pivot: re-fetch the entries mutated only on the orphaned fork, using retained orphan BALs. If none are retained, restart.
- Retention: BALs for canonical and non-canonical blocks over the EIP-7928 window (at least the WS period); snapshot data for 128 blocks; 2 MiB soft response limit.
- "snap/2 is only meaningful for post-Amsterdam blocks."

### 3.8 Consensus-layer sync (consensus-specs `master`, `raw/.../cs_*.md`)

- Range sync: BeaconBlocksByRange with `MAX_REQUEST_BLOCKS = 2**10` in phase0. The server picks the branch: the "Why does `BeaconBlocksByRange` let the server choose which branch" section gives the race against pruning. Empty or partial responses are allowed, so clients "must validate the graph and be prepared to fill in gaps".
- Checkpoint and weak-subjectivity sync: `compute_weak_subjectivity_period` with `SAFETY_DECAY = 10`. The table gives 3532 epochs at 32 ETH and 262,144 or more validators.
- Block retention and backfill: nodes need only serve `compute_min_epochs_for_block_requests()` epochs (33,024 on mainnet). The spec reasons from "the worst case event of a very large validator size" and maximal safety decay. "This defines the epoch range outside which nodes may prune finalized blocks, and the epoch range that a new node syncing from a checkpoint must backfill." During backfill the proposer signature must be checked, because it is not part of the `BeaconBlock` hash chain.
- Optimistic sync (`bellatrix/optimistic-sync.md`): import beacon blocks without verifying payloads while the EL syncs. It is "opt-in and backwards compatible", "a stop-gap measure ... until future Ethereum roadmap items are implemented (e.g., statelessness)". `SAFE_SLOTS_TO_IMPORT_OPTIMISTICALLY = 128`. Status aliases are `NOT_VALIDATED` and `INVALIDATED`.

### 3.9 Light-client networking (Altair LC protocol)

Topics as first implemented by Nimbus (etan_status, 2022-05-23, `light-clients.md`):
- gossip: `/eth2/<digest>/light_client_finality_update_v0/ssz_snappy` and `light_client_optimistic_update_v0`
- req/resp: `light_client_bootstrap`, `light_client_updates_by_range`, `light_client_finality_update`, `light_client_optimistic_update`

The final spec PR was consensus-specs #2802, split into #2805 and successors. Danny Ryan (djrtwo) gave the reason for gossip in 2021: "A gossip channel (one for per-slot, and one for per-epoch) for light-client updates would make quite a bit of sense for light clients continually following the head ... would require just one actor to seed the gossip channel."

### 3.10 eth/69 history signalling (EIP-7642, Final, `raw/.../eip-7642.md`)

- Status gains `earliestBlock, latestBlock, latestBlockHash`. A new message `BlockRangeUpdate (0x11) [earliestBlock, latestBlock, latestBlockHash]` is sent about once per epoch. Bloom filters are removed from receipts.
- Validation: a disconnect is expected when `earliest > latest`. fjl warned that validation "should NOT check that the announced block number corresponds with the hash, otherwise we will split the network on a chain split" (`history-expiry.md`, May 2025).

### 3.11 etha (EIP-7801, Draft)

- A separate subprotocol. Its handshake carries a 10-bit `blockBitmask`; each bit stands for a 106,496-block span in each 1,064,960-block range.
- Nodes "MUST retain new block spans according to their bitmask, aiming to cover at least 10% of chain history".
- It copies the history messages from eth/69. Nethermind and Erigon said they would pursue it (2024-12-10).

### 3.12 Archive formats (e2store family; spec repo `eth-clients/e2store-format-specs`)

| Format | Covers | Notes |
|---|---|---|
| `era` | CL: 8192 slots of blocks plus a state | Nimbus; framed snappy |
| `era1` | EL pre-merge blocks 0..15,537,393 (headers, bodies, receipts, total difficulty) plus accumulator | geth PR 26621. Anchored to Portal's pre-merge HistoricalAccumulator (kolbyml 2025-05) |
| `e2ss` | State snapshots | Listed 2025-03-19 |
| `e2hs` | Full EL history from genesis, with header proofs | kolbyml 2025-04-18. Total 913.767 GB, of which 448.747 GB is post-merge (2025-05-14) |
| `EraE` / `ere` | EL history from genesis to the present | lightclient draft 2025-07-24; merged 2026-05-06 with profiles `noproofs` and `noreceipts`. ethpandaops hosts mainnet files to 24.5M blocks (2026-08-14); Nethermind mirrors them |
| `erb`, `erc` | Blobs; CL-only data | In progress 2026-05 (arnetheduck) |

### 3.13 Portal wire protocol and history network

- An overlay on discv5 TALKREQ. Each sub-network has its own protocol ID, for example `0x5000` for the mainnet (new) history network. Each sub-network keeps its own routing table and uses PING/PONG with radius, FINDNODES/NODES, FINDCONTENT/CONTENT and OFFER/ACCEPT. Payloads larger than one packet go over uTP (BEP-29) carried in discv5 packets.
- Content location: `content_id` is derived from the content key. A node stores content within its `radius` of its node ID.
- New history network (2025): it holds only bodies and receipts, keyed by block number. The `content_id` takes the cycle bits from `block_number mod 2^16` and bit-reverses the rest, so that each node stores ranges. Participants are assumed to be EL clients that hold all headers. Fixed radius is recommended for EL clients.

---

## 4. Decision records

### 4.1 Replace discv4 with discv5

- **Decision**: build a new UDP discovery protocol (discv5) with ENRs, encrypted sessions, a handshake and extensibility, rather than patching discv4.
- **Options considered**: keep discv4 (with ENR extension, EIP-868); use the libp2p Kademlia DHT; a separate discovery network per service.
- **Why** (`discv5-rationale.md` §1.1, in fjl's words):
  - The discv4 endpoint proof is "unreliable because either side may forget about a previously performed endpoint proof".
  - In discv4 "any node can provoke responses knowing IP alone", which "increases the risk of DHT misuse for DDoS purposes".
  - Support "more than one node ID cryptosystem".
  - "Replace node information tuples with ENRs".
  - Guard against Kademlia implementation flaws, since discv4 "trusts other nodes to return neighbors according to an agreed distance metric".
  - Topic discovery.
  - Clock-free replay prevention, because discv4 timestamps "led to many complaints about connectivity when the host's clock was wrong".
  - Obfuscation against "naive blocking".

  The CL side gave its own reason for not using libp2p Kademlia: it is "a fully-fledged DHT ... with content routing and storage capabilities, both of which are irrelevant", and a shared EL+CL discovery network gives an "additive effect on network size" (consensus-specs phase0 p2p-interface, "Why are we using discv5 and not libp2p Kademlia DHT?"). In 2024, asked why Portal needed discv5 rather than discv4, Piper answered: "Discv4 isn't extensible ... and has significant overhead on individual messages since they all have to be signed" (`history-expiry.md` 2024-05).
- **Consequences**: the CL shipped discv5 at genesis (December 2020). The EL kept discv4 for years. In 2025 fjl said "the only reason we still have it at all in Geth is to support clients which are not running v5". There is no ENR flag for "supports v5", so v5-only nodes are probed by v5 peers in vain (`el-networking.md` 2025-10-13).
- **Status**: discv5 v5.1 is shipped (CL since 2020). The EL migration was in progress in 2026: Geth and Nimbus-EL run both, Erigon runs v5 only, Reth turned v5 on by default (2026-04), Nethermind runs v5 on testnets, Besu has it behind `--Xv5-discovery-enabled`. Deprecating discv4 was discussed around the Glamsterdam fork.

### 4.2 The handshake: WHOAREYOU challenge and per-session symmetric keys

- **Decision**: authenticate with an ECDH + HKDF handshake started by WHOAREYOU, then AES-GCM per message with cached session keys. No per-packet signatures.
- **Options considered**: discv4-style signature on every packet; an earlier draft with XOR obfuscation only.
- **Why**: "traffic amplification, replay and packet authentication could all be solved by introducing a real encryption scheme" (rationale "On Encryption"). WHOAREYOU is safe against reflection because "the adversary's packet is always larger than the WHOAREYOU response". The handshake "costs as much to create as it costs to verify and cannot be replayed". fjl, 2020-05-29: "We need the identity public key before connecting. We've always had that ... We wouldn't be able to make the handshake so quick if we didn't have that. Really hope we never have to give that up." That is why bootstrapping from a multiaddr works only if the multiaddr inlines the key, and the node must then fetch the ENR with FINDNODE(0) (agemanning 2020-06-16).
- **Consequences**: the handshake is "not forward-secure" and does not hide node information from active participants. Concurrent requests during a handshake are hard. A Nimbus test failure on 2020-10-08 led to the "handshake implementation considerations" text: fjl said "there is always potential for some handshakes to fail due to reordering or packet drop. But that's OK, and that's also why we generally don't have retries". Re-sending the existing challenge while a handshake is in progress was specified in 2026-08 (#278).
- **Status**: shipped.

### 4.3 The v5.1 packet format: masked header, protocol-id, DPI resistance

- **Decision** (proposed 2020-05-20, merged 2020-10-07): replace the v5.0 `tag`/`magic` format with a masked static header containing `"discv5"`, a version and a flag.
- **Options considered**:
  - Proposal 1: protocol identification only.
  - Proposal 2: also DPI resistance (masking).
  - Make packets look like QUIC (arnetheduck/Status, 2020-05-25 to 06-01), including a variant where "every packet look[s] like a handshake".
  - SSZ instead of RLP.
  - A shorter IV (4 bytes plus a constant; dmitriishmatko 2020-06-05).
- **Why**:
  - It fixes the #131 type confusion. With tag = A xor sha256(B), a packet sent to the wrong node C yields a "bogus" src-id.
  - It enables multiplexing and upgrades on one port. fjl in #152: "getting the traffic through NAT is hard enough to do for one port".
  - DPI: v5.0 could be matched statically. fjl showed an `isWhoareyou(p)` byte matcher, and wrote in #152 that "the main worry with DPI isn't that someone would block discv5 explicitly, it's rather that the protocol might eventually end up in a DPI vendor signature list" which would hurt every protocol sharing the discovery network.
  - On QUIC: fjl, 2020-06-03: "let's not try to be extra confusing by making every packet a handshake attempt". Since the first 16 bytes are random, "it's OK if your client chooses to make them look like a QUIC header".
  - On the IV size: reusing an AES-CTR IV is unsafe in general. The key is only the node ID, but it "didn't feel like the proper way of doing things".
  - Cost: "looks like the additional AES doesn't make a difference" (2020-05-26).
- **Consequences**: incompatible with 5.0. fjl, 2020-08-16: "The 5.1 changes are not that big, but they are incompatible". Implementing it took fjl "about two days" in Go and Piper "less than a week" from scratch. The migration was done live on the Medalla testnet in October 2020. protolambda's catdog bridge ran "two tables, and whenever something is written, copy it over", because a shared table cannot work across two identities. Piper: "Ideal path here IMHO is for v5 to just die and be replaced". agemanning: "I agree that we should just kill v5". Prysm delayed briefly "given the lack of finality".
- **Status**: shipped (v5.1 is the protocol on mainnet CL and EL).

### 4.4 Keep RLP for discv5 messages

- **Decision**: message bodies stay RLP.
- **Options considered**: SSZ, raised by arnetheduck 2020-05-20, Piper 2020-07-29, and Age Manning again in 2022 for the NAT messages.
- **Why**: fjl, 2020-07-30: "I decided that it's fine to stick with RLP because it's very widely available and not the worst format in the world." In #152 he added: "I didn't want to change the message content", and "you can actually parse most of the packet with SSZ now".
- **Status**: shipped. Still open in practice: Portal payloads inside TALKREQ are SSZ, so implementations carry both encodings.

### 4.5 FINDNODE by log-distance(s) instead of a target ID

- **Decision**: FINDNODE takes log2 distances (v5.0 one, v5.1 a list), not a target node ID. Responses must be checked against the requested distances.
- **Options considered**: discv4's FindNeighbors(target); "FIND-NODES-NEAR [d]" (return k nodes near d); returning nodes from smaller buckets.
- **Why**: fjl in #141 (2020-03-07): "If the FINDNODE message contains the lookup target directly (like in discv4), an attacker node can return nodes which are very close to the target and make the lookup terminate early with a chosen result. This attack is not possible with the current FINDNODE message in discv5." He ranks the lookup's "total size" (unique nodes visited) above speed for discovery. Multi-distance was chosen over FIND-NODES-NEAR because "response validation is still possible with that. For FIND-NODES-NEAR [d] no validation is possible on the client side" (2020-03-11). It also addresses the target-hiding goal 1.1.2.
- **Consequences**: zilm13's simulation showed v5 lookups use more traffic and are slower than v4 (https://hackmd.io/@zilm/BykU7RRGL). Multi-distance requests reduce the round trips. Implementations differed on 0-255 versus 1-256 bucket indexing (Piper 2020-10-15).
- **Status**: shipped in v5.1.

### 4.6 Topic advertisement: designed, redesigned, removed, re-specified

- **Decision path**:
  1. The 2019 spec had a ticket-based topic queue (REGTOPIC/TICKET/REGCONFIRMATION/TOPICQUERY, with a "topic radius").
  2. In 2020 it was found not to work and was not used by eth2.
  3. 2020-2022: research with PeerSim and the datahop team, with the radius removed.
  4. 2023: removed from the spec (v5.2 branch).
  5. 2024: DISC-NG paper.
  6. 2026-06-15: a new TopDisc spec merged with REGTOPIC/REGCONFIRMATION/TOPICQUERY/TOPICNODES, topic-centred service tables, waiting-time admission control and tickets.
- **Options considered**:
  - Separate discovery networks per service (rejected: small services "easier to isolate or eclipse").
  - Random sampling only (robust but "inefficient when the target topic is supported by only a small fraction of nodes").
  - Storing ads only near the topic ID (hotspots, and sybils near the ID).
  - Skip graphs and KOPSON (fjl 2020-05-31 and 2020-08-28; he doubted KOPSON's security: "unclear about how they would be able to handle any attacks where someone just places a bunch of malicious nodes").
  - Distance-based topic distribution (#136).
  - ENR bitfields as a stopgap.
- **Why it never shipped earlier**:
  - fjl, 2020-08-16: "The algo in the spec doesn't really work, which is why we're not using it (in eth2)."
  - In 2021 the "waiting time formula" was still being adjusted.
  - 2023-05-23: "not ready yet".
  - Sproul, 2023: "harder than you might think".
  - The CL avoided needing it: attestation subnets go in the ENR `attnets` bitfield, and the phase0 workaround of filtering by fork digest was taken knowingly. jonny.derp, 2020-04-29: "it definitely goes against the `global dht` goal, but i would categorize it as a workaround for phase0 until we have topic discovery" (`networking.md`).
- **Consequences**: light clients cannot find LC-serving peers. A 2023-10-17 user request was answered with "topic-based discovery isn't implemented yet" (`light-clients.md`). EL clients look for peers by ENR fork fields. Nethermind (2026-01) planned to test topic discovery with `topic = keccak(rlp([fork_hash, fork_next]))`.
- **Status**: specified (2026). No production deployment was reported in the Discord as of 2026-10. Nethermind offered to test it (2026-07-03).

### 4.7 TALKREQ/TALKRESP as the extension point (and keeping uTP out of the base protocol)

- **Decision**: add a generic `TALKREQ [req-id, protocol, request]` / `TALKRESP` and build sub-protocols such as Portal on top. Do not put stream transport (uTP) into discv5.
- **Options considered**:
  - Make discovery a multi-purpose data DHT that everyone must serve (Piper's 2020 experiment).
  - Add a 4th packet type `StreamData` (Piper 2021-03-19).
  - A separate UDP data protocol with keys negotiated over TALKREQ (fjl).
  - uTP over TALKREQ (what Portal did).
- **Why**:
  - fjl, 2020-05-29: "we can't really go ahead and require everyone to participate in a multi-purpose data DHT. The idea behind discovery as a DHT is pretty simple: you run this low-resource thing in the background, find your peers, and in return, you participate in this large network helping everyone else find theirs ... But what you can always do is re-use the protocol and build specific sub-networks." TALKREQ's "intended use for this is 'agreeing to talk'".
  - On uTP (2021-03-19 and 2021-05-19): "This is similar to the relationship of HTTP and WebSocket", "the discv5 wire protocol is specifically optimized for talking to many different nodes, where you only send a couple packets to each distinct one ... If you want to transfer some kind of large data item ... you'll pay with a lot of overhead", "TALKREQ is for requests which have a single, small response".
  - Piper's counter-argument: "convenience/ergonomics of having it be part of DiscV5 vs overhead". Jason Carver noted that discv5 libraries "are designed to bind to the port themselves".
- **Consequences**: Portal ran uTP inside TALKREQ packets, against the spec's MUST-respond rule. Nimbus's deme1744 (2021-05-19): "it currently contradicts the discovery v5 spec ... we use the (lack of) responses ... to decide whether ... to drop a peer". Piper asked to relax MUST to SHOULD for OFFER/ACCEPT too (2021-08-10). Open devp2p items: #192 multi-packet talk, #229 sub-protocol data transmission, #261 notification message.
- **Status**: TALKREQ shipped in v5.1. Streaming is still unspecified in discv5.

### 4.8 ENR maximum size of 300 bytes

- **Decision**: encoded ENR is at most 300 bytes.
- **Why** (EIP-778 rationale): "records are relayed frequently and may be included in size-constrained protocols such as DNS. A record containing a IPv4 address, when signed using the 'v4' scheme occupies roughly 120 bytes, leaving plenty of room." The wire spec uses the 300-byte bound to size NODES responses (16 × 300 = 4800 bytes means several packets under 1280).
- **Consequences**: CL fields are squeezed into it. nishant0 (2024-08-28, `peerdas-testing.md`): field names were shortened "for the ENR ... because there is a max size limit of 300 bytes". barnabasbusa suggested raising it if PeerDAS custody subnets need more. A PQ signature (kilobytes) cannot fit in an ENR under this limit. The Discord holds no discussion of this; see §6.
- **Status**: in force.

### 4.9 Identity schemes: only "v4" (secp256k1); ed25519 floated, never shipped

- **Decision**: one scheme, "v4", is deployed. The scheme is pluggable through the ENR `id` key and handshake fields (sig-size, eph-key-size).
- **Options discussed**:
  - ed25519: fjl, 2020-05-28 and 2020-10-16 ("I want to add support for ed25519 soon"). In 2023-03-31 (#226) fjl wrote: "It'd be great to have an alternative identity system just to test the pipeline of shipping new ones, in case it has to be done quickly someday".
  - Node ID = sha256(key): fjl, 2020-05-28: "The hash needs to be in there because ID distribution must be uniform, and public keys usually don't have uniform random distribution".
  - An HD-wallet-based scheme (#254, Piper 2024).
  - Proof-of-work identities (#122).
  - leanSpec devnet-0 considered "ENR for ed25519" in 2025-08 (`post-quantum.md`).
- **Why it stayed v4**: rationale: "Implementations ... must agree on the set of supported identity schemes ... custom code to verify the handshake is required for every new scheme. We believe this is an acceptable tradeoff because introducing a new kind of node identity is a rare event." There was library friction too: geth's discv5 checks the curve instance, so libp2p keys broke (protolambda 2020-10-16).
- **Consequences for PQ**: the handshake is tied to ECDH. A new scheme needs a new KEM/DH substitute plus a signature, which is new handshake code. The Discord contains no PQ discv5 design.
- **Status**: only v4 deployed; others are proposals.

### 4.10 DoS and eclipse countermeasures

- **Decisions** (rationale doc):
  - WHOAREYOU against amplification.
  - Session keys per ID and IP.
  - Liveness-verified nodes only in NODES responses.
  - IP limits per /24 ("two nodes from every /24 ... 10 nodes per /24").
  - Revalidation on a schedule independent of incoming traffic; prefer long-lived nodes.
  - Disjoint lookups.
  - No PoW identities for now.
- **Why not PoW**: "Nodes on resource-constrained devices ... may not be able to solve the computational puzzle in time ... requires constant adjustments to thresholds and can never beat determined attackers." The mixed-scheme ENR is kept as an "escape hatch". #122 lists Ethash, Equihash and Cuckoo Cycle, the last ruled out because its proof is too large for an ENR.
- **Practical notes**: Nimbus allowed one handshake per ip+id as a "poor man's rate limiter" (2020-10-08). fjl on the 2020 spam incident: "If people have implemented discv5 right, there shouldn't be a way you can draw so much traffic because your node identities from the past would just be kicked out". On Bitcoin-style `addr` gossip, fjl (2020-09-08, `chain-history.md`): "We used to have that, but it can lead to a very bad topology."
- **Status**: guidance; #161 "attacks mitigation proposal" is still open.

### 4.11 NAT traversal

- **Decision**: UDP was chosen partly for NAT ("No explicit hole-punching is required if the NAT setup is capable of full-cone translation"). Explicit hole punching was proposed and kept in the v5.2 branch but not merged in the main spec.
- **Options considered**: the rendezvous design in #207 (a `nat` ENR key; RELAYREQUEST/RELAYRESPONSE via a third node; each side PINGs to open its NAT mapping; NAT detection by checking whether packets arrive from endpoints not in the sent-set `E`, assuming NAT after 2 minutes); WireGuard (dismissed); UPnP at client level.
- **Why the extra packet type**: #226 says a "notification" packet that does not trigger a handshake when it cannot be decrypted is needed for hole punching. emhane implemented it in sigp/discv5 (2022). Timing: router UDP state lasts about 30 s, so relaying must finish inside that window (emhane 2022-07-08).
- **Consequences**: Portal (Piper 2021-04-21: "Is it going to be possible for two nodes that are both behind a NAT to establish a connection?") and 2025 Portal users hit NAT problems. Piper in 2025-03: "NAT traversal both via upnp and in-protocol hole punching are both priority items".
- **Status**: proposed (v5.2 branch); not in the main spec as of 2026-10.

### 4.12 Fast sync replaced by snap sync (and GetNodeData retired)

- **Decision**: replace trie-node-by-hash state download (fast sync over `eth` GetNodeData) with snap/1 range download plus healing. Later `eth/67` dropped GetNodeData.
- **Options considered**:
  - Fast sync.
  - Parity warp sync.
  - GetNodeData(hash, count) (Tomasz Stańczak, 2020-04-29).
  - Beam sync (Trinity).
  - Merry-Go-Round swarm sync (Piper and Alexey Akhunov, 2020).
  - Nethermind/turbo-geth chunking ideas.
- **Why**:
  - The snap spec's own table, at block ~#11,177,000: eth took 10h50m, uploaded 20.38 GB, downloaded 43.8 GB, used 1607M packets and caused 15.68 TB of serving disk reads. snap took 2h6m, 0.15 GB, 20.44 GB, 0.099M packets and 0.096 TB. Then "Post snap state heal: Additional trie nodes: 541,260 @ 160.44MiB".
  - Database lock-in: karalabe (2020-11-13): "That single request alone locks in the database format". Asked whether minority clients could drop it: "a minority client can get away with a lot of things a majority cannot".
  - Against warp: holiman (2022-10-19): "Getting _all_ the leaves for one trie-root in one large dump -- that was the essence of parity's warp-sync. It was impossible to verify until the whole thing was downloaded, and also the server-part had to pause the world to generate the dump, and it took longer than the dump-lifetime to actually generate it. So _ideally_ we would not pivot, but practically the pivoting + healing is what makes the protocol work."
  - Against hash+count: holiman (2020-04-29): it moves "the slider a bit towards the 'server does all the work' side, but it doesn't really lower the amount of total 'work' ... since the 'server' is the scarce resource, I'm not sure that it's a good change."
  - Against MGR: Stańczak: "endless adjusting on who syncs what". Akhunov: random partitioning fails because "the 'measure' of state_key => density is not very uniform".
  - Beam sync was kept by Trinity as a fast-start mode ("MGR doesn't serve the high-level goal of a startup time within a few minutes"; Jason Carver 2020-04-29), but still depended on GetNodeData.
- **Consequences**:
  - Serving snap needs a flat snapshot (geth's dynamic snapshots: iterating accounts takes "7m" versus "9h 30m" for the trie). For about three years only geth served it. Nethermind passed the hive snap tests in March 2024 and served on mainnet from 1.26.0 (April 2024). Besu followed in 2024.
  - Healing became the unpredictable part. holiman (2022-09-03): "Best case a few hours. Worst case never finishes".
  - Measured 2022-09-06 on an OVH machine: account/slot phase about 8h13m (state 198.65 GiB: 184M accounts, 765M slots, 658k codes), heal about 2h44m, then snapshot regeneration about 3h27m. Total about 11 h to synced and about 14h30m until the node can serve as a sync source.
  - Besu found the spec looser than hive's tests (2024-04-18).
- **Status**: snap/1 shipped (geth late 2020; "fully deployed" by 2021-05). GetNodeData was removed in eth/67 (date not in these channels; see §9).

### 4.13 snap/2: replace healing with block access lists

- **Decision**: snap/2 (EIP-8189) removes GetTrieNodes/TrieNodes and adds GetBlockAccessLists/BlockAccessLists. Healing becomes sequential BAL application.
- **Options considered**: put BAL exchange in `eth/71` only; keep TrieNodes in snap/2 for backward compatibility; reuse message IDs 0x06/0x07 or allocate new ones.
- **Why**: EIP-8189: "Instead of discovering and fetching trie nodes across many round trips, a syncing node downloads BALs ... The set of blocks to catch up is known upfront, eliminating iterative discovery." Snap is kept separate from eth to follow the "established snap design philosophy ... permit `eth` long term to become a chain maintenance protocol only". On IDs, lukaszrozmej (2026-03-17): "we are in favour of NOT reusing message id's". On rollout, Gary Rong (2026-03-17): ship serving and syncing together, because "If snap/2 is deployed for serving only, it will be negotiated as the primary protocol version ... it may become difficult to find snap/1 peers for syncing". Rong added that a single client can use snap/2 against its own peers. lukaszrozmej: keep snap/1 "for a long time (chains without BAL's still need it)".
- **Consequences**: snap/2 only works for blocks after Amsterdam/Glamsterdam. Peers must keep BALs, including orphaned ones, for the retention window. A deep reorg without retained orphan BALs forces a restart. Clients are discussing BAL-assisted healing beyond the retention window (`block-access-lists.md`, 2026).
- **Status**: specified (devp2p 2026-07-01); EIP in Last Call to 2026-11-01.

### 4.14 Header download chunking on `eth`

- **Decision**: geth requests 512 headers per chunk and expects peers to serve that many.
- **Why**: karalabe, relayed by holiman (2023-11-06): "When downloading headers, the only way to do it concurrently is to download fixed chunks, and then piece the chunks together ... we retrieve 512 headers in one chunk ... the idea is to try and have 256-512KB network packets ... 500 headers == 256KB ... capping headers (at 192) makes a lot less sense". Besu raised its 192 cap.
- **Status**: implementation convention (not spec-mandated).

### 4.15 CL: checkpoint sync, block retention and backfill

- **Decision**: new nodes start from an out-of-band checkpoint state. Peers must serve blocks only for `MIN_EPOCHS_FOR_BLOCK_REQUESTS` (33,024 epochs, about 5 months). Checkpoint-synced nodes backfill that range and verify proposer signatures.
- **Why**: weak subjectivity of PoS. The spec states: "We expect the latter [entire state] to be the dominant UX strategy". 33,024 epochs comes from the worst case (a very large validator set and maximal safety decay). In 2026-04-24 s1na concluded it "arrives at 33024 epochs ... by picking the maximal safety decay constant (i.e 100%) ... For mainnet we are on safety decay of 10%, hence WSP is 3533" and "it is a conservative value picked because the difference in storage size doesn't make a big difference". Sproul (2022-04-09): "the future of sync is proper state sync, and don't see any value in limiting checkpoint sync to the start of the weak subjectivity period."
- **Consequences**: in 2026 the same constant became the EL retention target (§4.20). Some CLs (Prysm, Lodestar, Grandine) do not backfill by default, so a fresh node may not hold the full 4-5 months (ethDreamer/siladu, 2026-08-15, `history-expiry.md`).
- **Status**: shipped.

### 4.16 CL: optimistic sync at the Merge

- **Decision**: let the CL import blocks with unvalidated payloads while the EL syncs (snap), with `SAFE_SLOTS_TO_IMPORT_OPTIMISTICALLY = 128`.
- **Why**: the spec calls it "a stop-gap measure to allow execution nodes to sync via established methods until ... statelessness". Snap sync cannot validate each payload as it arrives.
- **Status**: shipped with Bellatrix (2022). The spec was re-issued for the `heze` fork in 2026 (`specs/heze/optimistic-sync.md` exists on master).

### 4.17 History expiry: pre-merge first, by date, without an eth version bump

- **Decision**:
  - Clients may drop pre-merge bodies and receipts from 2025-05-01 (Piper, 2024-11-17).
  - Headers are kept by most. Dropping them was raised by Besu; Giulio: "headerchain is inherently useful because if you can prove it, you can prove bodies too".
  - No `eth/70` "cease serving" version. eth/69 adds `earliestBlock` and `BlockRangeUpdate` instead.
  - etha (EIP-7801) is a separate optional subprotocol.
- **Options considered**:
  - Full rolling 1-year EIP-4444 at once.
  - Two stages, pre-merge first (2023-11-20 breakout: "a middle ground reached by representatives of Geth and Nethermind").
  - Activation by date or by fork (Pectra).
  - eth/70 (EIP-7639) as an explicit marker.
  - eth/69 as a "pruned" marker (floated at ACD, "later rejected by all clients": fjl 2024-12-24).
  - etha inside eth.
  - Portal as the mandated fallback.
- **Why**:
  - Pre-merge data is fixed and can be checked against the Portal/era1 accumulator ("formats ... and validation of canonical-ness for pre-merge data was stated as being stable where post-merge wasn't", kolbyml 2023-11-20).
  - Saving: "For Besu, if we drop pre-merge blocks you should expect to save ~490 GiB" (siladu 2024-11-19).
  - Against eth/70, arnetheduck (2024-12-19): "clients just stop responding and that's the end of the story ... 'client doesn't have eth/70' or 'client didn't give me the data' are practically equivalent".
  - Piper's case for eth/70 was clear behaviour, phased rollout and monitoring. He conceded on 2024-12-23: "broad agreement that we SHOULD NOT bump".
  - Keeping etha out of eth: Piper (2024-12-10): "DevP2P has subprotocols ... keep all of it out of the `eth` protocol". arnetheduck: "version numbers are not a good mechanism for optional features". Piper (2025-01-22): "The lack of discovery mechanism in DevP2P and the need to brute force search the network for peers with the necessary data are ... the parts that make 7801 not-elegant."
  - Why earliestBlock (EIP-7642): it avoids having to "perform a request for history to check if the earlier range exists" and "prepares us for a future where the history expiry window is dynamic". The 2025-04-08 breakout agreed an announcement once per epoch "to avoid polling patterns".
  - Date versus fork: lightclient preferred the fork "because many people only update their clients for hard forks"; "We'll hopefully be shipping Pectra before May".
  - Gas limit: shemnon (2025-03-12): "History expiry won't get dropped. We need it for serious gas growth."
- **Consequences**: CLs relying on old deposit logs had to wait for EIP-6110: "pectra has to happen and the entire old deposit queue has to be fully processed, before premerge history can be dropped". There was no unified user announcement; Piper (2025-04-23): "Each client has agency to execute this differently." Pre-Byzantium receipts were a hazard: some clients served receipts without `root` (ryanleeschneider 2024-01-31).
- **Status**: shipped as policy on 2025-05-01. eth/69 (EIP-7642) is Final. etha is Draft. EIP-7639 is Stagnant.

### 4.18 era1 compression and checksums

- **Decision**: era1 uses framed snappy like Nimbus `era`. There is no cross-client byte-identical checksum; data is identified by canonical hashes and the accumulator.
- **Options considered**: unframed snappy, zstd, Parquet/Lance (gakonst 2024-02-08), and checksums over the compressed files.
- **Why**: arnetheduck (2024-01-09):
  - "snappy is not a deterministic compression algorithm overall".
  - Framed snappy "puts a cap on memory requirements for reading ... it is used for serving data in the consensus layer already meaning no recompression is needed".
  - "zstd has even more variability in output ... you want to identify data by its uncompressed canonical hash".
  - "for archival ... keep it simple for posterity ... snappy is a trivial compression algorithm whose decoding can be implemented in a page of code".

  lightclient (2024-01-29) accepted that there would be no identical checksums and that only 1-2 implementations need to generate the files.
- **Status**: shipped (era1 files hosted at era1.ethportal.net, later ethpandaops and Nethermind).

### 4.19 What serves expired history: Portal, era files, etha, or nothing

- **Decision path**:
  - 2023-2024: Portal was the intended "strong alternative history access provider".
  - 2025-06: the EF dropped Portal and decoupled it from 4444.
  - 2025-2026: era/EraE/ere files over HTTP are the agreed fallback, plus optional etha (Nethermind, Erigon), Erigon torrents, and an EL-integrated "Finalized Chain History" Portal sub-network that geth said it would still pursue.
- **Why Portal lost its role**:
  - EL teams did not want to embed it. lightclient (2023-11-28): "i don't expect us integrate portal into our client ... To me it makes far more sense for users who want a light client to just run a portal client". Erigon was "not being interested in implementing Portal" (Piper 2024-12-10).
  - Performance: Piper (2025-05-01): Reth's experiment embedding Trin to sync pre-merge was "around an order of magnitude slower than what you guys current get over DevP2P". He blamed an unidentified Trin bottleneck and pointed to Fluffy's faster tests, but said "the DevP2P approach of pulling from a single source will likely always be able to win in an all-out-speed competition".
  - Organisation: EF reorganisation on 2025-06-02 ("Almost all of us who were full-time on Portal are no longer working at the EF").
  - fjl (2025-06-13) explained the scope change: "Portal as a standalone client is not being considered a goal anymore. The history network is a useful idea and we will pursue integration in Geth still ... if we just see it as a store of history, we don't need the proofs anymore since the EL nodes have the header chain ... there is also no need to run dedicated bridges since all EL nodes generate the history by themselves."
  - deme1744 (2025-07-26) on era files: "Era is a storage format, not a means of distribution ... for individual block/receipts requests, solutions such as Portal (or something on devp2p/ethxx) will be required."
- **Consequences**:
  - No decentralized per-block lookup for expired data exists in production. RPC behaviour for expired data is client-specific: "Return error on missing data", "Fetch data on demand from Portal", or "full history mode" (Piper 2024-11-17).
  - The receipts debate in 2025-07: shemnon said receipts belong in era because "removing receipts would leave a hole". notnotstorm worried about validators "bumping up against storage space limits due to receipt data they do not ever need". The outcome was the `noreceipts` profile in `ere` (2026-05).
  - Eth Docker notes that "SSV and NodeSet will need to stick with `pre-merge-expiry` because they need post-merge receipts" (2026-08).
- **Status**: era files shipped and hosted. The new Portal history network is specified (portal-network-specs PR #407) and was reported as being integrated by "some EL clients" (milos88 2025-10-01); integration status in geth was not confirmed in the archive.

### 4.20 Rolling expiry and the retention window (2026)

- **Decision (converging)**: rolling history expiry that keeps 33,024 epochs (about 4-5 months, 1,056,768 slots), matching the CL block retention policy.
- **Options considered** (s1na summary, 2026-04-09):
  - About 2 weeks (WS checkpoint about 3500 epochs; blob retention 18 days).
  - 1 month (WSP plus buffer, 8192 epochs).
  - About 4-5 months (CL retention, 33,024 epochs).
  - 1 year (original EIP-4444).
  - A fixed cutoff such as pre-Prague, versus "keep last 100k blocks" (Erigon minimal mode).
- **Why**:
  - milos88: "rolling window makes the most sense. Otherwise, we would have to keep changing the cutoff".
  - s1na: the pre-Pectra cutoff versus minimal history differs by "around 60Gbs on geth", while "keep last 100k blocks" is "universal" across L2s.
  - Some CLs rely on the EL for payloads. arnetheduck (2026-05-07): "the execution client must store execution payloads for at least as long as the cl is required to supply them to the networks, or cl:s that don't have their own payload storage will break."
  - Reorg depth should be "based on finality, not WSP" (arnetheduck), which led to EIP PR 11601 and EIP PR 12188 on non-finality.
  - Choices: Nimbus-EL picked 33,024 "intentionally to match the CL retention" (2026-06-17). Nethermind: "the less the better ... but we are also fine with 33_024" (2026-08-13).
- **Status** (yorickdowne, 2026-08-27):
  - Reth, Erigon and Nimbus-EL support 33,024-epoch rolling expiry.
  - Nethermind supports a 1-year rolling window, with a shorter one coming.
  - Besu's is "broken since 26.2.0", experimental.
  - Ethrex has a PR open.
  - Geth has a PR open.

  There were calls to amend EIP-4444 so its numbers match.

### 4.21 Portal design choices (2020-2021)

- **Content placement without advertisements**: the first design had nodes advertise what they stored. It was dropped in 2020-09 ("we can fix the advertisement problem by simply removing it and accepting that content is stored at it's location in the network") and confirmed in 2021-03 ("massive bottleneck with little upside"). The cost was losing supernodes and some eclipse resistance. samwilsn: "Do advertisements actually mitigate eclipse attacks? Couldn't you just mine out the address range the advertisements would be published to?" lithp argued for supernodes and index gossip.
- **uTP over discv5 rather than libp2p/TCP**: Piper (2021-03-04): "1) ... It seems elegant to not have to perform another handshake/negotiation over TCP when the nodes are already communicating over UDP 2) ... all clients only need DiscV5 and we can avoid added complexity of libp2p ... 4) the native congestion control might be a really nice thing to have so that a background client doesn't impact other applications". Block bodies "can easily be 50kb", which exceeds a UDP packet.
- **Separate overlay per sub-network** (history, state, tx gossip, canonical indices, beacon): Piper (2021-07-14) gave the reasons as "the ability to only use the parts you care about" and "keep differently shaped data stored separately". To avoid duplicating messages there is one common overlay message set with "N routing tables for N sub-protocols".
- **Distance function**: XOR for most networks. For state, Piper (2021-07-24) proposed a wrapping absolute distance because "xor doesn't preserve locality". The 2025 history network keeps XOR but bit-reverses block numbers to get range locality.
- **No incentives**: Piper (2020-04-29, `chain-history.md`): "Incentives based solutions seem to fall short because we likely cannot provide the incentives at the protocol level ... Asymetric network based solutions fall short because they depend on maintaining a sufficient majority of 'providers'."
- **Why the state network failed**: chunking the imbalanced storage tries was never solved. Piper (2020-03-23): "I haven't seen a good solution that allows a naive actor who does not have access to the state to be able to precisely identify a chunk of the state". By 2025 the state network had no plans. lightclient (2025-10-03): "I think they will eventually, but currently no plans". Nimbus disabled state serving on its fleet in 2025-07.

### 4.22 Light-client networking

- **Decision**: serve Altair light-client data over libp2p gossip plus req/resp and over a REST API. Portal's beacon network was a third path.
- **Options considered**: N-server out-of-band (Vitalik: "Do we *need* the middle approach? Why not just have two, N-server out-of-band and portal-based?"), libp2p, Portal.
- **Why libp2p**: jinfwhuang (2021-12-17): "the middle approach has had the most mindshare ... A lot of folks automatically assume that there will be a libp2p based networking layer". djrtwo argued for the gossip seeding model. Vitalik: in the N-server approach "client asks for what they need, all servers respond", which is simpler than "nailing down exactly what messages get passed around the network".
- **Consequences**: serving is optional. Lighthouse's server lapsed (sproul 2023-10-17: "had an external contrib working on it and not enough momentum"). Without topic discovery, light clients cannot find servers. LES died with the Merge ("les is broken post merge", 2022-11-23). Before that, Vitalik (2021-04-23) had said geth-light "sometimes works excellently and sometimes you have to try three times", and zsfelfoldi attributed the problems to server scarcity and pending incentives. Portal's beacon network channel was archived in 2026-07.
- **Status**: libp2p LC protocol shipped (Altair onwards, optional to serve). Portal beacon network inactive.

---

## 5. Numbers worth quoting

| Number | Context | Source |
|---|---|---|
| 1280 B max / 63 B min packet; 500 ms request, 1 s handshake timeouts | discv5 wire | `devp2p_discv5_discv5-wire.md` |
| ENR ≤ 300 B; "v4" IPv4 record ≈ 120 B | EIP-778 | `eip-778.md` |
| k = 16, α ≈ 3, 16 records per FINDNODE | discv5 theory | `devp2p_discv5_discv5-theory.md` |
| Handshake ≈ 500 µs, later packets ≈ 2 µs; discv4 recovery ≈ 170 µs/packet, ≈ 1.2 ms per FINDNODE exchange | Go benchmark (2014 laptop) | `discv5-rationale.md` |
| v5.1 masking: "additional AES doesn't make a difference" | fjl benchmark 2020-05-26 | devp2p #152 comment 634322526 |
| WHOAREYOU 24 B authdata; 32 B saved by dropping src-id | v5.1 | wire spec; fjl 2020-09-30 |
| Medalla ≈ 500-660 nodes at the v5.1 migration | nishant0 2020-10-14 | `discv5-focus.md` |
| Ping every ~30 s is enough | fjl 2020-10-06 | `discv5-focus.md` |
| snap/1 versus eth at block ~11.18M: 2h6m vs 10h50m; upload 0.15 vs 20.38 GB; packets 0.099M vs 1607M; serving disk 0.096 vs 15.68 TB | snap spec | `devp2p_caps_snap_v1_2021.md` |
| Trie iteration 9h30m vs snapshot iteration 7m | snap spec | same |
| 2022-09 mainnet: state 198.65 GiB (184.2M accounts 41.79 GiB, 765.6M slots 152.87 GiB, 658k codes 3.99 GiB); snap phase ≈ 8h13m, heal ≈ 2h44m, snapshot generation ≈ 3h27m; 11 h to synced | holiman 2022-09-05/06 | `snap-sync.md` |
| Pivot moves every ~15 min (128 blocks) | holiman 2021-02-05; Marius 2022-10-07 | `chain-history.md`, `snap-sync.md` |
| State 40.7 GB, growing 40 MB/day (Nethermind constant, April 2020) | tkstanczak 2020-04-29 | `sync.md` |
| Geth archive sync from genesis ≈ 30 days; 6-7 TB expected | ryanleeschneider / Piper 2021-03 | `sync.md` |
| Header chunks of 512 (~256 KB); Besu caps 192 headers, 128 bodies, 256 receipts | 2023-11-06 | `snap-sync.md` |
| era1 total 428 GB, largest file 642 MB (epoch 1816), export 13h10m | kolbyml 2024-01-31 | `history-expiry.md` |
| Dropping pre-merge saves ~490 GiB (Besu) | siladu 2024-11-19 | `history-expiry.md` |
| E2HS: all history 913.767 GB, post-merge 448.747 GB | kolbyml 2025-05-14 | `history-expiry.md` |
| Pre-Pectra cutoff vs minimal history ≈ 60 GB on geth | s1na 2026-04-08 | `history-expiry.md` |
| Retention options: WSP 3,500 epochs = 112,000 slots; 8,192 epochs = 262,144; 33,024 epochs = 1,056,768; 1 year ≈ 82,125 epochs = 2,628,000 | yorickdowne 2026-04-16 | `history-expiry.md` |
| WSP with SAFETY_DECAY 10 and N > 4·65536 ≈ 3,533 epochs (113,056 blocks) | 2026-05-07 | `history-expiry.md`; table in `cs_phase0_weak-subjectivity.md` gives 3532 |
| Reth with 33,024-epoch body/receipt pruning ≈ 400 GiB DB | yorickdowne 2026-08-27 | `history-expiry.md` |
| Portal-in-Reth pre-merge sync ≈ 10× slower than devp2p | Piper 2025-05-01 | `portal-dev.md` |
| Portal history ≈ 95% of 4444 data seeded (early 2024) | Piper | `history-expiry.md` 2024-02/03 |
| etha: 10-bit bitmask, 106,496-block spans per 1,064,960 blocks, ≥ 10% coverage | EIP-7801 | `eip-7801.md` |
| `SAFE_SLOTS_TO_IMPORT_OPTIMISTICALLY = 128`; `MAX_REQUEST_BLOCKS = 1024` (phase0) | consensus-specs | `cs_*` |

---

## 6. Open questions and live debates (late 2026)

1. **Sunsetting discv4 on the EL.** fjl wants it off by default. Nimbus will not turn it off unless others commit to enabling v5 (deme1744, 2026-02-11). Proposals tie the switch to a fork (Glamsterdam) as a forcing function. Many discv5 hive tests still fail (cskiraly, 2026-04).
2. **TopDisc deployment.** Specified in 2026-06. Will it replace ENR-bitfield discovery for subnets, light-client servers and fork-specific EL peers? No client ships it yet.
3. **discv5 v5.2.** NAT hole punching, the notification packet, the id-nonce change (#164), version-upgrade semantics (fjl claims ENR key `d5`), and Portal's multi-packet needs (#192, #229, #261) are all open since 2023.
4. **ENR size and identity schemes under PQ.** The 300-byte limit and the ECDH-based handshake rule out a direct swap to ML-DSA/ML-KEM or hash-based signatures. The Discord contains no PQ discv5 design; the only identity-scheme activity was ed25519 (2020, 2023, leanSpec 2025). Extrapolation, not a recorded position: any PQ discovery needs a new identity scheme, a larger ENR (or a hash commitment), and a KEM-based handshake.
5. **Retention window.** 33,024 epochs looks like the Schelling point, but s1na and ethDreamer question the 100% safety-decay basis. EIP PRs 11601 (reorg depth) and 12188 (non-finality retention) are pending. EIP-4444 itself still says 1 year.
6. **Decentralised retrieval of expired history.** etha, the new Portal history network inside ELs, torrents and HTTP era endpoints all coexist. Nobody has committed to a mandatory mechanism. Receipts are the pressure point for LST/SSV operators.
7. **snap/2 rollout.** Serving and syncing together or separately; how long snap/1 lives; BAL retention and healing beyond the window.
8. **Light-client server availability.** Serving is optional and inconsistent across CLs. Portal's beacon network is dead. There is no discovery for LC servers.

---

## 7. Terms

- **discv4 / discv5**: Ethereum's UDP Kademlia-style node discovery protocols. v4 signs every packet and uses endpoint proofs; v5 uses ENRs, encrypted sessions and topic/extension features.
- **ENR (Ethereum Node Record)**: signed, versioned key/value record describing a node (keys, IPs, ports, capabilities). At most 300 bytes.
- **Identity scheme**: the ENR `id` value naming the signature and node-ID derivation. "v4" means secp256k1 with node ID = keccak256(pubkey).
- **WHOAREYOU**: discv5 challenge packet sent when a message cannot be decrypted; starts the handshake.
- **id-nonce**: random challenge in WHOAREYOU, signed by the initiator to prove its identity.
- **Masking (header masking)**: AES-CTR encryption of the discv5 header with the destination node ID, to defeat static DPI signatures.
- **DPI**: deep packet inspection; firewall classification of traffic by content.
- **log-distance**: log2 of the XOR of two node IDs; the bucket index.
- **FINDNODE / NODES**: discv5 query for nodes at given log-distances, and the multi-packet answer.
- **TALKREQ / TALKRESP**: discv5 generic request/response carrying an application protocol ID; the base of Portal.
- **Topic / TopDisc / DISC-NG**: service discovery inside discv5. Advertisers register at registrars; discoverers query them. DISC-NG is the 2024 research design behind the 2026 spec.
- **Ticket / waiting time**: registrar-issued token that makes an advertiser wait before admission; rate-limits ad caches without registrar state.
- **Eclipse / sybil attack**: isolating a node by filling its table with attacker nodes; creating many identities to do so.
- **Rendezvous hole punching**: a third node relays a request so two NATed nodes send simultaneous packets and open NAT mappings.
- **uTP (BEP-29)**: BitTorrent's reliable, congestion-controlled stream over UDP; used by Portal inside discv5 packets.
- **Fast sync**: legacy EL sync that downloads blocks and then the state trie node-by-node via GetNodeData.
- **GetNodeData**: eth message fetching trie nodes by hash; removed because it forces hash-keyed databases.
- **Warp sync**: Parity's sync from a pre-computed full state snapshot; cannot be verified until complete.
- **Beam sync**: Trinity's on-demand state fetching during block execution, for fast start.
- **Merry-Go-Round sync**: 2020 proposal where all peers serve the same rotating state slice so syncers swarm.
- **snap sync / snap protocol**: EL sync that downloads Merkle-proven contiguous account and storage ranges from a flat snapshot, then heals.
- **Pivot block**: the target block whose state is being synced; it moves as the chain advances.
- **Healing**: fixing inconsistencies after range download from moving pivots. snap/1 uses GetTrieNodes; snap/2 applies BALs.
- **BAL (block-level access list, EIP-7928)**: per-block record of all state accesses and changes, committed in the header.
- **Range sync**: CL sync by BeaconBlocksByRange requests.
- **Checkpoint / weak-subjectivity sync**: starting a CL from a trusted recent finalized state; needed because PoS history alone cannot be trusted beyond the WS period.
- **Weak subjectivity period (WSP)**: number of epochs within which a checkpoint is safe; about 3,533 epochs on mainnet.
- **Backfill**: downloading historic blocks backwards from a checkpoint, verifying the hash chain and proposer signatures.
- **Optimistic sync**: CL importing blocks without payload validation while the EL syncs.
- **History expiry (EIP-4444)**: clients stop storing and serving old blocks and receipts over p2p.
- **eth/69 (EIP-7642)**: eth protocol version adding `earliestBlock`/`latestBlock` and `BlockRangeUpdate`, and removing receipt blooms.
- **etha (EIP-7801)**: optional devp2p subprotocol for serving sharded history spans, advertised via a bitmask.
- **e2store**: simple type-length-value container format underlying era-family files.
- **era / era1 / e2hs / EraE (ere) / e2ss / erb / erc**: e2store archive formats: CL 8192-slot epochs; EL pre-merge with accumulator; full EL history with proofs; EL history with profiles; state; blobs; CL-only.
- **HistoricalAccumulator / historical_summaries**: Merkle accumulators of pre-merge headers (Portal/era1) and post-Capella beacon roots, used to prove headers.
- **Portal Network**: set of discv5-overlay DHT sub-networks (history, state, beacon, ...) meant to serve light clients; standalone use abandoned in 2025.
- **Radius**: Portal node's storage range around its node ID; content within it is stored.
- **content key / content id**: Portal identifier of a piece of data, and its hash or position in the keyspace.
- **Glados**: Portal monitoring tool auditing content availability.
- **Bridge node**: Portal node that injects new chain data from a full node.
- **LES**: legacy geth light client protocol; broken after the Merge.
- **Sync committee / LightClientUpdate**: Altair light-client mechanism and the data served over libp2p.

---

## 8. Sources

### Specs and EIPs (copies in `sources/raw/discord-discovery-sync/`)
- discv5 spec set (v5.1, current master, includes 2026 TopDisc): https://github.com/ethereum/devp2p/tree/master/discv5. Files `devp2p_discv5_discv5.md`, `-wire.md`, `-theory.md`, `-rationale.md`. The rationale is the primary "why" document.
- discv5 wire spec at v5.0 (commit 22bbc028, before PR #157): `devp2p_discv5-wire_v5.0.md`. Used for the before/after comparison.
- ENR: EIP-778, https://eips.ethereum.org/EIPS/eip-778 (`eip-778.md`, `devp2p_enr.md`). 300-byte limit and its rationale.
- discv4: `devp2p_discv4.md`.
- snap protocol current (snap/2): https://github.com/ethereum/devp2p/blob/master/caps/snap.md (`devp2p_caps_snap.md`); snap/1 version with benchmarks (`devp2p_caps_snap_v1_2021.md`).
- EIP-8189 snap/2 (Wahrstätter, Rong; Last Call): `eip-8189.md`.
- EIP-4444 (`eip-4444.md`), EIP-7642 eth/69 (`eip-7642.md`, Final), EIP-7639 eth/70 (`eip-7639.md`, Stagnant), EIP-7801 etha (`eip-7801.md`, Draft), EIP-7542 (`eip-7542.md`, withdrawn predecessor).
- consensus-specs phase0 p2p-interface (rationale sections on discv5, BlocksByRange, backfill): `cs_phase0_p2p-interface.md`; weak subjectivity: `cs_phase0_weak-subjectivity.md`; optimistic sync: `cs_bellatrix_optimistic-sync.md`.
- Portal: wire protocol `portal_wire-protocol.md`; 2025 history network `portal_history-network_2025.md`.
- e2store formats repo: https://github.com/eth-clients/e2store-format-specs (not copied; `ere` merged in PR #16, 2026-05).

### Repositories / issues
- devp2p #152, new packet format proposal, with benchmarks (fjl, 2020-05-20): `devp2p_issue152_v5.1_packet_format.md`.
- devp2p #136, topic index design thread: `devp2p_issue136_topic_discovery.md`.
- devp2p #141, #115, #226, #207, #199, #122, #254, #156, #83, #229 with comments: `devp2p_discv5_issues_selected.md`. Covers the FINDNODE debate, v5.2 scope, NAT, PoW, identities.
- devp2p #131, WHOAREYOU type confusion: https://github.com/ethereum/devp2p/issues/131.
- go-ethereum PR 26621 (era1): https://github.com/ethereum/go-ethereum/pull/26621 (cited in Discord; not fetched).
- datahop/p2p-service-discovery (topic research simulator): https://github.com/datahop/p2p-service-discovery (not fetched).

### Forum posts
- Piper Merriam, "Merry-Go-Round sync", 2020-03-22, https://ethresear.ch/t/7158 (`ethresearch_7158.md`). Original MGR proposal.
- Piper Merriam, "Explorations into using DHT/SkipGraph for chain and state data retrieval", 2020-04-29, https://ethresear.ch/t/7337 (`ethresearch_7337.md`). Alexandria origins.
- morph-dev / milos88, "Using Portal Network protocol for history expiry" (Finalized Chain History sub-network), 2025-06-22, https://ethresear.ch/t/22658 (`ethresearch_22658.md`). Post-EF Portal scope.
- Portal implementers call 57 summary, 2025-06-20: https://ethereum-magicians.org/t/portal-implementers-call-call-57-june-20-2025/24583 (not fetched).

### Papers
- DISC-NG: Robust Service Discovery in the Ethereum Global Network, IEEE EuroS&P 2024, https://ieeexplore.ieee.org/document/10629017 (cited in the rationale; not fetched).
- Marcus, Heilman, Goldberg, Low-Resource Eclipse Attacks on Ethereum's P2P Network, 2018, https://eprint.iacr.org/2018/236 (cited in the rationale).

### Blog posts
- EF blog "Announcing Protocol", 2025-06-02, https://blog.ethereum.org/2025/06/02/announcing-protocol. The reorganisation that ended EF Portal work (linked by Jason Carver; not fetched).
- Geth snapshot acceleration blog: https://blog.ethereum.org/2020/07/17/ask-about-geth-snapshot-acceleration/ (cited by the snap spec).
- zilm, FINDNODE simulation: https://hackmd.io/@zilm/BykU7RRGL (not fetched).

### Call notes
- History-expiry breakout notes in `history-expiry.md` 2025-04-08 (Piper).
- 4444 breakout doc https://notes.ethereum.org/@rudolf/4444-breakout (2024-06, not fetched).
- pm #883 (2023-11-20 breakout).

### Discord (files under `sources/discord/archive/`)
- `discv5-focus.md` (2020-02 to 2021-09): read in full. The v5.1 decision record, interop, Medalla migration, TALKREQ origin, uTP debate.
- `sync.md` (2020-03 to 2021-05): read in full. MGR, beam, GetNodeData, eth/65-66 versioning and the karalabe/fjl reasoning.
- `snap-sync.md` (2022-08 to 2025-01): read in full. Snap timings, range-proof semantics, healing, second server implementations.
- `chain-history.md` (2020-03 to 2021-05): read in full. Alexandria, advertisements, incentives, accumulators, era origin (arnetheduck 2021-05-01).
- `history-expiry.md` (2022-03 to 2026-09): targeted reading. 4444 agreements, era1, eth/69/70, etha, Portal decoupling, EraE/ere, rolling expiry.
- `portal-network.md` (2021): targeted. Naming, uTP, overlays, distance function, OFFER/ACCEPT.
- `portal-dev.md`, `history-network.md`, `state-network.md`, `beacon-network.md` (2025-2026): targeted. EF drop and archive.
- `light-clients.md`: targeted. LC networking options, libp2p topics, LES.
- Also consulted for single facts: `el-networking.md` (EL discv5 migration, TopDisc spec merge), `block-access-lists.md` (snap/2), `peerdas-testing.md` (ENR size), `networking.md` (phase0 topic workaround), `apis.md` (checkpoint sync), `post-quantum.md` (ed25519 ENR in leanSpec).

---

## 9. Not verified / conflicts

- **"discv5-focus.md (0.28 MB)"**: the file is 124,715 bytes, about 0.12 MB. It was read in full; the size in the task brief seems off.
- **Topic discovery "never shipped"**: true for production up to the archive date. The devp2p spec, however, re-added topic messages on 2026-06-15 (#270), with different message types from v5.0: REGCONFIRMATION carries tickets, and TOPICNODES 0x0A is new. Any statement that topics were "removed" must be dated (removed in the v5.2 branch in 2023; re-specified in main in 2026).
- **v5.0 vs v5.1 field details**: the 16-byte id-nonce and signed IV come from Piper's 2020-09 Discord messages and the current spec. The intermediate PR #157 states between were not individually verified.
- **GetNodeData removal in eth/67**: stated from general knowledge of the eth protocol history. It is not in the channels read and not checked against `caps/eth.md` in this session. Verify before citing.
- **Snap/1 deployment date**: "fully deployed" comes from Piper on 2021-05-28. The geth release that first shipped snap sync as default was not checked.
- **CL discv5 mainnet launch with v5.1**: inferred from the Oct 2020 migration of Medalla and the December 2020 genesis. A direct statement for mainnet genesis was not found in these channels.
- **WSP numbers**: the spec table gives 3532 epochs at D=10 for large validator sets; Discord posts say 3533 or "~3500". Small discrepancy, due to rounding or spec version.
- **History-expiry agreement date**: Discord says "drop pre merge bodies and receipts on may 1st 2025". In the same thread (2025-03-12) jflo mentions "we are going to drop pre-merge on april 1st" for Sepolia, which conflicts. Sepolia's timeline was debated and tied to gas-limit testing; the final Sepolia date was not confirmed.
- **Portal integration in geth after 2025-06**: fjl said geth "will pursue integration". By 2026-04 s1na's geth status lists EraE import/export and pruning but no Portal. Whether geth shipped Portal history integration is unconfirmed.
- **Reth/Trin "order of magnitude slower"** is Piper's recollection ("From memory"). No published benchmark was found.
- **Portal history 95% seeded**: from Piper's Discord posts, early 2024. Glados data was not checked.
- **Nethermind 33,024 floor, Besu breakage, Geth PR**: from yorickdowne's 2026-08-27 status message. Client release notes were not checked.
- **EIP-8189 status "Last Call"** with deadline 2026-11-01 comes from the EIP file fetched on 2026-11-18. It may have moved to Final since the deadline passed; not checked.
- **block-access-lists.md line dating**: some thread messages in that file appear out of chronological order (thread appends), so the 2026-09-30 date assigned to the BAL-healing-beyond-retention remark is uncertain.

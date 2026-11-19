# Execution-layer networking (devp2p): discovery, RLPx, eth/snap, tx pool, sync, Engine API

## 1. Scope

The execution-layer (EL) peer-to-peer stack, called devp2p, from Frontier (2015) to the proposals open in November 2026. It covers node identity, discv4, discv5 and TopDisc, DNS discovery, RLPx, the `eth` protocol (eth/60 to eth/73), `snap/1` and `snap/2`, transaction propagation and the blob pool, history expiry on the wire, the Merge and the Engine API, abandoned capabilities, and post-quantum (PQ) exposure.
Research date: 2026-11-18. Main primary sources: `ethereum/devp2p` @ `88f1c808` (2026-10-30), `ethereum/EIPs` @ `3db38a37` (2026-11-17), `ethereum/execution-apis` @ `68d76a5b` (2026-11-16), go-ethereum master @ `b05eff09`.

Path conventions used below: `R/` = `sources/raw/el-networking/`; `D/` = `sources/discord/archive/`.

Companion notes (not repeated here): `sources/notes/discord-discovery-sync.md` (discv5 and sync decision history from Discord) and `sources/notes/discord-el-networking-blobs-slots.md` (eth/69-73 and sparse blobpool debates).

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2014 | RLPx spec written by Alex Leverington ("Copyright © 2014"); devp2p and libp2p start "at about the same time" | `R/devp2p/rlpx.md`, `R/devp2p/README.md` |
| 2015-07 | Frontier launches with eth/60-61 (hash-chain download), RLPx v4, discv4 (protocol "launch in 2016" per discv4 known issues) | `R/devp2p/caps/eth.md` changelog |
| 2015 | eth/62: header/body split | `eth.md` |
| 2015-12-18 | EIP-8 forward compatibility (Homestead): RLP handshake, auth-vsn 4, Postel's law | `R/eips/eip-8.md` |
| 2016 | eth/63: GetNodeData/NodeData, GetReceipts/Receipts; geth "fast sync" | `eth.md`; `R/history/blog-2021-geth-v1.10.0.md` |
| 2017-05-05 | EIP-627 Whisper (shh) specification | `R/eips/eip-627.md` |
| 2017-09 | EIP-706: p2p version 5, Snappy | `R/eips/eip-706.md` |
| 2017-10 | First snap ("leaf sync") prototype in geth, then shelved 3 years for lack of snapshot acceleration | `R/history/blog-2021-geth-v1.10.0.md` |
| 2017-11 | les/2 | `R/devp2p/caps/les.md` |
| 2017-11-23 | EIP-778 ENR created | `R/eips/eip-778.md` |
| 2018-01-09 | Marcus/Heilman/Goldberg disclose eclipse attacks to the EF bounty program | `R/history/paper-2018-marcus-heilman-goldberg-eclipse.md` |
| 2018-02-14 | geth v1.8.0 ships eclipse countermeasures (inbound cap, 17 buckets, /24 limits) | same |
| 2018-02-02 | EIP-868 (discv4 ENRRequest/ENRResponse) created; shipped Oct 2019 | `R/eips/eip-868.md`, `discv4.md` |
| 2018-09-26 | EIP-1459 DNS discovery | `R/eips/eip-1459.md` |
| 2019-05 | EIP-2124 fork ID; `eth` ENR entry | `R/eips/eip-2124.md` |
| 2019-07 | geth v1.9.0: False Friends countermeasures (30 s inbound throttle per IP) | `R/history/paper-2019-henningsen-false-friends-eclipse.md` |
| 2019-08-27 | Henningsen et al. "Eclipsing Ethereum Peers with False Friends" (arXiv 1908.10141) | same |
| 2019-11 | eth/64 (EIP-2364, forkid in Status) | `eth.md` |
| 2020-01 | eth/65 (EIP-2464, announce/fetch) | `eth.md` |
| 2020-07-17 | "Ask about Geth: Snapshot acceleration" | `R/history/blog-2020-ask-about-geth-snapshot-acceleration.md` |
| 2020-09-08 | geth removes Whisper (PR #21487) | `R/history/geth-prs-networking-history.md` |
| 2020-10 | wit/0 (Trinity beam sync) | `R/devp2p/caps/wit.md` |
| 2020-11 | snap/1 specified | `R/devp2p/caps/snap.md` changelog |
| 2021-03-03 | geth v1.10.0: snapshots and snap sync by default | `R/history/blog-2021-geth-v1.10.0.md` |
| 2021-03 | les/4 | `les.md` |
| 2021-04 | eth/66 (EIP-2481, request-id); EIP-2976 typed txs over gossip (Berlin) | `eth.md` |
| 2021-08-13 | geth drops eth/65 (PR #23120) | geth PR |
| 2022-03 | eth/67 spec (EIP-4938 removes GetNodeData) | `eth.md` |
| 2022-09-15 | The Merge (EIP-3675): NewBlock/NewBlockHashes deprecated, head via Engine API | `R/engine-api/eip-3675.md` |
| 2022-10-18 / 2022-10-31 | EIP-5793 eth/68; geth implements eth/68 (PR #25980) | geth PR |
| 2023-06-28 | geth: big txs (> 4 KiB) only announced (PR #27618) | geth PR |
| 2023-11-23 | geth removes LES light client code (PR #28586): "Since the merge the light client has been broken" | `R/history/geth-prs-networking-history.md` |
| 2024-03-02 | geth makes tx propagation paths deterministic per sender (PR #29034) | geth PR |
| 2024-03-13 | Dencun: EIP-4844 blob txs, announce-only | `R/eips/eip-4844.md` |
| 2024-08-20 | geth enables discv5 by default (PR #30327), dials from discv5 (PR #30302) | geth PRs |
| 2025-04-22 | PSE blog "Towards a Quantum-Safe P2P for Ethereum" | `R/pq/pse_blog_quantum_safe_p2p.md` |
| 2025-05-01 | Clients may drop pre-merge history (history expiry WG decision cited by EIP-7642) | `R/eips/eip-7642.md` |
| 2025-05-07 / 2025-05-12 | Pectra (clients MAY support eth/69); eth/69 merged into devp2p spec | EIP-7600, devp2p PR #262 |
| 2025-10-06 | #el-networking Discord channel opened (cskiraly) | `D/el-networking.md` |
| 2025-10-29 | EIP-8070 sparse blobpool created | `R/eips/eip-8070.md` |
| 2025-12-03 | Fusaka (PeerDAS, EIP-7594 cell proofs in the pool wrapper; eth/69 MUST) | EIP-7607 |
| 2026-01-23 | arXiv 2601.16560 "Eclipse Attacks on Ethereum's Peer-to-Peer Network" (WWW 2026) | `R/papers/arxiv_2601.16560.xml` |
| 2026-02-28 | geth drops eth/68 (PR #33511) | geth PR |
| 2026-03-17 | Tectonic Labs "Exploring Signature-Free Post-Quantum RLPx Handshake" (ethresear.ch 24413) | `R/pq/er_24413_pq_rlpx.md` |
| 2026-03-30 | eth/70 merged in devp2p (PR #267) and implemented in geth (PR #33153) | devp2p, geth |
| 2026-04-12 | "Snap v2: Replacing Trie Healing with BALs" (ethresear.ch 24333) | `R/forum/er_24333.md` |
| 2026-06-04 / 06-15 / 07-01 / 07-02 | devp2p merges eth/71, TopDisc, snap/2, eth/72 | devp2p commit log |
| 2026-06-11 / 07-15 | geth merges snap/2 sync (PR #34626) and sparse blobpool (PR #34047) | geth PRs |
| 2026-07-23 | Felix Lange opens devp2p PR #276 "quic.md: add initial draft of QUIC transport" | `R/devp2p-prs/quic-draft-pr276.md` |
| 2026-08-27 | devp2p: peers still sending NewBlock(Hashes) "should be disconnected" | devp2p PR #280 |
| 2026-09-24 | CHAMP peer protection (geth v1.17.5) | `R/forum/er_26074.md` |
| 2026-10-06 / 10-26 | Glamsterdam on Sepolia / Hoodi (eth/70-72, snap/2 are its "Networking EIPs"); mainnet date not set. **Correction (2026-11-19):** the Hoodi date is the one still printed in the meta EIP; the Hoodi fork was cancelled indefinitely (ACDE #248, ACDT #102/#103 in the forkcast call artifacts), so Glamsterdam runs on Sepolia only | EIP-7773 (`R/eips/eip-7773.md`) |
| 2026-10-07 | Default discovery per client: discv5 on everywhere, discv4 off in Erigon and Nimbus | `D/el-networking.md` 2026-10-07 yorickdowne |
| 2026-11-01 | Last Call deadline for EIP-7975, 8070, 8159, 8189 | EIPs |

## 3. How it works

### 3.1 Layer map

| Layer | Protocol | Transport | Crypto | Spec |
|---|---|---|---|---|
| Bootstrap | DNS node lists (EIP-1459), hard-coded bootnodes | DNS TXT | secp256k1 signature on tree root | `R/devp2p/dnsdisc.md` |
| Discovery | discv4 (Kademlia-like, signed UDP), discv5 (encrypted UDP sessions), TopDisc on discv5 | UDP, max 1280 B | secp256k1 ECDSA (v4: every packet; v5: handshake only), ECDH, AES-GCM | `R/devp2p/discv4.md`, `R/devp2p/discv5/` |
| Node record | ENR (EIP-778) | carried in discovery, DNS | secp256k1 signature ("v4" scheme) | `R/devp2p/enr.md` |
| Transport | RLPx v5 (p2p capability version 5) | TCP | ECIES (secp256k1 ECDH + AES-128-CTR + HMAC-SHA256), ephemeral ECDH, AES-256-CTR frames, Keccak MAC | `R/devp2p/rlpx.md` |
| Application | `eth/68..72` (73 draft), `snap/1`, `snap/2` (also historic: `les`, `pip`, `wit`, `shh`, `bzz`) | RLPx capabilities | none of their own | `R/devp2p/caps/*.md` |
| EL-CL seam | Engine API | JSON-RPC over HTTP/WS on port 8551 | JWT HS256, 32-byte shared secret | `R/engine-api/*.md` |
| Proposed transport | QUIC/WebTransport ("ethp2p QUIC transport", devp2p PR #276, draft) | QUIC (h3) | TLS 1.3, P-256 certificate, node-key `id-proof` signature | `R/devp2p-prs/quic-draft-pr276.md` |

The EL runs devp2p; the CL runs libp2p (gossipsub, req/resp) but uses discv5 for discovery too. Both client halves of a node therefore share discv5 as a protocol but run separate discovery instances.

### 3.2 Node identity

- **Key.** "Each node is expected to maintain a static secp256k1 private key which is saved and restored between sessions. It is recommended that the private key can only be reset manually" (`R/devp2p/rlpx.md` "Node Identity"). All devp2p crypto (discv4 signatures, discv5 handshake, RLPx ECIES, ENR "v4" signatures, DNS tree signatures) is based on secp256k1.
- **Node ID, three forms (a frequent source of confusion):**
  - In RLPx Hello and discv4 packets the node ID is the 64-byte uncompressed public key `x || y` (no `0x04` prefix). Hello field `nodeKey: B_64` ("`nodeId` is the secp256k1 public key", `rlpx.md`); discv4 `FindNode.target` "is a 64-byte secp256k1 public key" (`discv4.md`).
  - discv4 Kademlia distance uses hashes of that key: `distance(n₁, n₂) = keccak256(n₁) XOR keccak256(n₂)` (`discv4.md` "Node Identities").
  - discv5 / ENR "v4" identity scheme: the 32-byte node ID (the "node address") is `keccak256(x || y)` of the uncompressed key, and distance is plain `n₁ XOR n₂` (`enr.md` "v4 Identity Scheme"; `discv5-theory.md`). The ENR itself stores the 33-byte compressed key under `secp256k1`.
- **enode URL.** `enode://<128 hex chars of the 64-byte key>@<ip>:<tcp-port>?discport=<udp-port>` (`discport` only if UDP ≠ TCP); a bare `enode://<hex>` is an "incomplete" URL (go-ethereum `p2p/enode/urlv4.go`, `R/geth/enode_urlv4.go`). The enode carries no signature, no sequence number and no metadata; ENR replaced it as the canonical record. Some EL developers now call enode "equally obsolete as discv4" (`D/el-networking.md` 2026-07-29 deme1744).
- **Why one static key.** The design binds a long-lived identity to the network address so peers can (a) recognize each other across restarts, (b) authenticate the RLPx handshake against a key learned from discovery (the dialer must already know the recipient's public key), and (c) use the key as the Kademlia position. The ENR "identity scheme" field was added so that other key types could be introduced later without changing the record format (`enr.md` "Rationale": adding identity schemes "need implementation consensus... propose an EIP and get it implemented"). Only "v4" exists in 2026. Proposals for other schemes are open issues: devp2p #254 "DiscV5: New HDWallet based identity scheme" (2024), #122 "decide on proof-of-work for node identities" (2019).

### 3.3 Ethereum Node Records (ENR, EIP-778)

Source: `R/devp2p/enr.md`, `R/eips/eip-778.md`.

- Record = RLP list `[signature, seq, k, v, ...]`. `seq` is a 64-bit unsigned integer increased on every change. Keys sorted and unique.
- Signing: `content = [seq, k, v, ...]`; `signature = sign(content)`.
- Pre-defined keys: `id` (identity scheme name, e.g. "v4", the only mandatory key), `secp256k1` (33-byte compressed key), `ip` (4 bytes), `tcp`, `udp`, `ip6` (16 bytes), `tcp6`, `udp6`.
- **Maximum encoded size: 300 bytes.** Reason: "records are relayed frequently and may be included in size-constrained protocols such as DNS"; an IPv4 record signed with "v4" "occupies roughly 120 bytes".
- Text form: `enr:` + URL-safe base64 without padding.
- "v4" scheme: signature = 64-byte `r || s` (no recovery id) over `keccak256(content)`; verification against the `secp256k1` key; node address = `keccak256(x || y)`.
- Test vector: private key `b71c71a6...f291`, node ID `a448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7`, `127.0.0.1:30303/udp`, seq 1.
- Registered extra entries (`R/devp2p/enr-entries/`):
  - `eth`: `[[forkHash, forkNext]]`, the EIP-2124 fork ID (May 2019).
  - `les`: `[vflux-version]` (Oct 2019; vflux added Mar 2021).
  - `topic-discovery` (file `ng.md`, 2026): unsigned integer TopDisc version, value `1`. Conflict: `discv5-theory.md` calls the same entry `ng = <version>`; see section 9.
  - Proposed: `snap` entry = list of served snap versions, `[]` meaning snap/1 only (geth's current value), `[1, 2]`, `[2]` (devp2p PR #287, issue #286, 2026-10); `d5` = highest discv5 version (in discv5.2 PR #227); `qh` = SHA-256 hash(es) of the QUIC TLS certificate, 32 or 64 bytes (QUIC draft PR #276); `client` entry (EIP-7636, Withdrawn).

### 3.4 Node Discovery v4 (discv4)

Source: `R/devp2p/discv4.md` (current version 4), `R/eips/eip-8.md`, `R/eips/eip-868.md`; go-ethereum constants from `R/geth/discover_table.go`, `R/geth/discover_v4_udp.go`.

**Kademlia table.** For each `0 ≤ i < 256` a k-bucket for nodes at distance `2^i ≤ distance < 2^(i+1)`. `k = 16`. Entries sorted by last seen (least recently seen at head). When a bucket is full the least-recently-seen node N₂ is pinged; if it does not reply it is replaced by the new node N₁. (Kademlia's original "prefer old live nodes" rule, which resists table flushing.)

**Lookup.** Pick the `α` closest known nodes ("such as 3"), send concurrent FindNode; iterate over the `k` closest heard-of nodes not yet queried; if a round brings nothing closer, query all of the `k` closest not yet queried; stop when the `k` closest have answered.

**Endpoint proof (bonding).** "The sender of a packet is considered verified if it has sent a valid Pong response with matching ping hash within the last 12 hours." Neighbors and ENRResponse are only sent to verified senders ("to guard against traffic amplification attacks"). If no communication within 12 h, a node should send a Ping in addition to Pong. Known imprecision: the FindNode sender cannot know whether the recipient still remembers the bond; geth pings first, waits for the reverse ping, replies, then sends FindNode (`discv4.md` "Known Issues"). Geth keeps bonds for `bondExpiration = 24h` (not 12 h).

**Wire format.** UDP, max packet 1280 bytes.
```
packet        = packet-header || packet-data
packet-header = hash || signature || packet-type
hash          = keccak256(signature || packet-type || packet-data)   (32 B; only for recognizing the format)
signature     = sign(packet-type || packet-data)                     (65 B: r || s || v, recoverable)
packet-type   = 1 byte; packet-data = RLP list, extra elements and trailing data ignored (EIP-8)
```
Header = 98 bytes. Every packet is signed; the receiver recovers the sender's public key (= node ID) from the signature, so no node ID field is needed.

| Type | Name | packet-data |
|---|---|---|
| 0x01 | Ping | `[version=4, from=[sender-ip, sender-udp-port, sender-tcp-port], to=[recipient-ip, recipient-udp-port, 0], expiration, enr-seq ...]` |
| 0x02 | Pong | `[to, ping-hash, expiration, enr-seq, ...]` |
| 0x03 | FindNode | `[target (64-byte pubkey), expiration, ...]`; reply with the 16 closest nodes |
| 0x04 | Neighbors | `[nodes=[[ip, udp-port, tcp-port, node-id], ...], expiration, ...]` |
| 0x05 | ENRRequest | `[expiration]` (EIP-868) |
| 0x06 | ENRResponse | `[request-hash, ENR]` (EIP-868); record must be signed by the key that signed the packet |

- `expiration`: absolute UNIX timestamp; packets with past timestamps "may not be processed". Geth sets `expiration = 20s` and warns at `driftThreshold = 10s`.
- `enr-seq` in Ping/Pong lets peers notice record updates (EIP-868, Oct 2019).
- Version changes: EIP-8 (forward compatibility; the discv4 changelog dates it "December 2017", the EIP was created 2015-12-18 for Homestead; see section 9), EIP-868 (ENR extension).

**Geth table constants** (`R/geth/discover_table.go`): `alpha = 3`, `bucketSize = 16`, `maxReplacements = 10` (replacement list per bucket), `nBuckets = 256/15 = 17` ("We keep buckets for the upper 1/15 of distances because it's very unlikely we'll ever encounter a node that's closer"), `bucketIPLimit, bucketSubnet = 2, 24` (at most 2 addresses from the same /24 per bucket), `tableIPLimit, tableSubnet = 10, 24`, `seedCount = 30`, `seedMaxAge = 5 days`. `respTimeout = 500ms`, `maxFindnodeFailures = 5`. The per-/24 limits are the eclipse countermeasure recommended in `discv5-rationale.md` ("limiting Kademlia table buckets to two nodes from every /24 IP subnetwork and the whole table to 10 nodes per /24").

**Known weaknesses of discv4** (from `discv4.md` "Known Issues" and `discv5-rationale.md` §1.1):
1. Clock dependence: "Since the protocol's launch in 2016 we have received countless reports about connectivity issues related to the user's clock being wrong."
2. Unreliable endpoint proof (either side may forget the bond; retries are slow and rarely done).
3. Any node can provoke responses knowing only an IP and obtain information without knowing the node ID (§1.1.2), encouraging sloppy validation and DHT abuse for DDoS.
4. Node information is an unsigned tuple `[ip, udp, tcp, id]`; no metadata, no way to say which chain or capability a node serves (fixed partially by EIP-868 ENRRequest).
5. Trusts other nodes to return neighbours by the agreed metric; implementation mismatches fragment the network (§1.1.5).
6. Plaintext: every packet reveals the sender's identity and queries to passive observers.
7. Computational cost: secp256k1 recovery (~170 µs) on every packet; a FindNode interaction with an unknown node takes 7 packets (2× Ping/Pong, FindNode, 2× Neighbors) and ~1.2 ms of crypto per side (`discv5-rationale.md` "On Encryption").
8. Eclipse attacks exploiting the table and the absence of identity cost (section 3.18 and decision records).

### 3.5 Node Discovery v5 (discv5, protocol version v5.1)

Source: `R/devp2p/discv5/discv5-wire.md`, `discv5-theory.md`, `discv5-rationale.md`, `admission_parameter_rationale.md`, `discv5-wire-test-vectors.md`.

**Goals vs v4** (`discv5.md`, `discv5-rationale.md`): topic-based service discovery; arbitrary metadata via ENR; extensible identity crypto ("use of secp256k1 keys is not strictly required"); no reliance on the system clock; encryption against passive observers; communication requires knowing the destination node ID; replace the endpoint proof.

**UDP rules.** Max packet 1280 bytes; minimum 63 bytes ("Implementations should reject packets smaller than this size"). No re-sends on missing response. Timeouts: 500 ms per request/response, 1 s for the handshake. Responses go to the UDP envelope address of the request.

**Packet encoding.**
```
packet        = masking-iv || masked-header || message
masked-header = aesctr_encrypt(masking-key, masking-iv, header)
masking-key   = dest-id[:16]
masking-iv    = uint128, random per packet
header        = static-header || authdata
static-header = protocol-id || version || flag || nonce || authdata-size
protocol-id   = "discv5"      (6 B)
version       = 0x0001        (2 B)
flag          = uint8         (packet type)
nonce         = uint96        (12 B, unique per message packet)
authdata-size = uint16
message       = aesgcm_encrypt(initiator-key, nonce, message-pt, message-ad)
message-pt    = message-type || message-data
message-ad    = masking-iv || header
```
Static header = 23 bytes; with the 16-byte IV the fixed prefix is 39 bytes. Masking is not encryption against an attacker who knows the destination node ID (the key is the public `dest-id[:16]`); its purpose is "to avoid static identification of the protocol by firewalls" (`discv5-wire.md`) and "to prevent accidental packet mangling or trivial sniffing" (`discv5-rationale.md` §1.1.8). Message encryption is AES-128-GCM with 16-byte keys and 12-byte nonces.

| flag | Packet | authdata |
|---|---|---|
| 0 | Ordinary message | `src-id` (32 B) |
| 1 | WHOAREYOU | `id-nonce` (uint128, random) `|| enr-seq` (uint64, recipient's known seq of the requester's record, 0 if unknown); `authdata-size = 24`; message empty; `nonce` = nonce of the packet that triggered it |
| 2 | Handshake message | `authdata-head || id-signature || eph-pubkey || record`; `authdata-head = src-id || sig-size || eph-key-size`; `authdata-size = 34 + sig-size + eph-key-size + len(record)`; "v4": `sig-size = 64`, `eph-key-size = 33` |

The WHOAREYOU packet is exactly 16 + 23 + 24 = 63 bytes, which is why 63 is the minimum packet size.

**Handshake, step by step** (`discv5-theory.md` "Handshake Steps"):
1. A → B: an ordinary message packet (e.g. FINDNODE). If A has no session keys it fills the message with random bytes.
2. B cannot decrypt (no session or wrong keys) → B replies WHOAREYOU with a fresh `id-nonce` and the `enr-seq` of A's record it holds (0 if none). B stores A's record and the challenge "for a short duration".
3. A builds `challenge-data = masking-iv || static-header || authdata` (of the unmasked WHOAREYOU), generates an ephemeral key on the curve of B's identity scheme, and derives keys:
   ```
   secret        = ecdh(dest-pubkey, ephemeral-key)       -- 33 B: (0x02|0x03 by y parity) || eph.x
   kdf-info      = "discovery v5 key agreement" || node-id-A || node-id-B
   prk           = HKDF-Extract(salt = challenge-data, IKM = secret)      (HMAC-SHA-256)
   key-data      = HKDF-Expand(prk, kdf-info)  -> 32 bytes
   initiator-key = key-data[:16]
   recipient-key = key-data[16:]
   ```
   A signs: `id-signature = id_sign(sha256("discovery v5 identity proof" || challenge-data || ephemeral-pubkey || node-id-B))` (64-byte `r || s`). If the challenge's `enr-seq` is lower than A's current seq, A includes its ENR. A re-sends FINDNODE as a handshake message packet encrypted with `initiator-key`.
4. B loads the stored challenge, validates any included record, verifies `id-signature` against A's record key, derives the same keys with its static private key and A's `ephemeral-pubkey`, decrypts; on success replies (NODES) encrypted with `recipient-key`.
5. A decrypts the reply; B's identity is now verified (only B's static key could derive the keys) and the session is valid on both sides.

Properties and caveats:
- Authentication is asymmetric: A proves its identity with a signature; B proves its identity implicitly by being able to decrypt (key confirmation by response).
- "The handshake is not forward-secure" (`discv5-rationale.md` "On Encryption"): only one ephemeral key is used, against B's static key, so B's static key compromise exposes past sessions.
- The HKDF-Extract argument order in the spec was fixed on 2026-06-08 (devp2p PR #271, "fix HKDF-Extract argument order in key derivation"); the text now says explicitly that the salt is `challenge-data`.
- If WHOAREYOU arrives while several requests are pending, all buffered requests are invalid; only the request named by the WHOAREYOU nonce is re-sent as handshake, the rest after the session is set up. A node receiving another ordinary packet while a challenge is outstanding re-sends the existing WHOAREYOU (merged 2026-08-17, PR #278).
- Session cache: an LRU keyed by node ID and IP/port, so sessions are tied to a UDP endpoint ("To prevent IP spoofing attacks"). Roaming forces a new handshake.
- Nonces: "strongly recommended" to encode the outgoing message counter in the first 32 bits and random data in the remaining 64 bits of the 96-bit AES-GCM nonce.
- Cost: handshake ~500 µs on a 2014 laptop; later packets 2 µs to decrypt and authenticate (`discv5-rationale.md`).

**Messages** (first element of every message is `request-id`, an RLP byte array ≤ 8 bytes, mirrored in responses):

| Type | Message | message-data |
|---|---|---|
| 0x01 | PING | `[request-id, enr-seq]` |
| 0x02 | PONG | `[request-id, enr-seq, recipient-ip (4 or 16 B), recipient-port]` (tells the requester its external endpoint) |
| 0x03 | FINDNODE | `[request-id, [distance₁, ..., distanceₙ]]`, log2 distances from the recipient's ID; distance 0 = recipient's own record; recommended result limit 16 nodes |
| 0x04 | NODES | `[request-id, total, [ENR, ...]]`; split over several messages because 16 records × 300 B ≥ 4800 B > 1280 B; requester must check that returned nodes match the requested distances |
| 0x05 | TALKREQ | `[request-id, protocol, request]`; for "pre-negotiating connections made through another application-specific protocol" |
| 0x06 | TALKRESP | `[request-id, response]`; empty response if the protocol is unknown |
| 0x07 | REGTOPIC | `[request-id, topic (32 B), ENR, ticket, [topic-distance₁, ...]]` (TopDisc, 2026) |
| 0x08 | REGCONFIRMATION | `[request-id, total, ticket, wait-time (ms)]`; empty ticket = admitted and `wait-time` = ad lifetime |
| 0x09 | TOPICQUERY | `[request-id, topic, [topic-distance₁, ...]]` |
| 0x0A | TOPICNODES | `[request-id, total, [ENR, ...]]`, registered advertisers only |

FINDNODE by distances (not by target ID, as in v4) lets the requester verify that every returned node really lies at the requested distance from the responder, addressing v4's "trust the remote's metric" problem (§1.1.5).

**Node table.** Same k = 16 buckets by `logdistance`; implementations may omit low-distance buckets. Liveness checks should run asynchronously "with bucket addition", on a random node in a random bucket; "When responding to FINDNODE, implementations must avoid relaying any nodes whose liveness has not been verified"; replacement cache recommended. Lookup α "typically 3"; optional disjoint-path lookups for adversarial resilience (S/Kademlia style).

**Amplification and replay** (`discv5-rationale.md`): an unknown endpoint always gets a small WHOAREYOU (smaller than the triggering packet) so spoofed requests do not amplify; session keys are per node ID and IP; "mustn't answer queries with nodes whose liveness hasn't been verified" defeats installing a victim's IP in the DHT; `request-id` prevents replay of responses inside a session.

**TopDisc (topic-based service discovery), merged 2026-06-15 (PR #270).** Based on the DISC-NG paper (EuroS&P 2024). Roles: registrar (stores ads in an ad cache), advertiser, discoverer. Per-topic service tables `B(s)` centred on the topic ID, bootstrapped from the ordinary table. Advertisers place up to `K_register` registrations per bucket of `B(s)` starting from the bucket farthest from the topic; discoverers query up to `K_lookup` registrars per bucket, far to near, until `F_lookup` distinct advertisers are found. Admission control with a waiting time:
```
w(ad) = E * 1/(1 - c/C)^Pocc * ( c(ad.service)/c + score(ad.IP) + G )
```
`c` = ads in cache, `c(ad.service)` = ads for that service, `score(ad.IP)` ∈ [0,1] from an IP-prefix tree (32 levels for IPv4, 128 for IPv6). Tickets carry `adDigest`, `tinit`, `tmod`, `twait`, `auth` (registrar MAC or signature); a retry is valid in `tmod + twait ≤ now ≤ tmod + twait + δ`; `tremaining = w(current) − (now − tinit)`, admitted when ≤ 0; lower bound so a new wait cannot improve by more than the elapsed time. Parameters: `K_register = 5`, `K_lookup = 5`, `F_return = 10`, `F_lookup = 30`, `E = 15 min` (900 s), `C = 1000`, `δ = TBD`, `Pocc = 10`, `G = 10^-7`. No clock synchronization needed (all times are registrar-local). The parameter study (`admission_parameter_rationale.md`, PR #272, 2026-08-19) justifies `Pocc = 10` and `C = 1000` as "pragmatic defaults rather than universal optima"; occupancy-only admission "cannot prevent attacker dominance".

History of topic discovery: the v5.0/v5.1 drafts had a "topic queue / topic radius" design with REGTOPIC/TICKET/REGCONFIRMATION/TOPICQUERY marked "not final... Implementations should not respond to or send these messages"; it was never deployed. The discv5.2 branch (PR #227, open since 2023) deletes it. TopDisc (2026) replaces it with the DISC-NG design. Nethermind (2026-07-01) plans to test topic discovery with `topic = keccak(rlp([fork_hash, fork_next]))` (`D/el-networking.md` 2026-07-01 __flcl).

**discv5.2 draft (PR #227, not merged).** `version = 0x0002`; new flag 3 "session message packet" (dropped, not answered with WHOAREYOU, if it cannot be decrypted); message classes request / response / notification; NAT hole punching via RELAYINIT notification (0x07) `[initiator-enr, target-id, nonce]` and RELAYMSG notification (0x08) `[initiator-enr, nonce]`: Alice's FINDNODE to Bob (behind an asymmetric NAT) times out, Alice asks relay R (which gave her Bob's ENR) to relay; Bob answers Alice with WHOAREYOU carrying her nonce, punching his NAT. Conflict: master TopDisc uses 0x07/0x08 for REGTOPIC/REGCONFIRMATION.

### 3.6 DNS discovery (EIP-1459)

Source: `R/devp2p/dnsdisc.md`, `R/eips/eip-1459.md` (status Stagnant, but deployed in geth since 2019-2020).
- URL: `enrtree://<base32 of 33-byte compressed signing key>@<domain>`, e.g. `enrtree://AM5FCQLWIZX2QFPNJAP7VUERCCRNGRHWZG3YYHIUV7BVDQ5FDPRT2@nodes.example.org`.
- Root TXT record: `enrtree-root:v1 e=<enr-root> l=<link-root> seq=<n> sig=<65-byte secp256k1 signature over keccak256 of the record without sig=, URL-safe base64>`.
- Subdomain = base32 of the abbreviated keccak256 of the entry. Entry types: `enrtree-branch:<h1>,<h2>,...`, `enrtree://<key>@<fqdn>` (link, only in the link subtree), `enr:<record>` (only in the ENR subtree). Each TXT ≤ 512 bytes (UDP DNS).
- Client: verify root signature and `seq` ≥ previously seen, resolve hashes, verify each content against its hash, traverse randomly, fetch lazily.
- Rationale: DNS "is a low-latency protocol that is pretty much guaranteed to be available"; one signature authenticates the whole Merkle tree; resolvers can block but not corrupt; root has a short TTL, leaves cache for days; links allow federation.
- Status in 2026: geth consumes lists published at ethdisco.net; Besu uses DNS discovery; Nimbus does not; Nethermind had a PR; developers agreed in July-August 2026 to keep it as a resilience fallback (`D/el-networking.md` 2026-07-29 to 2026-08-03: mysticryuujin, lightclient, usmans.info, cskiraly "I would argue the DNS is part of our resilience", rjected). The 2026 eclipse paper poisoned the DNS list by manipulating the crawler with 28 IPs over 100 days (section 3.18).

### 3.7 RLPx transport (protocol version 5)

Source: `R/devp2p/rlpx.md`; `R/eips/eip-8.md`; `R/eips/eip-706.md`; implementation details from go-ethereum `p2p/rlpx/rlpx.go` (`R/geth/rlpx.go`) and `p2p/peer.go`, `p2p/server.go`. "RLPx is named after the RLP serialization format. The name is not an acronym." Copyright 2014 Alex Leverington.

**ECIES as used by RLPx** (`rlpx.md` "ECIES Encryption"): secp256k1; `KDF(k, len)` = NIST SP 800-56 Concatenation KDF; `MAC` = HMAC-SHA-256; `AES` = AES-128-CTR. To encrypt `m` to `K_B`: random `r`, `R = r·G`, `S = Px` of `r·K_B`, `kE || kM = KDF(S, 32)`, random `iv`, send `R || iv || c || d` with `c = AES(kE, iv, m)`, `d = MAC(sha256(kM), iv || c || AUTHDATA)`. Overhead = 65 (uncompressed R) + 16 (IV) + 32 (MAC) = 113 bytes (`eciesOverhead` in `rlpx.go`).

**Handshake** (initiator = dialer; it must know the recipient's static public key from discovery or an enode/ENR):
```
auth          = auth-size || enc-auth-body
auth-size     = len(enc-auth-body), big-endian uint16 (plaintext, used as ECIES AUTHDATA)
auth-body     = [sig, initiator-pubk, initiator-nonce, auth-vsn=4, ...]
enc-auth-body = ecies.encrypt(recipient-pubk, auth-body || auth-padding, auth-size)
ack           = ack-size || enc-ack-body
ack-body      = [recipient-ephemeral-pubk, recipient-nonce, ack-vsn=4, ...]
enc-ack-body  = ecies.encrypt(initiator-pubk, ack-body || ack-padding, ack-size)
```
- `sig` (65 B recoverable) is made with the initiator's **ephemeral** private key over `static-shared-secret XOR initiator-nonce`, where `static-shared-secret = ecdh(initiator-static-priv, recipient-static-pub)` (go-ethereum `makeAuthMsg`: "Sign known message: static-shared-secret ^ nonce"). The recipient computes the same static secret and recovers the initiator's ephemeral public key from the signature (`handleAuthMsg`: `crypto.Ecrecover(xor(token, initNonce), sig)`). The ephemeral key is therefore never sent in clear; the spec text's "recovery of signature == keccak256(ephemeral-pubk)" describes the pre-EIP-8 format that had a hash field (devp2p issue #218 "sig missing from handshake's auth spec" is still open).
- Sizes: field sizes are sig 65, pubkey 64, nonce 32. Pre-EIP-8 fixed format: auth plaintext `sig(65) || keccak256(eph-pub)(32) || pubk(64) || nonce(32) || token-flag(1)` = 194 B → 307 B encrypted (EIP-8's detection pseudocode reads 307 bytes); ack plaintext `eph-pub(64) || nonce(32) || flag(1)` = 97 B → 210 B (derived: 97 + 113). EIP-8 format: RLP body padded; EIP-8 says "at least 100 bytes of junk data... a random amount in range [100, 300] is recommended"; go-ethereum appends `mrand.Intn(100) + 100` zero bytes, i.e. 100-199 bytes, and rejects handshake messages with `size > 2048`. Typical EIP-8 auth on the wire ≈ 2 + 113 + ~170 (RLP) + 100-199 padding ≈ 385-485 bytes (my arithmetic from the go-ethereum code).
- Steps (`rlpx.md`): 1 initiator sends auth; 2 recipient decrypts and verifies; 3 recipient builds ack; 4 recipient derives secrets and sends its first encrypted frame (Hello); 5 initiator receives ack, derives secrets; 6 initiator sends Hello frame; 7-8 each side authenticates the first frame; 9 handshake complete "if MAC of first encrypted frame is valid on both sides".

**Secrets:**
```
static-shared-secret = ecdh.agree(privkey, remote-pubk)          (used only inside auth)
ephemeral-key        = ecdh.agree(ephemeral-privkey, remote-ephemeral-pubk)
shared-secret        = keccak256(ephemeral-key || keccak256(nonce || initiator-nonce))   (nonce = recipient-nonce)
aes-secret           = keccak256(ephemeral-key || shared-secret)
mac-secret           = keccak256(ephemeral-key || aes-secret)
```
Frame encryption is AES-256-CTR keyed with the 32-byte `aes-secret` and an all-zero IV, the same key/IV in both directions (go-ethereum `newHashMAC`/`initWithSecrets`: `iv := make([]byte, encc.BlockSize())`).

**Framing:**
```
frame             = header-ciphertext || header-mac || frame-ciphertext || frame-mac
header            = frame-size (24-bit BE) || header-data || header-padding (to 16 B)
header-data       = [capability-id, context-id]   (both always zero; geth writes 0xC2 0x80 0x80)
frame-ciphertext  = aes(aes-secret, frame-data || frame-padding (to 16 B))
```
**MAC.** Two running keccak256 states:
```
Initiator: egress-mac  = keccak256.init((mac-secret ^ recipient-nonce) || auth)
           ingress-mac = keccak256.init((mac-secret ^ initiator-nonce) || ack)
Recipient: the reverse.
header-mac-seed = aes(mac-secret, keccak256.digest(egress-mac)[:16]) ^ header-ciphertext
egress-mac      = keccak256.update(egress-mac, header-mac-seed)
header-mac      = keccak256.digest(egress-mac)[:16]
egress-mac      = keccak256.update(egress-mac, frame-ciphertext)
frame-mac-seed  = aes(mac-secret, keccak256.digest(egress-mac)[:16]) ^ keccak256.digest(egress-mac)[:16]
egress-mac      = keccak256.update(egress-mac, frame-mac-seed)
frame-mac       = keccak256.digest(egress-mac)[:16]
```
Per-frame overhead: 16 B header + 16 B header MAC + 16 B frame MAC + 0-15 B padding = 48-63 bytes. MACs are checked before decrypting. Because the MAC states absorb the full auth and ack packets, the handshake transcript is bound into every later MAC.

**Known issues** (`rlpx.md` "Known Issues in the current version"):
- "The frame encryption/MAC scheme is considered 'broken' because `aes-secret` and `mac-secret` are reused for both reading and writing. The two sides of a RLPx connection generate two CTR streams from the same key, nonce and IV. If an attacker knows one plaintext, they can decrypt unknown plaintexts of the reused keystream."
- The keccak-state MAC with AES inside is "an uncommon and overly complex way to perform message authentication but can be considered safe".
- `capability-id` and `context-id` are unused.
- Further (from the Tectonic Labs note, `R/pq/er_24413_pq_rlpx.md`): the recipient gets only implicit authentication; the initiator does not confirm that the recipient decrypted its ephemeral key until the first MAC'd frame. The handshake does give forward secrecy (ephemeral-ephemeral ECDH).

**Capability messaging.** Frame data = `msg-id || msg-data`, `msg-id` an RLP integer. Hello is sent uncompressed; after Hello, with p2p version ≥ 5, `frame-data = msg-id || snappyCompress(msg-data)` (EIP-706). "Messages carrying uncompressed data larger than 16 MiB should be rejected by closing the connection"; snappy's length header lets receivers check before inflating. The `eth` spec notes the practical limit is lower, "typically 10 MiB".

**Message-ID multiplexing.** IDs 0x00-0x0f are reserved for `p2p`. Shared capabilities (equal name and version; if several versions are shared the highest wins) get consecutive ID ranges from 0x10 upward, in alphabetical order of names (case-sensitive); each capability statically declares how many IDs it needs. Example: a node sharing `eth/68` (17 IDs, 0x00-0x10) and `snap/1` (8 IDs) gets `eth` at 0x10-0x20 and `snap` at 0x21-0x28. Capability names are at most 8 ASCII characters.

**`p2p` capability.** After the handshake both sides must send Hello or Disconnect.

| ID | Message | Content |
|---|---|---|
| 0x00 | Hello | `[protocolVersion=5, clientId, capabilities=[[cap, capVersion], ...], listenPort (legacy, ignore), nodeKey: B_64, ...]`; extra elements ignored; version differences ignored |
| 0x01 | Disconnect | `[reason]`; well-behaved hosts wait ~2 s before closing |
| 0x02 | Ping | `[]` |
| 0x03 | Pong | `[]` |

Disconnect reasons: `0x00` requested, `0x01` TCP sub-system error, `0x02` breach of protocol, `0x03` useless peer, `0x04` too many peers, `0x05` already connected, `0x06` incompatible p2p version, `0x07` null node identity, `0x08` client quitting, `0x09` unexpected identity in handshake, `0x0a` connected to self, `0x0b` ping timeout, `0x10` subprotocol-specific. Issue #221 (2023, open): clients use the reasons inconsistently.

Versions: v4 (EIP-8, Dec 2015; RLP handshake bodies, version numbers, ignore extra elements); v5 (EIP-706, Sept 2017; Snappy). go-ethereum: `baseProtocolVersion = 5`, `baseProtocolLength = 16`, `baseProtocolMaxMsgSize = 2 KiB`, `pingInterval = 15s`, `frameReadTimeout = 30s`, `frameWriteTimeout = 20s`, `defaultDialRatio = 3` (one third of slots for outbound dials), `defaultMaxPendingPeers = 50`, `inboundThrottleTime = 30s` (`R/geth/p2p_*.go`).

### 3.8 Fork identifier (EIP-2124, EIP-6122)

- `FORK_HASH` = IEEE CRC32 (4 bytes) of the genesis hash followed by each past fork's activation block number (uint64 BE, ascending, deduplicated); EIP-6122 (Final, 2022) appends fork timestamps after block numbers for post-Merge, time-scheduled forks. `FORK_NEXT` = next known fork block/timestamp or 0. `forkid = RLP([FORK_HASH, FORK_NEXT])`.
- Mainnet examples: `0xfc64ec04` genesis, `0x97c2c34c` Homestead (1150000), `0x91d1f948` DAO (1920000); Fusaka `0x5167e2a6`, BPO1 `0xcba2a1c0`, BPO2 `0x07c9462e` (EIP-7607 meta).
- Validation: (1) equal hashes → disconnect only if remote `FORK_NEXT` has already passed locally (1a), else connect (1b); (2) remote hash is a subset of local past forks and remote `FORK_NEXT` equals the next local fork → connect (remote syncing); (3) remote hash is a superset completable by local future forks → connect (local syncing); (4) else reject.
- Rationale: 4 bytes because all ENR entries share 300 bytes; CRC32 instead of a cryptographic hash because "peers can lie anyway"; only the next fork is announced because future forks can be postponed. Carried both in the `eth` Status (eth/64+) and in the ENR `eth` entry. EIP-2364 kept it in Status because discovery is "fuzzy" (ENR/868 not mandatory; DNS or other discovery still needs filtering).
- Merge: `FORK_NEXT` for the transition used `FORK_NEXT_VALUE` because the transition block could not be known in advance (EIP-3675).

### 3.9 The `eth` protocol

Source: `R/devp2p/caps/eth.md` (current text says "The current protocol version is **eth/72**"; README still says eth/70), plus snapshots `eth-68-at-5713591.md`, `eth-69-at-bc76b98.md`, `eth-70-at-e2e8900.md`, and the EIPs.

**Basic operation.** First message is Status; afterwards two disjoint tasks: chain synchronization and transaction exchange. RLPx limit 16.7 MiB per message, "practical limits for the eth protocol are lower, typically 10 MiB"; peers sending larger messages should be disconnected; per-message soft limits on requests/responses. Since the Merge, "there is no builtin mechanism within this protocol to determine the canonical chain head"; the head comes from the CL.

**Chain sync with eth.** Fetch headers from head down to genesis with GetBlockHeaders, optionally as a skeleton using `skip` then filled from many peers; then bodies with GetBlockBodies (validated against headers: `txs-root`, `withdrawals-root`, `ommers-hash`); execute. State sync (fast/snap): pick a pivot near the head, download its state (eth/63-66: GetNodeData; eth/67+: `snap`), download receipts via GetReceipts because they are not produced without execution.

**Version history.**

| Version | Date (EIP/spec) | Change | Reason |
|---|---|---|---|
| PoC versions | 2014-2015 | `0x00` PoC-1, `0x01` PoC-2, `0x07` PoC-3, `0x09` PoC-4, `0x17` PoC-5, `0x1c` PoC-6 | development phase |
| eth/60 and below | 2015 | Frontier-era hash-chain download: GetBlockHashes 0x03 `[hash, max-blocks]`, BlockHashes 0x04, GetBlocks 0x05, Blocks 0x06 `[[header, transactions, ommers], ...]` | |
| eth/61 | 2015 | added BlockHashesFromNumber 0x08 `[number, max-blocks]` (download hashes in ascending order) and the latest block number in Status | ascending sync (downloading hashes backwards from an unverified head was slow and attackable) |
| eth/62 | 2015 | NewBlockHashes extended with numbers; block number removed from Status; GetBlockHashes/BlockHashes/GetBlocks/Blocks replaced by GetBlockHeaders/BlockHeaders/GetBlockBodies/BlockBodies; BlockHashesFromNumber removed | header-first sync: headers can be validated (PoW) before bodies, and fetched in parallel by skeleton |
| eth/63 | 2016 | added GetNodeData 0x0d, NodeData 0x0e, GetReceipts 0x0f, Receipts 0x10 | "fast sync" (download state trie nodes by hash plus receipts, no execution) |
| eth/64 | Nov 2019, EIP-2364 | Status gains `forkid` | detect incompatible chains/rules before sync |
| eth/65 | Jan 2020, EIP-2464 | NewPooledTransactionHashes 0x08, GetPooledTransactions 0x09, PooledTransactions 0x0a | bandwidth: txs were broadcast in full to all peers; two-tier announce/fetch like blocks |
| eth/65 + typed txs | Apr 2021, EIP-2976 | typed transactions and receipts accepted on the wire with no version bump; spec gained full encodings of consensus objects | Berlin (EIP-2718); devp2p kept type-agnostic |
| eth/66 | Apr 2021, EIP-2481 | `request-id` (64-bit) added to all request/response pairs | match out-of-order responses, disambiguate empty responses; align with les |
| eth/67 | Mar 2022 (spec), EIP-4938 | GetNodeData 0x0d / NodeData 0x0e removed | hash-keyed trie node lookup impossible for path-based storage; "The wire protocol should accurately reflect the capabilities of clients"; snap replaces it |
| eth/67 + withdrawals | 2023 (Shanghai), EIP-4895 | header `withdrawals-root`, body `withdrawals`; no version bump | backwards-compatible validity change (changelog heading says "March 2022"; see section 9) |
| eth/67 + Merge | Sept 2022, EIP-3675 | NewBlockHashes 0x01 and NewBlock 0x07 deprecated: "nodes should no longer send... and must discard them"; no version bump, codes stay assigned | only the beacon chain can validate blocks; block gossip moved to CL |
| eth/68 | Oct 2022 (EIP), shipped 2023, EIP-5793 | NewPooledTransactionHashes = `[txtypes: B, [txsize₁: P, ...], [txhash₁: B_32, ...]]` | blob txs (EIP-4844) are large; receivers need type and size to decide, throttle and load-balance fetches |
| eth/69 | Apr-May 2025, EIP-7642 | Status = `[vsn, networkid, genesis, forkid, earliest, latest, latestHash]` (no `td`, no `blockhash`); BlockRangeUpdate 0x11 `[earliest, latest, latestHash]`; receipts = `[tx-type, post-state-or-status, cumulative-gas, logs]` with no bloom | history expiry (peers must announce what history they keep); TD meaningless after the Merge; ~530 GB of regenerated blooms per sync |
| eth/70 | EIP-7975 (Last Call), spec merged 2026-03-30 | GetReceipts `[request-id, firstBlockReceiptIndex, [blockhash, ...]]`; Receipts `[request-id, lastBlockIncomplete: {0,1}, [[receipt, ...], ...]]` | receipt list of one block can exceed 10 MiB at ~83M gas |
| eth/71 | EIP-8159 (Last Call), spec merged 2026-06-04 | header `block-access-list-hash`; GetBlockAccessLists 0x12, BlockAccessLists 0x13 | BALs (EIP-7928, Amsterdam) for sync and parallel execution |
| eth/72 | EIP-8070 (Last Call), spec merged 2026-07-02 | NewPooledTransactionHashes gains `cells: B_16`; PooledTransactions elides blobs for type 3; GetCells 0x14, Cells 0x15 | sparse blobpool: ~4× less blob bandwidth |
| eth/73 | EIP-8408 (Draft, 2026-09-01) and competing EIP-8437 PR #12423 | 8408: indexed mask table in GetCells/Cells; 8437: NewProofWrapperHashes 0x16, GetProofWrappers 0x17, ProofWrappers 0x18 | heterogeneous cell requests / proof wrapper propagation |
| eth/74 | EIP-8498 PR #12551 (2026-10-20) | GetStarkProofs 0x19 / StarkProofs 0x1a | EIP-8288 STARK proofs |

Three different EIPs carried the title "eth/70": EIP-7542 (Withdrawn), EIP-7639 (Stagnant), EIP-7975 (became eth/70). See decision records.

**Current message table (eth/72, devp2p master).**

| ID | Message | Encoding | Notes |
|---|---|---|---|
| 0x00 | Status | `[vsn: P, networkid: P, genesis: B_32, forkid, earliest: P, latest: P, latestHash: B_32]` | network IDs: 0 Olympic, 1 Frontier/mainnet, 2 Morden, 3 Ropsten, 4 Rinkeby, 5 Goerli |
| 0x01 | NewBlockHashes | `[[blockhash, number], ...]` | deprecated since the Merge; peers that keep sending it "should be disconnected" (PR #280, 2026-08-27) |
| 0x02 | Transactions | `[tx₁, tx₂, ...]` | at least one new tx; never resend in a session or back to the source |
| 0x03 | GetBlockHeaders | `[request-id, [startblock: {P, B_32}, limit, skip, reverse: {0,1}]]` | |
| 0x04 | BlockHeaders | `[request-id, [header, ...]]` | soft limit 2 MiB |
| 0x05 | GetBlockBodies | `[request-id, [blockhash, ...]]` | |
| 0x06 | BlockBodies | `[request-id, [block-body, ...]]`, `block-body = [transactions, ommers, withdrawals]` | soft limit 2 MiB |
| 0x07 | NewBlock | `[block, td]` | deprecated since the Merge |
| 0x08 | NewPooledTransactionHashes | `[txtypes: B, [txsize, ...], [txhash, ...], cells: B_16]` | soft limit 4096 items (~150 KiB) |
| 0x09 | GetPooledTransactions | `[request-id, [txhash, ...]]` | soft limit 256 hashes (8 KiB) |
| 0x0a | PooledTransactions | `[request-id, [tx, ...]]` | same order as request, gaps allowed; for type 3 the blob data is elided (eth/72) |
| 0x0b-0x0e | (unused; 0x0d/0x0e were GetNodeData/NodeData until eth/66) | | |
| 0x0f | GetReceipts | `[request-id, firstBlockReceiptIndex, [blockhash, ...]]` | |
| 0x10 | Receipts | `[request-id, lastBlockIncomplete, [[receipt, ...], ...]]` | soft limit 2 MiB; incomplete flag if the last list would overflow 10 MB |
| 0x11 | BlockRangeUpdate | `[earliest, latest, latestHash]` | disconnect if `earliest > latest`; "about once every two minutes" (EIP-7642: at most once per epoch) |
| 0x12 | GetBlockAccessLists | `[request-id, [blockhash, ...]]` | only post-Amsterdam, within retention |
| 0x13 | BlockAccessLists | `[request-id, [bal, ...]]` | `0x80` for unavailable; soft limit 2 MiB |
| 0x14 | GetCells | `[request-id, [txhash, ...], cells: B_16]` | soft limit 64 hashes |
| 0x15 | Cells | `[request-id, [txhash, ...], [[cell: B_2048, ...], ...], cells: B_16]` | soft limit 2 MiB; blob-major order (PR #291, 2026-10-30): cell of blob `b` at the `i`-th set index is at `b * popcount(cells) + i` |

The `eth` capability therefore uses 22 message IDs (0x00-0x15) in eth/72.

**Encodings.** Header (2026): `[parent-hash, ommers-hash, coinbase, state-root, txs-root, receipts-root, bloom: B_256, difficulty, number, gas-limit, gas-used, time, extradata, mix-digest, block-nonce: B_8, basefee-per-gas, withdrawals-root, blob-gas-used, excess-blob-gas, parent-beacon-root, requests-hash, block-access-list-hash]`; fields appear per fork (London, Shanghai, Cancun, Prague, Amsterdam). Post-Merge `ommers-hash` must be the empty hash. Transactions: legacy RLP list or `tx-type || tx-data` (EIP-2718). Receipts on the wire (eth/69+): `[tx-type, post-state-or-status, cumulative-gas, logs]`; the receiver re-encodes to consensus form and recomputes blooms to check `receipts-root`. Open PR #283: EIP-8141 frame transactions (type 0x06) need a different receipt shape `[tx-type, cumulative-gas, payer, [[status, [execution-gas-used, state-gas-used], logs], ...]]`. BAL: `[address, storage-changes, storage-reads, balance-changes, nonce-changes, code-changes]`, `block-access-index` 0 = pre-execution, 1..n = txs, n+1 = post-execution; open PRs #284/#289 change slot/value types to integers (EIP-8159 uses `P`, devp2p master `B_32`).

**Transaction validity for pool exchange** (`eth.md`): known `tx-type` (disconnect on unknown type), valid signature, `gas-limit` ≥ intrinsic gas, balance ≥ `gas-limit * gas-price + value`, `nonce` ≥ account nonce; nonce-gap policy is up to implementations; "it is common practice to reject encoded transactions larger than 128 kB"; "implementations must not disconnect peers for sending invalid transactions" because validation rules may differ slightly.

**Block propagation (PoW era only).** On NewBlock: check PoW of the header, forward the full block to ~√(peers), import, then send NewBlockHashes to all peers not yet notified. Never echo an announcement back. Since the Merge none of this applies.

### 3.10 State sync: fast sync, snap/1, snap/2

**Full and fast sync (2015-2021).** Full sync executes all blocks from genesis (2021: 1.03 billion txs, "8-10 days" on a powerful machine). Fast sync (eth/63) trusted a block with 64 PoWs on top and downloaded the state trie of HEAD-64 node by node with GetNodeData: ~675 million trie nodes; batched 384 per request = 1.75 million round trips; at 50 ms RTT to 10 peers ≈ 150 min of latency; each 384-node request = 2.7 thousand LevelDB reads (7 levels) ≈ 37 ms at 100k IOPS, +108 min; 675M hashes uploaded = 21 GB; total "6.3 hours doing nothing, just waiting for data" (`R/history/blog-2021-geth-v1.10.0.md`). Root cause: trie nodes are keyed by hash, so they can only be fetched one by one and served by random reads.

**Snapshot acceleration.** Geth's flat "dynamic snapshot" (geth PR #20152) stores accounts and slots by hash in a flat layout with 128 in-memory diff layers on top; state reads go from O(log N) to O(1) ("about 8 database lookups per account read" saved at 140M accounts); a single trie access otherwise amplifies "into 25-50 random disk accesses"; iterating all accounts takes 7 min vs 9 h 30 m for the trie; cost ~15-25 GB extra disk and 9-10 h initial generation (`R/history/blog-2020-...`, `blog-2021-...`).

**snap/1 messages** (`R/devp2p/caps/snap-v1-at-0dfc043.md`), a "dependent satellite" of `eth`:

| ID | Message | Encoding |
|---|---|---|
| 0x00 | GetAccountRange | `[reqID, rootHash, startingHash, limitHash, responseBytes]` |
| 0x01 | AccountRange | `[reqID, [[accHash, accBody (slim)], ...], proof]` |
| 0x02 | GetStorageRanges | `[reqID, rootHash, accountHashes, startingHash, limitHash, responseBytes]` |
| 0x03 | StorageRanges | `[reqID, [[[slotHash, slotData], ...], ...], proof]` |
| 0x04 | GetByteCodes | `[reqID, [hash, ...], bytes]` |
| 0x05 | ByteCodes | `[reqID, [code, ...]]` (request order, gaps skipped) |
| 0x06 | GetTrieNodes | `[reqID, rootHash, [[accPath, slotPath1, ...], ...], bytes]` (by path, compact-encoded partial paths) |
| 0x07 | TrieNodes | `[reqID, [node, ...]]` |

Rules: always respond; empty reply if the root is not among the last 128 blocks; at least one item; range responses carry boundary Merkle proofs for the start hash (even if absent) and the last returned item, which defeats "gapped replies"; responses capped by bytes not counts ("makes the network traffic more deterministic"); slim account format (empty list for empty code hash and empty storage root, saving 32+32 bytes per plain account). Bytecode heuristic: average contract 5-6 KB, so ~80-100 codes per 512 KB request.

**snap/1 algorithm.** Download account and storage ranges against the pivot root; when the pivot moves (the 128-block window ≈ 15-25 min) keep iterating forward with the new root; at the end the flat state is a patchwork of roots R₀...Rₙ, fixed by "healing": a fast-sync-style trie walk from the latest root fetching only differing trie nodes with GetTrieNodes, iterating until no differences remain. Benchmark at block ~11,177,000 (accounts 107,598,788 @ 19.70 GiB; codes 319,654 @ 1.48 GiB; slots 365,787,020 @ 49.88 GiB; 617,045,138 trie nodes):

| | Time | Upload | Download | Packets | Serving disk reads |
|---|---|---|---|---|---|
| eth (fast) | 10h50m | 20.38 GB | 43.8 GB | 1607M | 15.68 TB |
| snap | 2h6m | 0.15 GB | 20.44 GB | 0.099M | 0.096 TB |

Heal added 541,260 trie nodes (160.44 MiB). The weakness: healing is iterative discovery, small payloads, random reads, unknown progress; with ~1,000 nodes deleted and 2,000 added per block it may never converge on slow machines (geth issues #23191 "2+ weeks", #25945, #25898; `R/forum/er_24333.md`). 2022 data point: account/storage phase ~8 h 13 m for 198.65 GiB state, heal ~3 h (2,788,627 nodes @ 756 MiB), snapshot regeneration 3 h 30 m (`D/snap-sync.md` 2022-09-05/06 holiman); holiman: heal "Best case a few hours. Worst case never finishes".

**snap/2 (EIP-8189, Last Call; devp2p spec merged 2026-07-01; geth PR #34626 merged 2026-06-11).** Removes GetTrieNodes 0x06 / TrieNodes 0x07 (IDs reserved) and adds GetBlockAccessLists 0x08 `[request-id, [blockhash, ...], bytes]` and BlockAccessLists 0x09 `[request-id, [bal, ...]]` (positional, `0x80` for missing, tail truncation, 2 MiB default). Algorithm: pivot `P` ≈ HEAD-64; bulk download flat state; as the chain moves to `P+K`, fetch BALs `P+1..P+K`, verify against `block-access-list-hash`, apply their post-values to the flat state; repeat; finally build the tries once and check the root. "In v1, we synchronize the trie and derive the leaves (flat states), in v2, we synchronize the leaves (flat state) and rebuild the trie" (`D/el-networking.md` 2026-03-09 garyrong). Reorg past the pivot: with common ancestor `W`, fetch orphaned BALs `W+1..P`, delete entries mutated only on the old fork, re-fetch them by range, apply new-fork BALs; if orphaned BALs are gone, restart. Hence the new retention rule: serving peers keep BALs of canonical and non-canonical blocks for the EIP-7928 window (≥ weak subjectivity period). Size: 64 blocks × ~72.4 KiB ≈ 4.5 MiB, 2-3 responses (`R/forum/er_24333.md`; EIP-7928 now reports ~92.1 KiB compressed at 60M gas).

### 3.11 Transaction propagation and the pools

**Spec rules** (`eth.md` "Transaction Exchange"): on connect, both sides announce their whole pool via NewPooledTransactionHashes; receivers request unknown ones with GetPooledTransactions; new txs go in full (Transactions) to "a small, random fraction of connected peers" and as hashes to all others; never send a tx to a peer known to have it (per-peer known-hash sets). Blob txs (EIP-4844): "Nodes MUST NOT automatically broadcast blob transactions to their peers. Instead, those transactions are only announced using `NewPooledTransactionHashes` messages, and can then be manually requested via `GetPooledTransactions`." The devp2p `eth.md` itself never stated this rule before the 2026 cell section; it lives in EIP-4844.

**Network form of blob txs.** EIP-4844: `rlp([tx_payload_body, blobs, commitments, proofs])` in PooledTransactions, plain payload in BlockBodies. EIP-7594 (Fusaka): `rlp([tx_payload_body, wrapper_version=1, blobs, commitments, cell_proofs])` with `CELLS_PER_EXT_BLOB` (128) proofs per blob, blobs unextended; the sender computes cell proofs because computing them is expensive and checking is cheap. eth/72: blobs field sent as `0xc0` (empty list) in PooledTransactions; cells fetched separately.

**go-ethereum implementation (master b05eff09, `R/geth/eth_handler.go`, `R/history/geth-txpool-fetcher-broadcast-2026.md`).**
- `BroadcastTransactions`: blob txs and txs larger than `txMaxBroadcastSize = 4096` bytes are announced only (PR #27618, 2023); other txs go in full to `ceil(sqrt(len(peers)))` peers and as announcements to the rest.
- The √n set is chosen per sender: peers are sorted by `siphash(key, self-ID || peer-ID || tx-sender)`, so all txs of one account follow the same paths (PR #29034, 2024). Reason: random per-tx choice gave every peer "a sequence of nonce-gapped transactions" and "propagation will be choked from that point onward"; PR #31714 (2025) added hysteresis to the selection.
- Fetcher (`eth/fetcher/tx_fetcher.go`): `maxTxAnnounces = 4096` unique announced hashes per peer, `maxTxRetrievals = 256` per request, `maxTxRetrievalSize = 128 KiB` (≈ one blob tx at a time), `txArriveTimeout = 500ms` (wait for a direct broadcast before requesting an announced tx), `txGatherSlack = 100ms`, `txFetchTimeout = 5s`, `maxTxUnderpricedSetSize = 32768`, `maxTxUnderpricedTimeout = 5min`.
- Legacy pool (`core/txpool/legacypool`): `txSlotSize = 32 KiB`, `txMaxSize = 4 * txSlotSize` = 128 KB; `PriceLimit = 1` wei, `PriceBump = 10` (%), `AccountSlots = 16`, `GlobalSlots = 4096 + 1024`, `AccountQueue = 64`, `GlobalQueue = 1024`, `Lifetime = 3h`. Never propagates or announces txs behind a nonce gap (`D/el-networking.md` 2025-10-08 cskiraly).
- Blob pool (`core/txpool/blobpool`, Péter Szilágyi's design comment, `R/history/geth-blobpool-design-2026.md`): disk-backed; `Datacap = 10 GiB / 4` ("/4 handicap for rollout"), `PriceBump = 100` ("either have patience or be aggressive, no mushy ground"); blob txs "should only ever be announced"; replacements expensive; cancellations are a DoS vector, so originally "nonce-gapped blob txs are disallowed" and an account with blob txs cannot also have non-blob txs; announce only txs close to includable; blobs of included txs kept in a "limbo" store until finality because a reorg cannot recover them from blocks. Eviction priority on a log scale: `jumps = floor(log1.125(txfee) - log1.125(basefee))`, `blobfeeJumps = floor(log1.17(txBlobfee) - log1.17(blobfee))`, `priority = min(deltaBasefee, deltaBlobfee, 0)`. In 2026 a small reorder buffer was added (`gappedLifetime = 1 min`, `maxGapped = 128`) because blob txs fetched from many peers arrive out of order. Other clients differ: Besu keeps gapped txs, including blobs, in a memory-bounded "Sparse" layer (`D/el-networking.md` 2025-10-08 fab_10).
- EIP-4844 itself recommends a 1.1× blob-fee bump for replacement (survey of `R/eips/eip-4844.md`); geth uses 100%.

**Sparse blobpool (EIP-8070, eth/72; geth PR #34047 merged 2026-07-15).** For each new type 3 tx hash a node is a *provider* with probability p = 0.15 (fetch full blobs, GetCells with an all-ones mask, re-announce with all ones) or a *sampler* (fetch only the tx with GetPooledTransactions; after ≥ 2 distinct provider announcements fetch the cells of its CL custody columns, plus `C_extra = 1` random column when asking a provider, "sampling noise" against fake providers). Builders run "eager mode" (p = 1). Supernodes load-balance and reconstruct from 64 columns. Average bandwidth ≈ 0.15 + 0.85/8 ≈ 0.25 of today. With D = 50 peers: P(≥ 3 providers) = 98.6%, P(no provider) = 0.03%. The EL learns the custody set from `engine_forkchoiceUpdatedV4(..., custodyColumns)`; the CL gets cells via `engine_getBlobsV4(versioned_blob_hashes, indices_bitarray)`. The devp2p text makes p a local value ≥ `MIN_P = 0.15` and sets `AVAILABILITY_THRESHOLD = 2`; geth flag `txpool.fetchprobability` (0.15-1.0) for testing (`D/sparse-blobpool.md` 2026-06-18). Normative peer scoring was considered and dropped as "brittle". Motivation: Fusaka devnets showed EL bandwidth ~4-5× CL bandwidth, dominated by the blobpool. Debates: `sources/notes/discord-el-networking-blobs-slots.md`.

**eth/73 (EIP-8408 Draft).** Adds an indexed form to GetCells/Cells: `[request_id, [hash...], [mask...], mask_ids: B]`, 1-64 hashes, 1-64 unique masks in first-reference order, one byte per hash; the shared form MUST be used when masks are equal. Evidence so far: one devnet window with "92 scheduling batches contained zero fragmented batches", so it is "a draft for evaluating a conditional optimization". A competing "eth/73" (EIP-8437, PR #12423) proposes proof wrapper messages 0x16-0x18.

**Other mempool drafts.** EIP-8077 adds sender address and nonce per announced tx (`[txsource: B_20...]`, `[txnonce: P...]`) so fetchers can schedule around nonce gaps as nodes move to partial pool views. EIP-8094 "eth/vhash" separates blob sidecars from type 3 txs (GetPooledBlobs/PooledBlobs by versioned hash) so a replace-by-fee does not re-ship unchanged blobs (`D/el-networking.md` 2025-12-02 cskiraly).

**Peer management.** Geth drops a random peer periodically when a pool (inbound or dialed) is full ("induced churn", PR #31476, 2025); CHAMP (geth v1.17.5, PR #34702) protects the top peers in independent dimensions (recent-included and recent-finalized txs first delivered by the peer; request latency in progress, PR #34771), leaving ≥ 70% of each pool to churn (`R/forum/er_26074.md`).

### 3.12 History expiry on the wire

- EIP-4444 (Draft): stop serving headers, bodies and receipts older than `HISTORY_PRUNE_EPOCHS` (changed from 33024 to 14299 on 2026-09-28 to match the Gloas block-request window). EIP-7927 (Meta, Stagnant): pre-merge history may be dropped (Sepolia from 2025-05-01, mainnet after Pectra); data available as Era1 files, via Portal, or via EIP-7801.
- eth/69 Status and BlockRangeUpdate announce `[earliest, latest, latestHash]`; headers are assumed available from genesis. BlockRangeUpdate also detects "a node surrounded by syncing peers".
- Competing designs: EIP-7542 (Status `blockRange` + RequestBlockRange 0x0b/SendBlockRange 0x0c, Withdrawn), EIP-7639 (eth/70 that refuses pre-PoS bodies/receipts before block 15537393, Stagnant), EIP-7801 `etha` (separate capability with a 10-bit bitmask over 106,496-block spans repeating every 1,064,960 blocks, multiples of Era1's 8,192; Draft).
- Receipts size: measured mainnet average 212.13 KB/block, max 534.66 KB over 100 blocks; a single 10M-gas airdrop tx had a 470 KB receipt (`D/el-networking.md` 2026-02-12 __flcl). EIP-7975 caps one tx receipt at 2 MiB of logs via EIP-7825's 16,777,216 gas cap.

### 3.13 The Merge and the Engine API seam

Source: `R/engine-api/` (execution-apis @ 68d76a5b), `R/engine-api/eip-3675.md`.
- **Head selection moved to the CL.** EL fork choice follows `POS_FORKCHOICE_UPDATED` events (= `engine_forkchoiceUpdated`); "'Optimistic' updates to the head MUST NOT be made". eth has no head-selection mechanism any more.
- **devp2p rules (EIP-3675 "Network")**: SHOULD NOT send NewBlockHashes/NewBlock for descendants of a terminal PoW block; MUST discard them from `FIRST_FINALIZED_BLOCK`; MUST remove the handlers from the next finalized block; SHOULD disconnect peers that keep sending them. Rationale: only the beacon network can validate blocks, so EL block gossip "will become unsafe"; not gossiping reduces load and "unknown security properties". No new eth version; codes 0x01/0x07 stay assigned in eth/72.
- **What survives on devp2p after the Merge:** tx/blob pool exchange, history and state sync (headers, bodies, receipts, BALs, snap), peer discovery. Blocks arrive from the CL in `engine_newPayload`.
- **Transport/auth.** JSON-RPC on a separate port, default 8551; JWT `HS256` with a 32-byte hex secret (`jwt.hex`), `iat` within ±60 s; HTTP authenticates every request, WebSocket only the upgrade, IPC none; JWT "does not protect against sniffing or replay". Error codes -38001 Unknown payload, -38002 Invalid forkchoice state, -38003 Invalid payload attributes, -38004 Too large request, -38005 Unsupported fork, -38006 Too deep reorg.
- **Methods by fork.** Paris: `newPayloadV1`, `forkchoiceUpdatedV1`, `getPayloadV1`, `exchangeTransitionConfigurationV1` (deprecated in Cancun). Shanghai: V2 with withdrawals, `getPayloadBodiesByHashV1/ByRangeV1` (≥ 32 entries). Cancun: `newPayloadV3(payload, expectedBlobVersionedHashes, parentBeaconBlockRoot)`, `forkchoiceUpdatedV3`, `getPayloadV3` (blobsBundle, `shouldOverrideBuilder`), `engine_getBlobsV1`. Prague: `newPayloadV4(+executionRequests)`, `getPayloadV4`. Osaka: `getPayloadV5` (cell proofs), `getBlobsV2`, `getBlobsV3`. Amsterdam (Glamsterdam, not live): `newPayloadV5` (BAL, `slotNumber`, timeout 6 s), `getPayloadV6`, `getPayloadBodiesByHash/RangeV2`, `forkchoiceUpdatedV4(state, PayloadAttributesV4, custodyColumns)`, `getBlobsV4`. Bogota (FOCIL draft): `newPayloadV6`, `getInclusionListV1` (≤ 8192 bytes), `forkchoiceUpdatedV5`. Always: `engine_exchangeCapabilities`, `engine_getClientVersionV1`. Payload status: `VALID`, `INVALID`, `SYNCING`, `ACCEPTED`, `INVALID_BLOCK_HASH` (V1 only).
- **getBlobs.** V1 (PR #559, 2024): `BlobAndProofV1 {blob 131072 B, proof 48 B}` per hash or `null`, ≥ 128 hashes supported; lets the CL use blobs already in the EL pool instead of waiting for gossip (reported hit rate 70-80%). V2 (Osaka): all-or-nothing, 128 cell proofs per blob; partial responses were added (PR #671) and reverted (PR #676, ACDT 2025-07-21) to keep V2 simple. V3 (PR #719, 2026-01-12): per-blob `null`s, for gossipsub partial messages. V4 (PR #774, 2026-05-01): cells by `indices_bitarray`, `BlobCellsAndProofsV1`, `null` per missing cell; replaces V3 (`D/sparse-blobpool.md` 2026-06-16 bosulmun).
- **Binary Engine API.** EIP-8178 (SSZ transport, Draft) and the merged draft `refactor.md`/`refactor-ssz.md` (REST + SSZ, HTTP/2, `Eth-Execution-Version` header, JWT unchanged). Measured `getPayloadV5` at 72 blobs: ~9.9 MB SSZ vs 19.9 MB JSON; encode time 5-36 ms vs 63-446 ms (ethresear.ch 24324, `R/engine-api/forum/`).

### 3.14 Retired and side capabilities

- **les (Light Ethereum Subprotocol), les/1-les/4.** Server-assisted light clients: CHTs every 32,768 blocks (after 2048 confirmations), BloomBits trie, flow control by buffer (`flowControl/BL`, `MRR`, `MRC` with `MaxCost = BaseCost + ReqCost * N`), StopMsg/ResumeMsg since les/3, `vflux` payments in the ENR (2021). Removed from geth on 2023-11-23 (PR #28586): "Since the merge the light client has been broken and it is hard to maintain it alongside the normal client."
- **pip/1 (Parity Light Protocol).** LES variant with token-bucket credits, CHT every 2048 blocks, batched requests; the official spec on wiki.parity.io was deleted; died with OpenEthereum.
- **wit/0 (Trinity, Oct 2020).** GetBlockWitnessHashes 0x01 `[reqID, blockHash]` / BlockWitnessHashes 0x02: trie node hashes read by a block, for beam sync (after 22 h of beam sync the median block still needed > 300 new trie nodes, 30 s per block at 100 ms RTT). Hashes are unverifiable before import; Trinity was discontinued. Separate from the newer stateless/zkEVM witness work.
- **shh (Whisper, EIP-627)** and **bzz (Swarm)**: devp2p capabilities of the "world computer" vision; EIP-706 still lists them as reasons to compress at the devp2p layer. Whisper removed from geth 2020-09-08 (PR #21487); Swarm moved to its own network.

### 3.15 Proposed QUIC/WebTransport transport (devp2p PR #276, draft, updated 2026-11-17)

- Goal: "connectivity from browsers, and between each other" for EL nodes.
- Self-signed TLS certificate with a two-week lifetime; P-256 key exchange support; MUST support `TLS_AES_128_GCM_SHA256`; at least one extension (browser compatibility).
- ENR key `qh` = SHA-256 of the DER certificate (32 bytes, or 64 for current + next); needed for WebTransport `serverCertificateHashes` pinning; non-browser clients should also verify.
- Capabilities offered in `WT-Available-Protocols`; the server answers on the first bidirectional stream with `handshake = [id-proof, capabilities]`.
- Node ID binding: `id-proof = sign(nodekey, challenge)`; browser: `challenge = "ENR-key-proof-v1=" || hex(nonce)` with a 32-byte dialer nonce; node-to-node: `challenge = "ENR-key-proof-v1=" || hex(tls-exported-key)` from an RFC 5705 exporter with label `ENR key binding v1`, length 32; the dialer replies with its own proof.
- devp2p framing inside streams: `frame = msg-id (1 byte) || frame-size (24-bit) || snappyCompress(msg-data)`, 16 MiB decompressed limit. ALPN `h3` (used only for the Extended CONNECT upgrade).
- Review (MarcoPolo, sukunrt, raulk, healthykim): why not bind the node key in a PKIX certificate extension as libp2p does; resumption semantics; the draft's priority is browser connectivity.

### 3.16 Client deployment state (late 2026)

- Discovery defaults (`D/el-networking.md` 2026-10-07 yorickdowne, from `--help`): Erigon discv5 (discv4 switch exists), Ethrex v4+v5, Geth v4+v5, Nethermind v4+v5, Nimbus EL discv5 only, Reth v4+v5, Besu v4 by default in v26.9.0 with v4+v5 default in its next release. Tracker: notes.ethereum.org/@cskiraly/el-discovery-v5-tracker. Proposed deadlines (2025-11-27 cskiraly): v5 support by 2026-01-15, v5 on by 2026-01-31, v4 off by default after 2026-03-31; Nethermind suggested deprecating v4 at Glamsterdam.
- Geth shares one UDP port for v4 and v5 with a fall-through: a packet that does not parse as v4 is handed to v5 (`D/el-networking.md` 2026-05-20 cskiraly); Reth does the reverse.
- eth versions: geth dropped eth/68 on 2026-02-28 and implements eth/69-72 (and snap/1, snap/2).
- July 2026 Kurtosis test: only geth, Nethermind and ethrex bootstrap discv5 from an enode; others need an ENR (`D/el-networking.md` 2026-07-29 cskiraly).

### 3.17 Post-quantum exposure of each mechanism

Analysis assembled from the specs above; the attack model is a cryptographically relevant quantum computer (CRQC) that can solve secp256k1/P-256 discrete logs (Shor). Hashes (Keccak, SHA-256) and symmetric ciphers (AES, HMAC) keep ≥ 128-bit security under Grover with 256-bit keys/outputs; AES-128 drops to ~64-bit against Grover in theory.

| Mechanism | EC dependency | What a CRQC breaks | Harvest-now-decrypt-later? |
|---|---|---|---|
| Node identity (static secp256k1 key, published in ENR/enode) | the identity itself | derive any node's private key from its public node ID: impersonate any node, forge its ENRs, pass its RLPx and discv5 handshakes; targeted eclipse/MITM | n/a |
| ENR "v4" signatures | ECDSA secp256k1 | forge records for any identity (fake endpoints, fake fork IDs) | n/a |
| discv4 | ECDSA on every packet (recoverable signature = identity) | forge any packet from any node; amplification and table poisoning with "verified" identities | plaintext anyway |
| discv5 | ECDH (ephemeral × recipient static) + ECDSA `id-signature` | recover session keys from recorded handshakes (ephemeral pubkey is in the packet, recipient pubkey in the ENR) → decrypt recorded traffic; impersonate either side | yes (handshake is "not forward-secure"; even with forward secrecy, Shor recovers the ephemeral key) |
| DNS discovery | ECDSA over tree root | forge a signed list for any `enrtree://` key → eclipse new nodes | n/a |
| RLPx handshake | ECIES (static ECDH), ECDSA by ephemeral key, ephemeral ECDH | from a recorded handshake: recover recipient static key from its public node ID → decrypt auth → get initiator nonce and ephemeral pubkey; solve the ephemeral ECDH → `aes-secret`, `mac-secret` → decrypt and forge all frames; active MITM in real time | yes: recorded tx relay (who first sent which tx), peer metadata; but most `eth` payloads are public data |
| RLPx frames | AES-256-CTR, Keccak MAC | not directly (symmetric); the keystream-reuse flaw is classical | – |
| `eth`/`snap` payload | none at transport level; txs carry ECDSA signatures (account layer), blobs carry KZG (BLS12-381) commitments/proofs | account and KZG security are separate topics; on the wire, PQ signatures make txs larger | – |
| Engine API | none (HMAC-SHA256, 32-byte key) | nothing at the transport (needs TLS only if remote) | – |
| Fork ID | CRC32 (not security-relevant) | – | – |
| QUIC draft | TLS 1.3 key exchange (P-256 cert, ECDHE) + secp256k1 `id-proof` | as RLPx, unless TLS uses a hybrid KEM (e.g. X25519MLKEM768) and the id-proof becomes PQ | depends on TLS group |

Size constraints that make drop-in replacement hard (PSE blog, `R/pq/pse_blog_quantum_safe_p2p.md`, 2025-04-22): ECDSA public key 33 B, signature 65 B; Falcon-512 pk 897 B + padded signature 666 B ("combined into 1328 bytes"); ENR with Falcon ≈ 1.4 KB, over the 300-byte ENR limit and close to discv5's 1280-byte packet limit; a PQ discv5 handshake (FN-DSA + ML-KEM) ≈ 2.3 KB + 3.2 KB + 1.5 KB in 1.5 round trips; RLPx with 2× FN-DSA + ML-KEM + 2× ML-KEM ≈ 20 KB extra; a Falcon tx signature 1265 B. NODES responses with PQ ENRs would need far more packets. PSE recommended reconsidering transports: discv5 over UDP "appears impractical", and "Transitioning to QUIC combined with a PQ-Noise approach for P2P communication appears promising as a replacement for RLPx"; also hybrid/composite keys per IETF pquip.

**Tectonic Labs proposal (ethresear.ch 24413, Manuel B. Santos and Danno Ferrin, 2026-03-17).** Remove signatures from the EL p2p layer and bind identity to a KEM key: `nodeId = Keccak512(ID-HASH-DOMAIN || pk_KEM)` (hash keeps the ID small for UDP). Discovery (discv4) replaces signatures with Keccak256 hash commitments over nodeId and payload, losing authentication at discovery time ("Anyone can forge a discovery packet claiming any nodeId"), justified because the RLPx handshake does the real identity check and keys are free to generate anyway. Three handshakes with X-Wing (X25519 + ML-KEM-768; public key 1216 B):
1. Implicit AKE: both sides encapsulate to the other's static key; one extra round (`init`) because the initiator must first learn the recipient's KEM public key; no forward secrecy, implicit authentication only.
2. Explicit AKE (recommended, "the most balanced trade-off"): static KEM keys for authentication plus ephemeral KEM for forward secrecy, after NIST SP 800-227 Fig. 11, and a key-confirmation MAC (Guilhem et al.: implicit AKE + key confirmation = explicit AKE); "one additional confirmation message... and 256 bytes of additional communication".
3. Explicit DAKE with a double-KEM (Maul, Beguinet et al. 2025; NIST Category 3: ciphertext 1440 B, public key 1240 B): ack shrinks from 2,528 to 1,728 bytes; benchmarked with Rebar RKEM, ~9× computation overhead; judged not worth the complexity.
Totals: handshake ~800 B today vs 7-8 KB; 4 messages instead of 2 (one extra RTT), acceptable because connections are long-lived. A reader (suhabae, 2026-08-18) found inconsistent sizes: AUTH 3,552 vs 3,584 bytes and 256-byte tags where HMAC-Keccak256 gives 32 bytes; computed total 7,136 bytes. No reply yet.
Note: the post states the current `nodeId = Keccak512(x || y)`; in the devp2p specs the RLPx/discv4 node ID is the raw 64-byte key and discv5 uses keccak256 (section 9).

No PQ proposal exists yet for discv5 or ENR identity schemes in the devp2p repo (searched open PRs and issues, 2026-11-18); the ENR identity-scheme mechanism is the designed upgrade path. The QUIC draft would move key exchange to TLS 1.3, where hybrid PQ groups are standard, but its identity proof is still a secp256k1 signature.

**PQ effect on the mempool (analysis).** EIP-8141 frame transactions (Draft, 2026-01-29) are described as "a native off-ramp from the elliptic curve based cryptographic system used to authenticate transactions today, to post-quantum (PQ) secure systems"; its Networking section only defines receipt and blob-wrapper encodings. With PQ signatures of 0.7-2.4 KB plus public keys, ordinary txs approach or exceed geth's 4096-byte `txMaxBroadcastSize`, so they would move from √n broadcast to announce-and-fetch, adding a round trip (≥ `txArriveTimeout` 500 ms) per hop unless the threshold changes. This is my inference from the code, not a published analysis.

### 3.18 Eclipse attacks on the EL and the fixes

- **Marcus, Heilman, Goldberg (ePrint 2018/236; disclosed 2018-01-09).** Two hosts with one IP each suffice: (1) monopolize all connections since pre-1.8 geth had no limit on unsolicited inbound connections (up to `maxpeers` = 25); (2) "owning the table": ping the victim from crafted node IDs so that after a restart all 13 outbound connections go to the attacker. Root cause: node ID = free ECDSA key, unlimited IDs per IP; biased, predictable peer selection; geth also did not check the ping hash in Pong. Countermeasures and status: (1) cap inbound connections (live in geth 1.8.0; with the default 25 peers geth then kept 8 dialed and 17 inbound slots, i.e. dialed = maxpeers/`DialRatio` 3, per Henningsen et al.; the extracted Marcus text of the default is garbled); (2) one-to-one IP↔key mapping (not adopted; geth instead limits 2 per /24 per bucket and 10 per /24 per table); (3)-(4) secret table mapping / secret lookup targets (not adopted, to keep Kademlia routing); (5) always seed from the db; (6) close the reboot window; (7) replace timestamps with nonces (adopted in discv5). Geth 1.8.0 also cut buckets from 256 to 17 and requires 5 min table presence before db storage (`R/history/paper-2018-...`).
- **Henningsen et al., "False Friends" (arXiv 1908.10141, 2019).** Eclipses long-running nodes with two IPs in distinct /24s by placing one Sybil per bucket and exploiting the lookup buffer and ReadRandomNodes; no restart needed because "95 % of connections longer than 60 s were shorter than 5.5 d". Geth 1.9.0 fixes: 30 s throttle on inbound attempts from the same IP, changes to node selection; the lookup buffer remained exploitable (`R/history/paper-2019-...`).
- **Shi et al., WWW 2026 (arXiv 2601.16560).** First end-to-end eclipse of post-Merge EL nodes on restart: poison the discovery table with unsolicited messages; poison the official DNS list by manipulating its crawler ("requires only 28 IP addresses over 100 days"); hijack idle inbound slots across the network, raising outgoing redirection success from 45% to 95%; "over 80% of public nodes do not leave sufficient idle capacity". Disclosed to the EF. Geth's random peer dropper (2025) and CHAMP (2026) cite this line of work.

## 4. Decision records

**D1. Kademlia-like DHT for peer discovery (2014-2015).**
- Options: unstructured gossip/peer exchange (Bitcoin `addr`), rendezvous/trackers, Kademlia DHT.
- Why Kademlia: "an efficient way to organize a distributed index of nodes and yields a topology of low diameter" (`discv4.md`); "simple and understandable"; allows enumeration and random walks; region concepts later reused by TopDisc (`discv5-rationale.md`). 2014 devs: "Kademlia-style network well-formedness guarantees a low maximum hop distance" (quoted by Marcus et al.).
- Consequences: Marcus et al. argue Ethereum barely uses routing (only to resolve a node ID to an IP), yet the public distance metric made eclipse cheap. Countermeasures that would remove the public metric were rejected to preserve routing (D7).
- Status: shipped; still the basis of discv5.

**D2. Node identity = static secp256k1 public key (no cost to create).**
- Options: IP-bound identity; proof-of-work IDs (devp2p issue #122, open since 2019); CA-signed identities; key + IP mapping.
- Why: one key for discovery, transport and records; same curve as accounts; no central authority. PoW IDs rejected in `discv5-rationale.md`: devices "may not be able to solve the computational puzzle in time", and hardware advances "can never beat determined attackers"; the ENR identity scheme is the "escape hatch" if needed.
- Consequences: Sybil IDs free (eclipse papers); PQ: the identity itself is the vulnerable public key (3.17).
- Status: shipped; unchanged in 2026.

**D3. Forward compatibility via Postel's law (EIP-8, Homestead 2015).**
- Options: strict version checks (status quo), ad-hoc RLPx v5 handshake redesign ("chunked packets, change to key derivation", which "faltered"), make every message extensible.
- Why: old clients refused unknown versions or longer packets, so no change could be deployed; fixed-size ECIES auth left only one in-band versioning trick (shortening the nonce).
- Consequences: all later devp2p changes deploy by adding list elements; the 2-byte plaintext size prefix helps fingerprinting (EIP-8's own "most controversial aspect", answered with random padding).
- Status: Final, shipped.

**D4. Compression at the devp2p layer with Snappy (EIP-706, 2017).**
- Options: per-protocol compression; `xyz-compressed` capabilities; limit only compressed size.
- Why: covers all subprotocols at once (eth, les, shh, bzz); fast sync mainnet download 33.59 GB → 13.46 GB.
- Consequences: 16 MiB decompressed limit (check snappy header before inflating); Hello never compressed.
- Status: shipped (p2p v5).

**D5. Message-ID multiplexing instead of the frame `capability-id` (RLPx).**
- Options: use the `capability-id`/`context-id` fields of the frame header (SPDY-inspired), or a stream multiplexer (issue #71 "TLS+yamux", 2019).
- Chosen: alphabetical, contiguous ID ranges negotiated from Hello; header fields always zero.
- Consequences: no per-capability flow control or prioritization; one large response (e.g. 10 MiB receipts) blocks other capabilities on the connection (head-of-line); fields remain dead weight ("Known issues"). The QUIC draft would give each capability its own stream.
- Status: shipped; QUIC alternative in draft.

**D6. Keep RLPx's homegrown crypto despite known flaws.**
- Options: fix key/IV reuse (separate directional keys), adopt TLS or Noise, QUIC.
- Chosen so far: no change since 2017; issues documented ("considered 'broken'... If an attacker knows one plaintext, they can decrypt unknown plaintexts").
- Why (inferred; no explicit decision record found): the content is mostly public; a transport change needs all clients; libp2p integration (issue #45) and TLS+yamux (issue #71) proposals never progressed.
- Consequences: confidentiality of RLPx is weak against an observer who knows plaintext (e.g. a tx it injected), and the stack is entirely EC-based (PQ). PSE (2025) and Tectonic (2026) both suggest replacing it rather than patching.
- Status: open; QUIC draft PR #276 is the active alternative.

**D7. Eclipse countermeasures: IP-subnet limits instead of IP↔key binding or secret routing (geth 1.8.0, 1.9.0).**
- Options (Marcus et al.): inbound cap; one key per IP; secret table mapping; secret lookup targets; always seed; nonces instead of timestamps.
- Chosen: inbound cap, /24 limits (2 per bucket, 10 per table), 17 buckets, seeding changes; 30 s inbound throttle (1.9.0).
- Why not IP↔key: would block multiple nodes behind one NAT (Henningsen et al.); why not secret mapping: developers "decided to preserve" Kademlia routing.
- Consequences: False Friends (2019) and Shi et al. (2026) still eclipse with few IPs; geth added induced churn (2025) and CHAMP (2026).
- Status: shipped; ongoing.

**D8. Replace discv4 with discv5 (designed 2017-2020, v5.1 2020; EL rollout 2024-2026).**
- Options: extend discv4 (EIP-868 did, partially); new protocol over UDP; libp2p Kademlia DHT over TCP.
- Why discv5: clock-free replay protection, encrypted sessions, ENR-native, FINDNODE by distance, extensible identity, topic discovery; UDP because of NAT traversal ("full-cone"), latency, and file-descriptor limits of TCP ("permanent connection to hundreds of nodes"); a single mandatory wire protocol (unlike IPFS).
- Consequences: CL adopted discv5 at genesis (2020); EL clients enabled it only 2024-2026; in May 2026 "I still see lots of Discv4 only nodes" (cskiraly); plan to turn v4 off around Glamsterdam. Hive discv5 tests were "quite red" in April 2026.
- Status: discv5 on by default in all major EL clients by Oct 2026 (Besu next release); discv4 still on in most.

**D9. Topic discovery: from topic radius (v5.0/5.1 drafts) to TopDisc (2026).**
- Options: separate discovery networks per service; random sampling only; store ads near the topic ID (classic DHT); topic queues with radius estimation (old draft); DISC-NG registrars with admission control (chosen).
- Why: separate networks are easy to eclipse when small; random walks are inefficient for small topics; storing near the topic creates hotspots and lets attackers grind IDs; waiting-time admission with tickets keeps registrar state bounded and favours diversity (`discv5-rationale.md` TopDisc sections).
- Consequences: parameters tuned by simulation (`Pocc = 10`, `C = 1000`); `δ` still TBD; message types collide with the discv5.2 draft; ENR key name inconsistent (`ng` vs `topic-discovery`).
- Status: specified (merged 2026-06-15); not deployed; Nethermind testing.

**D10. DNS-based node lists (EIP-1459).**
- Options: hard-coded bootnodes only; DHT only.
- Why: always reachable, cacheable, one signature over a Merkle tree, federation by links.
- Consequences: list operator and its crawler are trusted for new nodes; poisoned in Shi et al. (2026). In 2026 developers kept it as a resilience fallback despite EIP status Stagnant.
- Status: shipped in geth, Besu.

**D11. Fork ID in Status and ENR (EIP-2124/2364/6122).**
- Options: compare genesis + network ID only (pre-eth/64); full fork list; cryptographic hash.
- Why: detect incompatible rule sets before syncing; CRC32 4 bytes to fit ENR; next fork only.
- Status: Final; timestamps added for PoS forks (6122).

**D12. Two-tier tx propagation: √n broadcast + announcements (eth/65, 2020).**
- Options: full broadcast to all (pre-eth/65); announce-only; √n + announce.
- Why: full broadcast duplicates every tx from every peer; announce-only adds request latency ("multi-second delays"); √n "ripples through well connected peers very fast and any degenerate part of the network is covered by announcements" (geth PR text, `R/history/geth-prs-networking-history.md`); also cuts initial pool sync to hashes (~128 KB).
- Later refinements: types and sizes in announcements (eth/68), big txs announce-only (2023), sender-stable √n peer choice (2024), cells bitmap (eth/72).
- Status: shipped.

**D13. Blob txs are never broadcast, and the blob pool is a separate, conservative pool (EIP-4844, geth blobpool).**
- Options: treat blob txs like other txs; announce-only with separate pool.
- Why: 128 KiB blobs "must traverse the network the absolute minimum number of times"; replacement/cancellation is a DoS vector; L2-only use case allows strict rules (100% bump, no gaps originally, disk persistence, no local txs).
- Consequences: out-of-order arrival problems (reorder buffer 2026); RBF re-ships whole blobs (EIP-8094 proposal).
- Status: shipped (Dencun 2024).

**D14. Sparse blobpool: probabilistic provider/sampler (EIP-8070) vs alternatives.**
- Options: full replication (status quo); vertical sharding of the mempool; blob streaming (EIP-8256); cell-level partial pulls; peer scoring.
- Chosen: unstructured, stochastic sampling aligned to CL custody; p = 0.15; sampling noise; no normative scoring.
- Why: keep "the unstructured, stochastic nature of the current blobpool rather than introducing complex sharding architectures"; keep `getBlobs` useful for the CL; ~4× saving; scoring "brittle".
- Consequences: `cells` mask not expressive per tx (eth/73 drafts); new Engine API fields; fairness enforcement left to clients.
- Status: Last Call (deadline 2026-11-01), merged in devp2p and geth, in Glamsterdam devnets.

**D15. Removing GetNodeData from eth (eth/67) and moving state sync to `snap`.**
- Options: keep hash-keyed node retrieval; snap ranges; warp-style snapshots (Parity).
- Why: path-based/flat storage cannot serve nodes by hash; warp snapshots were unverifiable until fully downloaded and took longer to generate than their lifetime (holiman, `D/snap-sync.md` 2022-10-19); snap ranges are verifiable chunk by chunk and served by sequential reads.
- Status: shipped (snap/1 2020-2021, eth/67 2022).

**D16. `snap` as a satellite of `eth` rather than part of it.**
- Why: snap needs a snapshot structure some clients may not build; keeps non-full nodes from lingering on snap; reuses eth's fork and staleness checks; "better to launch with a more restricted protocol first" (`snap.md`). The same principle made snap/2 duplicate BAL messages already in eth/71 ("sync primitives belong in satellite protocols", nero_eth 2026-03-09; jochembrouwer questioned the duplication).
- Status: shipped.

**D17. snap/2: BAL application instead of trie healing; handling deep reorgs.**
- Options for reorgs past the pivot (nero_eth, 2026-03-09): (1) keep snap/1 GetTrieNodes as fallback; (2) restart sync; (3) retain BALs of orphaned blocks for the retention window. Chosen: (3), with restart when BALs are missing; garyrong: "The additional overhead is acceptable".
- Rejected: building the trie incrementally during sync ("really really painful to deal with the trie data update along with a moving sync target", garyrong).
- Consequence: new storage duty for serving nodes; message IDs changed from the ethresear.ch draft (0x06/0x07) to 0x08/0x09 with a `bytes` field in the spec.
- Status: Last Call; implemented in geth.

**D18. Receipts without bloom (eth/69) and paginated receipts (eth/70).**
- Options for large receipts: attach Merkle range proofs to partial lists (jochembrouwer, 2026-02-15) vs flag + sanity checks. Chosen: flag. fjl: proofs slow delivery ("The receipt trie is not stored by any client") and need "a custom verifier".
- Bloom removal: ~530 GB per sync saved, receivers recompute blooms.
- Status: eth/69 shipped (Pectra/Fusaka); eth/70 Last Call, implemented.

**D19. eth/70 variants for history expiry.**
- Options: EIP-7542 (range in Status + request/response messages), EIP-7639 (refuse pre-PoS data), EIP-7801 `etha` (sharded history bitmask), EIP-7642 (range in Status + push BlockRangeUpdate).
- Chosen: 7642 as eth/69; 7542 withdrawn "because a political decision on history expiry had not been reached at the time"; 7639 stagnant; eth/70 number reused for 7975.
- Status: as listed.

**D20. Block gossip removed from `eth` at the Merge without a version bump.**
- Options: new eth version without 0x01/0x07; keep codes and deprecate.
- Chosen: deprecate and keep codes (no coordination of a new version at the fork); EIP-7642 drafts planned removal, dropped on 2024-12-20 ("don't remove NewBlock(Hashes)").
- Status: deprecated; still assigned in eth/72.

**D21. Light-client protocols (LES, PIP) abandoned on devp2p.**
- Why: server incentives never solved (flow control, vflux payments); after the Merge the EL light client cannot follow the head without the CL; geth removed LES in 2023. Light clients moved to the CL sync-committee protocol and the Portal network.
- Status: retired.

**D22. Whisper and Swarm off devp2p.**
- Why: separate products with different requirements; Whisper removed from geth in 2020 after Status and others moved to Waku.
- Status: retired.

**D23. Engine API as a local authenticated JSON-RPC link.**
- Options: in-process merge (single binary), libp2p link, binary transport.
- Chosen: separate processes, JSON-RPC + JWT HS256 on 8551.
- Consequences: hex encoding doubles payload sizes; SSZ/REST proposals (EIP-8178, `refactor.md`) under discussion; JWT is symmetric, so the link is not PQ-exposed.
- Status: shipped; binary transport draft.

**D24. PQ path for the EL handshake (open).**
- Options on the table: drop-in PQ signatures + KEM in RLPx/discv5 (PSE: too big for UDP); signature-free KEM-based AKE with X-Wing (Tectonic Protocol 2); double-KEM DAKE (Tectonic Protocol 3, rejected by its authors); move to QUIC/TLS 1.3 with hybrid groups (QUIC draft; PSE suggestion); Noise-based PQ (PQ-Noise); new ENR identity scheme.
- Status: idea/proposal stage only; no EIP or devp2p PR as of 2026-11-18.

## 5. Numbers worth quoting

| Number | Context | Source |
|---|---|---|
| 1280 B / 63 B | max / min discv5 packet; discv4 max 1280 B | `discv5-wire.md`, `discv4.md` |
| 300 B / ~120 B | max ENR size / typical IPv4 v4-signed record | `enr.md` |
| k = 16, α = 3 | bucket size, lookup concurrency | `discv4.md`, `discv5-theory.md` |
| 17 buckets, 2 per /24 per bucket, 10 per /24 per table | geth since 1.8.0 | `R/geth/discover_table.go` |
| 12 h / 24 h | endpoint proof validity spec / geth `bondExpiration` | `discv4.md`, geth |
| 170 µs, 1.2 ms | v4 signature recovery per packet; crypto per FindNode interaction | `discv5-rationale.md` |
| 500 µs / 2 µs | v5 handshake / per-packet crypto | same |
| 307 B / 210 B | pre-EIP-8 auth / ack (ack derived) | EIP-8, geth constants |
| 113 B | ECIES overhead | geth `rlpx.go` |
| 100-199 B | geth EIP-8 handshake padding; max handshake 2048 B | geth `rlpx.go` |
| 16 MiB / 10 MiB | RLPx decompressed limit / practical eth limit | `rlpx.md`, `eth.md` |
| 33.59 GB → 13.46 GB | fast sync download with Snappy (block 4,248,000) | EIP-706 |
| 10h50m → 2h6m; 43.8 GB → 20.44 GB; 15.68 TB → 0.096 TB serving reads | fast vs snap sync at block ~11.18M | `snap.md` v1 |
| Rinkeby: 2h34m → 42m | fast vs snap | 2020 snapshot blog |
| 6.3 h | fast sync time spent waiting on latency/IO/bandwidth (675M nodes) | geth v1.10.0 blog |
| 198.65 GiB, ~8 h + ~3 h heal | mainnet snap sync 2022 | `D/snap-sync.md` 2022-09-06 |
| ~530 GB (≥ 95 GiB compressed) | bloom data per sync removed by eth/69 | EIP-7642 |
| ~83M gas | block gas at which Receipts may exceed 10 MiB | EIP-7975 |
| 212 KB avg, 534.66 KB max | receipts RLP per block (100 blocks, Feb 2026) | `D/el-networking.md` 2026-02-12 |
| ~72.4 KiB / ~92.1 KiB | BAL average at 60M gas (two analyses) | ethresear.ch 24333 / EIP-7928 |
| 4.5 MiB | BALs for 64 blocks in snap/2 catch-up | ethresear.ch 24333 |
| p = 0.15, 98.6%, 0.03%, ~4× | sparse blobpool parameters and results (D = 50) | EIP-8070 |
| 4-5× | EL vs CL average bandwidth in Fusaka devnet 5 | EIP-8070 |
| 4096 B | geth `txMaxBroadcastSize` | geth handler |
| 4096 / 256 / 128 KiB / 500 ms / 5 s | fetcher announce cap / retrievals / bytes / arrive timeout / fetch timeout | geth fetcher |
| 10% / 100% | legacy / blob pool price bump in geth | geth pools |
| 2 hosts, 1 IP each | Marcus et al. eclipse | ePrint 2018/236 |
| 95% of connections < 5.5 d | peer churn measured by False Friends | arXiv 1908.10141 |
| 28 IPs over 100 days; 45% → 95%; > 80% | DNS poisoning; slot hijacking success; nodes without idle slots | arXiv 2601.16560 |
| ~800 B vs 7-8 KB, 2 vs 4 messages | RLPx handshake today vs PQ KEM-based | ethresear.ch 24413 |
| 1216 B / 1440 B / 1240 B | X-Wing pk; Maul DAKE ciphertext / pk (Cat. 3) | ethresear.ch 24413 |
| 2,528 → 1,728 B | ack size with double-KEM | same |
| 897 B + 666 B; ~20 KB | Falcon-512 pk + sig; extra RLPx handshake bytes in a drop-in PQ design | PSE blog 2025 |
| 9.9 MB vs 19.9 MB | getPayloadV5 72 blobs, SSZ vs JSON | ethresear.ch 24324 |

## 6. Open questions and live debates (Nov 2026)

1. **When to turn off discv4** on EL mainnet; whether to tie it to Glamsterdam (Nethermind, Nimbus' deme1744 want commitments) or to do it client by client (cskiraly: not a fork change). Remaining blockers: Besu default, Hive failures, enode-based bootstrapping (deme1744: "discv5 from enode... a hack").
2. **TopDisc deployment:** `δ` unspecified; topic identifier conventions (Nethermind's `keccak(rlp([fork_hash, fork_next]))`); ENR key naming; interaction with discv5.2 hole punching (message type collision); issues #277, #279 (check that the ENR endpoint equals the registration source IP).
3. **eth/73 identity:** EIP-8408 (indexed cell masks, little evidence of need) vs EIP-8437 (proof wrappers); eth/74 (STARK proofs, EIP-8498) builds on 8408. Issue #282 proposes the same indexed masks.
4. **Sparse blobpool hardening:** RBF impact, fairness heuristics, supernode behaviour, getBlobsV4 adoption by CLs (most CLs lacked V3/V4 in June 2026), whether BPO increases before Glamsterdam would need partial cell dissemination.
5. **Mempool partial views:** EIP-8077 (nonce in announcements), EIP-8094 (vhash blob pool), "mempool sharding" proposals; CHAMP-style peer scoring vs EIP-8070's rejection of normative scoring.
6. **Transport replacement:** QUIC draft PR #276 (browser-first; node-to-node binding and resumption unclear; PKIX extension vs stream-level id-proof, raulk vs healthykim); no decision to deprecate RLPx.
7. **PQ migration of devp2p:** signature-free KEM identity (Tectonic) vs PQ signatures in ENR (PSE) vs TLS/Noise hybrid; nobody has proposed a concrete discv5 PQ wire format; sizes in the Tectonic post are disputed.
8. **Spec hygiene:** pooled-tx encoding and `txsize` for type 3 (PR #281), BAL integer encodings (PRs #284, #289), frame-tx receipts (PR #283), snap ENR entry (PR #287), EIP-8288 proofs in block bodies (PR #288).
9. **History:** final value of `HISTORY_PRUNE_EPOCHS` (14299) and whether `etha` or Portal serve old history.
10. **Binary Engine API:** experimental for Glamsterdam, possibly mandatory in Hegotá; HTTP/2 benefit unproven.

## 7. Terms

- **devp2p**: the EL networking suite (discovery, ENR, DNS lists, RLPx, capabilities).
- **RLPx**: TCP transport with ECIES handshake, AES-CTR frames and Keccak MACs; named after RLP.
- **RLP**: Recursive Length Prefix, Ethereum's byte/list serialization.
- **Capability**: an application protocol name + version (e.g. `eth/72`) negotiated in Hello.
- **Hello**: first `p2p` message listing client ID and capabilities.
- **ECIES**: Elliptic Curve Integrated Encryption Scheme; public-key encryption from ECDH + KDF + AES + MAC.
- **ECDH**: Elliptic-curve Diffie-Hellman key agreement.
- **Node ID**: a node's identifier: the 64-byte public key (RLPx, discv4) or its keccak256 (discv5/ENR).
- **enode URL**: `enode://<pubkey hex>@ip:port?discport=`; unsigned legacy node address.
- **ENR**: Ethereum Node Record; signed, versioned key/value record ≤ 300 bytes.
- **Identity scheme**: the rules (key type, signature, ID derivation) of an ENR, currently only "v4".
- **k-bucket**: Kademlia routing-table bucket of up to k nodes at a given log distance.
- **Endpoint proof / bonding**: discv4 rule that a node must have answered a ping before it gets FindNode/ENR responses.
- **WHOAREYOU**: discv5 challenge packet sent when a message cannot be decrypted.
- **Masking**: AES-CTR obfuscation of the discv5 header with the destination ID as key.
- **TALKREQ/TALKRESP**: discv5 generic request/response for other protocols.
- **TopDisc**: topic-based service discovery on discv5 (DISC-NG design).
- **Registrar / advertiser / discoverer**: TopDisc roles.
- **Ad cache / ticket / waiting time**: registrar storage, proof of waiting, admission delay.
- **DNS discovery (enrtree)**: signed Merkle tree of ENRs in DNS TXT records.
- **Fork ID**: `[FORK_HASH, FORK_NEXT]` (CRC32 of genesis + past forks, next fork).
- **Status**: first `eth` message (network, genesis, fork ID, block range).
- **request-id**: 64-bit identifier pairing requests and responses (eth/66+).
- **Announcement**: NewPooledTransactionHashes; tx hash (+type, size, cells) without body.
- **√n broadcast**: sending full txs (formerly blocks) to the square root of the peer count.
- **Tx fetcher**: client component that schedules GetPooledTransactions after announcements.
- **Nonce gap**: pending txs whose nonce is above the next executable nonce of the account.
- **Price bump**: minimum fee increase (%) to replace a pending tx with the same nonce.
- **Blob / blob tx (type 3)**: 128 KiB data object carried by EIP-4844 transactions.
- **Blob pool**: separate pool for type 3 txs (disk-backed in geth).
- **Cell / cell proof**: 2 KiB piece of an erasure-extended blob (128 cells per blob) and its KZG proof.
- **Custody columns**: the cell indices a CL node must hold under PeerDAS.
- **Provider / sampler**: sparse blobpool roles (full fetch with p = 0.15 / custody cells only).
- **Sampling noise**: extra random column requested to test that a provider really has full data.
- **Supernode**: node custodying all columns.
- **wrapper_version**: version byte of the blob tx network wrapper (1 = cell proofs).
- **Full / fast / snap sync**: execute all blocks / download state trie by hash / download state ranges and rebuild trie.
- **Pivot block**: recent block (≈ HEAD-64) whose state is downloaded.
- **Healing**: snap/1 phase fetching changed trie nodes to make a patchwork state consistent.
- **Dynamic snapshot**: geth's flat state store with 128 diff layers.
- **Slim account**: snap account encoding with empty lists for empty code hash/storage root.
- **BAL (block-level access list)**: EIP-7928 per-block record of accessed state and post-values.
- **History expiry**: dropping old block bodies/receipts (EIP-4444); **BlockRangeUpdate** announces the kept range.
- **Era1**: archive file format of pre-merge history (8,192 blocks per file).
- **Engine API**: JSON-RPC interface by which the CL drives the EL (newPayload, forkchoiceUpdated, getPayload, getBlobs).
- **JWT HS256**: HMAC-SHA256-signed token authenticating Engine API calls.
- **Optimistic sync**: CL importing blocks before the EL has validated them (SYNCING/ACCEPTED).
- **LES / PIP / wit / shh / bzz**: retired capabilities (light clients, Parity light, witness hashes, Whisper, Swarm).
- **Eclipse attack**: isolating a node by controlling all its connections; **Sybil**: many fake identities.
- **Induced churn**: deliberately dropping random peers to keep the graph random and slots open.
- **CHAMP**: geth's protected peer pools based on chain-anchored usefulness.
- **X-Wing**: hybrid KEM combining X25519 and ML-KEM-768.
- **AKE / DAKE / KEM**: authenticated key exchange / double-KEM AKE / key encapsulation mechanism.
- **Implicit vs explicit key authentication**: only the peer could compute the key / proof that it did (key confirmation).
- **CRQC, harvest-now-decrypt-later**: quantum computer able to run Shor; recording traffic today to decrypt later.
- **QUIC / WebTransport**: UDP-based encrypted transport (TLS 1.3) / browser API over HTTP/3.

## 8. Sources

**Specs and EIPs**
- https://github.com/ethereum/devp2p @ 88f1c808 (2026-10-30): `rlpx.md`, `discv4.md`, `discv5/*`, `enr.md`, `enr-entries/*`, `dnsdisc.md`, `caps/{eth,snap,les,pip,wit}.md`; copies in `R/devp2p/`, historical snapshots `R/devp2p/caps/eth-68-at-5713591.md`, `eth-69-at-bc76b98.md`, `eth-70-at-e2e8900.md`, `snap-v1-at-0dfc043.md`. The ground truth for wire formats.
- devp2p PRs: #276 QUIC draft (`R/devp2p-prs/quic-draft-pr276.md`, review comments in `pr276-meta.json`), #227 discv5.2 (`R/devp2p-prs/pr227-discv5.2.diff`), #281, #283, #284, #287, #288, #289; issues #71, #122, #218, #221, #254, #277, #279, #282, #286.
- EIPs @ 3db38a37 in `R/eips/`: 8, 627, 706, 778, 868, 1459, 2124, 2364, 2464, 2481, 2718, 2976, 3675, 4444, 4844, 4938, 5793, 6122, 7542, 7594, 7600, 7607, 7636, 7639, 7642, 7732, 7745, 7773, 7801, 7825, 7870, 7927, 7928, 7975, 8070, 8077, 8094, 8136, 8146, 8159, 8189, 8256, 8347, 8371, 8379, 8383, 8408, 8411; unmerged PR drafts in `R/eips/prs/` (8437 eth/73 proof wrappers, 8498 eth/74, 8479 PQ PeerDAS). EIP-8141 (frame tx) read in `sources/_clones/EIPs/EIPS/eip-8141.md`.
- Engine API: https://github.com/ethereum/execution-apis @ 68d76a5b, `src/engine/*` copied to `R/engine-api/` (with EIP-3675, EIP-8178, Bellatrix optimistic sync, `SOURCE.txt`).

**Repositories / code**
- go-ethereum master b05eff09 (2026-11-17): `p2p/rlpx/rlpx.go`, `p2p/discover/table.go`, `p2p/discover/v4_udp.go`, `p2p/enode/urlv4.go`, `p2p/server.go`, `p2p/dial.go`, `p2p/peer.go`, `eth/handler.go` (`R/geth/`); txpool, fetcher and blobpool excerpts (`R/history/geth-txpool-fetcher-broadcast-2026.md`, `R/history/geth-blobpool-design-2026.md`); geth v1.8.0 eclipse constants (`R/history/geth-p2p-eclipse-constants-v1.8.0-and-master.md`); PR bodies (`R/history/geth-prs-networking-history.md`): #21487, #23120, #25980, #27618, #28586, #29034, #30302, #30327, #31714, #33153, #33511, #34047, #34626.

**Forum posts**
- ethresear.ch 24413, "Exploring Signature-Free Post-Quantum RLPx Handshake", Santos & Ferrin (Tectonic Labs), 2026-03-17, with reply by suhabae 2026-08-18 (`R/pq/er_24413_pq_rlpx.md`): the only concrete PQ RLPx design.
- ethresear.ch 24333, "Snap v2: Replacing Trie Healing with BALs", Toni Wahrstätter, 2026-03/04 (`R/forum/er_24333.md`): snap/1 problems and snap/2 rationale with numbers.
- ethresear.ch 26074, "CHAMP: Hardening the Mempool with Chain-Anchored Multi-Dimensional Peer Protection", Csaba Kiraly, 2026-09-24 (`R/forum/er_26074.md`): peer churn and protection design.
- ethresear.ch 24324 and ethereum-magicians SSZ Engine API threads (`R/engine-api/forum/`).
- ethereum-magicians EIP-8070 thread https://ethereum-magicians.org/t/eip-8070-sparse-blobpool/26023 (not read; see companion note).

**Papers**
- Marcus, Heilman, Goldberg, "Low-Resource Eclipse Attacks on Ethereum's Peer-to-Peer Network", ePrint 2018/236 (`R/history/paper-2018-marcus-heilman-goldberg-eclipse.md`).
- Henningsen, Teunis, Florian, Scheuermann, "Eclipsing Ethereum Peers with False Friends", arXiv 1908.10141, 2019 (`R/history/paper-2019-henningsen-false-friends-eclipse.md`).
- Shi et al., "Eclipse Attacks on Ethereum's Peer-to-Peer Network", WWW 2026, arXiv 2601.16560 (abstract only, `R/papers/arxiv_2601.16560.xml`).
- DISC-NG: "Robust Service Discovery in the Ethereum Global Network", EuroS&P 2024 (cited by `discv5-rationale.md`; not read).

**Blog posts**
- "Ask about Geth: Snapshot acceleration", Péter Szilágyi, blog.ethereum.org 2020-07-17 (`R/history/blog-2020-ask-about-geth-snapshot-acceleration.md`).
- "Geth v1.10.0", blog.ethereum.org 2021-03-03 (`R/history/blog-2021-geth-v1.10.0.md`): fast sync bottleneck arithmetic, snap sync launch.
- Geth docs "Sync modes" (`R/history/geth-docs-sync-modes.md`).
- PSE, "Towards a Quantum-Safe P2P for Ethereum", Adria Bienvenido & Guorong Du, 2025-04-22 (`R/pq/pse_blog_quantum_safe_p2p.md`).

**Discord (Eth R&D archive to 2026-10-09)**
- `D/el-networking.md` 2025-09-05 to 2026-10-07: discv5 migration, eth/70 debate, snap/2 design, DNS discovery decision, receipts sizes.
- `D/sparse-blobpool.md` 2026-06-03 to 2026-09-28: implementation and getBlobs V3/V4 status.
- `D/snap-sync.md` 2022-2025: snap/1 timings and healing explanations.
- `D/post-quantum.md`: only one EL-p2p mention (shemnon 2025-11-06 asking about PQ for "p2p handshake"); otherwise lean consensus.

## 9. Not verified / conflicts

1. **EIP-8 date:** `rlpx.md` says "Version 4 (EIP-8, December 2015)", `discv4.md` says "EIP-8 (December 2017)"; EIP-8 was created 2015-12-18 for Homestead. The 2017 date in `discv4.md` looks wrong.
2. **RLPx auth signature description:** `rlpx.md` step 2 ("checks that recovery of signature == keccak256(ephemeral-pubk)") describes the pre-EIP-8 hash field; the EIP-8 body has no hash and the signature is over `static-shared-secret ^ initiator-nonce` by the ephemeral key (go-ethereum). Issue #218 open since 2022.
3. **Tectonic note errors:** says current `nodeId = Keccak512(x || y)` (specs: raw 64-byte key in RLPx/discv4, keccak256 in discv5) and that RLPx gives "explicit authentication for the initiator (via an ECDSA signature)" although the signature is by the ephemeral key and initiator authentication rests on the static ECDH inside ECIES; size table disputed by a reader (AUTH 3,552 vs 3,584 B; 256-byte vs 32-byte tags).
4. **TopDisc ENR key:** `discv5-theory.md` uses `ng = <version>`, `enr-entries/ng.md` defines `topic-discovery = 1`. Message types 0x07/0x08 collide with the discv5.2 draft's RELAYINIT/RELAYMSG.
5. **Endpoint proof window:** spec 12 h, geth 24 h.
6. **BlockRangeUpdate frequency:** EIP-7642 "at most once per epoch (32 blocks)" vs devp2p "about once every two minutes"; devp2p also writes `earliest >= b >= latest` (should be `earliest <= b <= latest`).
7. **EIP-8070 vs devp2p eth/72:** EIP omits `request-id` in GetCells/Cells; field `cell_mask` vs `cells`; EIP fixes p = 0.15 and requires `C_extra = 1`, devp2p says p ≥ `MIN_P` and does not mention sampling noise; "nil" vs "can be ignored" when no blob txs. Spec wins for wire encoding.
8. **snap/2 message IDs:** ethresear.ch 24333 reuses 0x06/0x07 without a `bytes` field; EIP-8189 and devp2p use 0x08/0x09 with `bytes`.
9. **BAL encodings and sizes:** EIP-8159 uses integers (`P`) for slots/values, devp2p `B_32` (open PRs). BAL average 72.4 KiB (ethresear.ch) vs ~70 KiB (EIP-8159) vs ~92.1 KiB compressed (EIP-7928). EIP-8159 says BALs "may be pruned... while block bodies are retained longer", EIP-7928 ties retention to the same 14299-epoch window.
10. **devp2p changelog dates:** eth/70 "June 2025" (EIP created then; spec merged March 2026); eth/71 "June 2026" and eth/72 "July 2026" while EIPs are Last Call; "eth/67 with withdrawals (EIP-4895, March 2022)" although Shanghai shipped April 2023. README says eth/70 while eth.md says eth/72.
11. **Announcement soft limit:** EIP-2464 4096 hashes ≈ 128 KB, devp2p 4096 items ≈ 150 KiB.
12. **Blobpool gaps:** the geth design comment says nonce-gapped blob txs are disallowed, the 2026 code keeps a 1-minute, 128-entry gapped buffer.
13. **EIP-4844 replacement bump** (1.1× recommended) vs geth's 100%: from the EIP survey, not re-read by me.
14. **ack size 210 bytes** for pre-EIP-8 RLPx is derived (97 + 113), not quoted from a source. Typical EIP-8 auth size ~385-485 bytes is my arithmetic.
15. **Frontier launch eth version** (eth/60 vs 61) and exact eth/61-62 dates: only "2015" in the spec.
16. **eth/67 removal reason "path-based storage"** is from the EIP survey's digest of EIP-4938 ("some clients could not implement them"), not re-read by me.
17. **PQ mempool impact** (PQ-signed txs exceeding 4096 B and losing direct broadcast) is my analysis, not a published claim.
18. **Les/PIP decline reasons** beyond the geth PR quote (incentives, vflux) are my summary; no single primary source found.
19. ethresear.ch search was rate-limited on 2026-11-18, so other PQ-networking posts may exist that were not found.
20. EIP-8070 magicians discussion and the DISC-NG paper were not read directly.

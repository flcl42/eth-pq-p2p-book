# Consensus-layer (beacon chain) networking decisions in the Eth R&D Discord, 2019-2026

## 1. Scope

Decision history of the consensus-layer (CL) p2p stack (libp2p transports, handshake, multiplexing, gossipsub, req/resp, discv5/ENR, subnets, sync, blobs/columns), reconstructed from the Eth R&D Discord channels `#networking` (2019-12 to 2026-09), `#libp2p` (2019-07 to 2021-08) and `#accessible-gossip` (2021), with the spec PRs, issues, call notes and ethresear.ch posts those messages point to. A small number of decisive quotes from other channels (`#allcoredevs`, `#consensus-dev`, `#peerdas-testing`, `#data-availability-sampling`, `#interop`) are included and marked as such. Research date: 2026-11-18. Spec text quoted is `ethereum/consensus-specs` master at commit `2ea9d96a` (2026-11-17) unless a tag is named.

Transcript paths: `sources/discord/archive/networking.md`, `libp2p.md`, `accessible-gossip.md` (cited below as `#networking <date>` etc.). Saved primary sources: `sources/raw/discord-cl-networking/`.

Note on coverage: `#networking` is dense for 2019-12 to 2021-11 (pre-genesis design and Medalla/Toledo testnets), then sparse. After 2021-08 the server moved most networking talk to `#consensus-dev`, client channels and calls (djrtwo, `#networking 2021-08-18`: "We're moving #libp2p and #... into the graveyard ... Please utilize #networking"); from 2023 on, most decisions were made in spec PRs, ACDC calls and (from 2026-05) the bi-weekly "P2P networking" call. Where the Discord only points to a decision, the PR text is used for the "why".

## 2. Timeline

| Date | Event | Source |
|---|---|---|
| 2019-05-23 | First libp2p standardization doc for eth2 merged (Lighthouse's protocol IDs as "suggestions") | consensus-specs PR #935, `raw/.../cs-prs-misc-3767-4045-935-2060.md` |
| 2019-07-10 to 08-01 | PR #1281 "Libp2p Standardization Update": one protocol ID per RPC message, length prefix belongs to the encoding, encoding in gossip topic name; raulk warns multistream-select 1.0 is "chatty and stateless" | `#libp2p 2019-07-17`, `raw/.../cs-pr-1281.md` |
| 2019-08-05 | PR #1328 "Ethereum 2.0 Networking Specification" merged; target of September 2019 libp2p interop | `#libp2p 2019-08-02` (arnetheduck, ralexstokes), `raw/.../cs-pr-1328.md` |
| 2019-09-01 | `RecentBeaconBlocks` (later `BeaconBlocksByRoot`): 1:1 null-padded response dropped in favour of plain list; root lookups only MUST be served since latest finalized (DoS) | `#libp2p 2019-09-01..05` |
| 2019-10-29 | BlocksByRoot keyed by signing root clarified | PR #1457, `#libp2p 2019-10-29` |
| 2019-12-17 | jgm proposes a `hello`/client-version message (issue #1531) and libp2p hooks (HackMD); fjl proposes `eth2` ENR entry; djrtwo opens PR #1534 (ENR subnet bitfield), merged 2019-12-18 | `#networking 2019-12-17`, `raw/.../cs-issue-1531.md`, `raw/.../cs-pr-1534.md`, `raw/.../hackmd_jgm_SJGg_VLCS.md` |
| 2019-12-18 | arnetheduck proposes dropping the "at least one `response_chunk`" rule (empty responses allowed) | `#networking 2019-12-18` |
| 2020-01-31 | Whiteblock gossipsub test report published | `#networking 2020-01-31` |
| 2020-02-04 to 03-09 | Length-prefix debate; PR #1606 (ssz_snappy with snappy *frames*, varint prefix = uncompressed SSZ length) merged 2020-03-09 | `#networking 2020-02-01..04`, `raw/.../cs-pr-1606.md` |
| 2020-02-08 to 03-10 | Fork version in gossip topics (PR #1624, closed for #1652 = fork digest) | `#networking 2020-02-08, 02-17`, `raw/.../cs-pr-1624.md` |
| 2020-02-27 | Clients "subscribe to all topics" as subnet-discovery workaround; CPU (signature verification) is the bottleneck | `#networking 2020-02-27` |
| 2020-03-19/20 | Ping + MetaData design (issue #1637, PR #1673) chosen over putting subnets in `Status` | `#networking 2020-03-19..20`, `raw/.../hackmd_benjaminion_rkEn7C_88.md` |
| 2020-03-25 | Networking call #4; v0.11: gossip block must be from expected `proposer_index` ("MAY queue") | `#networking 2020-03-25..26`, call notes |
| 2020-03-31 | Pre-genesis ENR/fork-digest problem, issue #1700 | `#networking 2020-03-31`, `raw/.../cs-issue-1700.md` |
| 2020-04-10 | Prysm asks to enable Noise in flight; Noise + SecIO fallback during transition | `#networking 2020-04-10` |
| 2020-05-11 | PR #1796: gossipsub v1.1 + extended validators (ACCEPT/REJECT/IGNORE); protocol ID `/meshsub/1.1.0` | `#networking 2020-05-13`, `raw/.../cs-pr-1796.md` |
| 2020-06-25/30 | Noise to become the only handshake before Altona; arnetheduck's Noise-only node gets ~80% of peers | `#networking 2020-06-25, 06-30` |
| 2020-07-08 to 07-23 | Non-snappy encodings removed (issue #1931) | `#networking 2020-07-08..09`, `raw/.../cs-issue-1931.md` |
| 2020-07-23 to 09-30 | `from`/`seqno`/`signature` omission: issue #1981, staged migration on Medalla, PR #2060 `StrictNoSign` merged 2020-09-30 | `#networking 2020-07-23, 08-24..28, 09-18`, `raw/.../cs-issue-1981.md` |
| 2020-09-09 | Networking call #6: StrictNoSign "go"; message-id bytes instead of base64; discv5.1 for mainnet; proposal to drop yamux and multiselect 2.0 from spec | `raw/.../hackmd_benjaminion_HJjKsILED.md` |
| 2020-09-14 | PR #2044: message-id = raw SHA256, truncated to 8 bytes (merged) | `raw/.../cs-pr-2044.md` |
| 2020-10-07 | PR #2089: message-id = 20 bytes, with valid/invalid snappy domains (8 bytes judged unsafe) | `raw/.../cs-pr-2089.md`, `#networking 2020-10-15` |
| 2020-10-15 to 11-11 | Gossipsub scoring parameters (blacktemplar's generator script), Toledo testnet for scoring | `#networking 2020-10-15, 11-04, 11-11`, `raw/.../cs-issue-2009.md` |
| 2020-11 | Spec v1.0.0 (mainnet genesis spec): TCP + Noise XX + mplex MUST, `GOSSIP_MAX_SIZE` 1 MiB, `TTFB_TIMEOUT` 5 s, `RESP_TIMEOUT` 10 s, `seen_ttl` 550 heartbeats | `raw/.../spec-v1.0.0-phase0-p2p-interface.md` |
| 2021-08-24 | protocol-select (multistream-select successor) and security-in-multiaddr proposals flagged | `#networking 2021-08-24..25` |
| 2021-10-19/21 | Rate-limit spec PR #2690 after Teku disconnected Lodestar at a merge interop event | `#networking 2021-10-19..21`, `raw/.../cs-pr-2690.md` |
| 2022 (Bellatrix) | `GOSSIP_MAX_SIZE_BELLATRIX` = `MAX_CHUNK_SIZE_BELLATRIX` = 10 MiB because execution payload `transactions` can exceed 1 MiB | consensus-specs v1.2.0 bellatrix p2p spec |
| 2022-10-28 | Altair-era v2 req/resp uses a 4-byte `ForkDigest` context prefix (explained to Erigon devs) | `#networking 2022-10-28` |
| 2023-03-31 | Discovery v5.2 development cycle announced (handshake DoS tweaks, NAT hole punching) | `#networking 2023-03-31` |
| 2023-05-10 | PR #3312 "attnets revamp" merged: long-lived attestation subnets derived from node-id, `SUBNETS_PER_NODE = 2` | `raw/.../cs-pr-3312-attnets-revamp.md` |
| 2023-05-30 | libp2p PR #548 (gossipsub v1.2, `IDONTWANT`) opened; merged 2024-05-15 | `raw/.../libp2p-specs-pr-548.md`, `#networking 2023-11-23` |
| 2023-06-15 | libp2p mplex deprecation tracking issue #553; Ethereum is the blocker | `raw/.../libp2p-specs-issue-553-mplex-deprecation.md` |
| 2023-08-16/17 | Lighthouse asks to drop mplex requirement; a devnet forks when Lighthouse lacked mplex | `#networking 2023-08-16`, `#consensus-dev 2023-08-17` (jimmygchen) |
| 2023-11-07 | PR #3545 (subnet from node-id prefix, for prefix-targeted discovery) opened; closed unmerged 2024-08-05 | `raw/.../cs-pr-3545.md` |
| 2024-01-08 | discv5 topic advertisement deprecated in next version draft; subnets found by random walk over ENR `attnets` | `#networking 2024-01-08` |
| 2024-03-31 to 04-11 | Proposal to gossip `AttestationData` separately (bandwidth) rejected on latency/DoS grounds | `#networking 2024-03-31..04-11` |
| 2024-08-05 to 09-23 | PR #3866 "Deprecate mplex"; clients agree to skip yamux and go straight to QUIC | `raw/.../cs-pr-3866.md` |
| 2024-09-27 | Home-staker blob block reorged; proposal of EL blob retrieval (`engine_getBlobsV1`), Lighthouse reports flood publish off by default for 6+ months | `#allcoredevs 2024-09-27` |
| 2024-10-30/31 | PR #3864 (getBlobsV1 p2p rules); PR #3767 removes `TTFB_TIMEOUT`/`RESP_TIMEOUT`, adds `MAX_CONCURRENT_REQUESTS = 2` and rate-limit recommendation | `raw/.../cs-prs-misc-3767-4045-935-2060.md` |
| 2024-12-13 | Prysm measures zero bandwidth gain from IDONTWANT | `#networking 2024-12-13` |
| 2024-12-16 | Proposal to raise `GOSSIP_MAX_SIZE` 10 to 15 MiB (PR #4041) decided against at ACDC | `#allcoredevs 2024-12-16` (danceratopz summary) |
| 2025-01-09 | PR #4045 unifies `GOSSIP_MAX_SIZE` and `MAX_CHUNK_SIZE` into `MAX_PAYLOAD_SIZE` (10 MiB); PR #3874 adds `tcp6`/`quic6`/`udp6` ENR keys | `raw/.../cs-prs-misc-...md`, `raw/.../cs-pr-3874.md` |
| 2025-03-28 | PR #4183 "Distributed Blob Publishing" (Fulu, `engine_getBlobsV2`) | gh search (PR title/date only) |
| 2025-04-04 | Beam call #3 dedicated to p2p | `#networking 2025-03-10, 04-04` |
| 2025-04-10 | RS vs RLNC block propagation simulation write-up; Prysm RLNC PoC benchmarks | `#networking 2025-04-10..15` |
| 2025-06-16/21 | Nimbus and Teku still mplex-only on mainnet; "prioritizing upgrading all clients to QUIC" | `#networking 2025-06-16..21` |
| 2025-08-04 | Lighthouse measures prune-backoff violations by Prysm/Teku/Lodestar | `#networking 2025-08-04` |
| 2025-08-27 | PR #4532 removes the deprecated `TTFB_TIMEOUT`, `RESP_TIMEOUT` configs | `#consensus-dev 2025-08-25`, gh search |
| 2025-09-03 | Gossipsub Partial Messages extension (cell-level dissemination) posted; consensus-specs PR #4558 merged 2026-03-25 | `raw/.../ethresearch-23017.md`, `raw/.../cs-pr-4558.md`, `#networking 2025-12-10` |
| 2025-12 | Fulu (PeerDAS) on mainnet; fork digest now XORed with BPO parameters hash | `#networking 2025-12-25` |
| 2026-05-20 | Bi-weekly "P2P networking" call series starts (ethereum/pm #2051) | `raw/.../pm-p2p-networking-calls-2026.md` |
| 2026-06-03 | Lighthouse disables mplex by default (sigp/lighthouse #9365); devnet peering issues with Nimbus/Teku | `raw/.../lighthouse-pr-9365.md`, `#consensus-dev 2026-06-03..08` |
| 2026-07-06 | PR #5330 merged: QUIC MUST and primary, TLS 1.3 for QUIC; TCP+Noise+mplex as fallback | `raw/.../cs-pr-5330.md`, `#networking 2026-06-03..09` |
| 2026-07-06 | go-libp2p-pubsub #719: re-validate and forward a locally re-published message previously IGNOREd | `raw/.../go-pubsub-pr-719.md`, `#networking 2026-07-02..03` |
| 2026-09-03/12 | RowDAS (EIP-8371) prototype measured; Proposed for Inclusion in Hegota | `raw/.../ethresearch-25897.md`, `#networking 2026-09-03` |
| 2026-09-14 | Spec editor proposes full mplex deprecation by the Hoodi Glamsterdam release | `raw/.../cs-pr-3866.md` (jtraglia) |

## 3. How it works (current spec, with history)

All quotes in this section are from `raw/.../spec-phase0-p2p-interface.md` (master) unless marked.

### 3.1 Connection stack

- **Transport.** "All implementations MUST support the QUIC (UDP) libp2p transport and the TCP libp2p transport." "QUIC is the primary transport. When a peer is reachable over both TCP and QUIC, clients SHOULD prioritise peer's QUIC addresses." (PR #5330, 2026-07-06). At genesis (v1.0.0) only TCP was MUST and QUIC was a MAY. All listening endpoints "must be publicly dialable, and thus not rely on libp2p circuit relay, AutoNAT, or AutoRelay"; nodes behind NAT "MUST have their infrastructure configured to enable inbound traffic" (unchanged since v1.0.0; never enforced, see DR-29).
- **Security.** QUIC: TLS 1.3 per the libp2p TLS spec. TCP fallback: "Libp2p-noise ... with `secp256k1` identities"; "clients MUST support the `XX` handshake pattern."
- **Negotiation.** "Clients MUST support multistream-select 1.0 and MAY support multiselect 2.0 when the specification solidifies." Exact-equality version matching.
- **Multiplexing.** Only for TCP: "Clients that support the TCP transport MUST support mplex and MAY support yamux. If both are supported by the client, yamux MUST take precedence." Protocol IDs `/mplex/6.7.0`, `/yamux/1.0.0`.

### 3.2 Gossip domain

- Protocol ID `/meshsub/1.1.0` (gossipsub v1.0 + v1.1 extensions). Parameters: `D` 8, `D_low` 6, `D_high` 12, `D_lazy` 6, `heartbeat_interval` 0.7 s, `fanout_ttl` 60 s, `mcache_len` 6, `mcache_gossip` 3, `seen_ttl` = `milliseconds_to_seconds(SLOT_DURATION_MS * SLOTS_PER_EPOCH * 2)` (768 s on mainnet). Peer-scoring parameters: "currently under investigation and will be specified and released to mainnet when they are ready" (text unchanged since 2020).
- Topic string `/eth2/ForkDigestValue/Name/Encoding`, e.g. `/eth2/446a7232/beacon_aggregate_and_proof/ssz_snappy`. "Clients MUST reject messages with an unknown topic."
- `compute_fork_digest = compute_fork_data_root(fork_version, genesis_validators_root)[:4]` ("4-bytes suffices for practical separation"). From Fulu the digest is additionally XOR-masked with a hash of the blob-parameter-only (BPO) schedule entry: mainnet `ad532ceb` = Electra, `82fae541` = Fulu before BPOs, `cb0d1acc` = Fulu BPO1 (leobago, `#networking 2025-12-25`). **Correction (checked by computation in `experiments/wire-formats`, 2026-11-18):** `82fae541` is only the unmasked prefix of the fork data root; the real mainnet Fulu fork digest is `cc2c5cdb`, then `cb0d1acc` at BPO1 and `8c9f62fe` at BPO2 (these match the Fulu test vectors of the specification and a client log in `sources/discord/archive/fusaka-upgrade.md`).
- Protobuf fields `from` (1), `seqno` (3), `signature` (5), `key` (6) omitted; `StrictNoSign` signature policy MUST be enforced.
- **message-id** (20 bytes): `SHA256(MESSAGE_DOMAIN_VALID_SNAPPY + snappy_decompress(message.data))[:20]` if data decompresses, else `SHA256(MESSAGE_DOMAIN_INVALID_SNAPPY + message.data)[:20]`, with `MESSAGE_DOMAIN_INVALID_SNAPPY = 0x00000000`, `MESSAGE_DOMAIN_VALID_SNAPPY = 0x01000000`. From Altair the topic is mixed into the message-id (nishant0 refers to this, `#networking 2022-10-10`; the Altair section was not re-read for this note, see Not verified).
- Phase0 topics: `beacon_block`, `beacon_aggregate_and_proof`, `beacon_attestation_{subnet_id}`, `voluntary_exit`, `proposer_slashing`, `attester_slashing`; Altair adds `sync_committee_contribution_and_proof`, `sync_committee_{subnet_id}`; Capella `bls_to_execution_change`; Deneb `blob_sidecar_{subnet_id}` (`BLOB_SIDECAR_SUBNET_COUNT` 6, Electra 9); Fulu deprecates blob sidecar topics and adds `data_column_sidecar_{subnet_id}` (`DATA_COLUMN_SIDECAR_SUBNET_COUNT` 128); Gloas adds `execution_payload`, `payload_attestation_message`, `execution_payload_bid`, `proposer_preferences` (per-fork spec files in `raw/`).
- Validation results map to gossipsub v1.1 extended validators: `ACCEPT`, `REJECT` (peer penalised), `IGNORE` (drop, no penalty).
- **Encoding.** `ssz_snappy`: SSZ then snappy **block** format on gossip ("Gossip messages remain relatively small (100s of bytes to 100s of kilobytes) so basic snappy block compression is used to avoid the additional overhead associated with snappy frames.").
- **Size limits.** `MAX_PAYLOAD_SIZE` = 10 MiB uncompressed (since PR #4045; before: `GOSSIP_MAX_SIZE`/`MAX_CHUNK_SIZE`, 1 MiB at genesis, 10 MiB from Bellatrix). `max_compressed_len(n) = 32 + n + n // 6` (snappy worst case); `max_message_size() = max(max_compressed_len(MAX_PAYLOAD_SIZE) + 1024, 1 MiB)`. The encoded `RPCMsg` must not exceed `max_message_size()`. Gloas adds per-type maxima, e.g. `MAX_SIGNED_AGGREGATE_AND_PROOF_SIZE` 16829 bytes, `MAX_ATTESTER_SLASHING_SIZE` 2097616 (`raw/.../spec-gloas-p2p-interface.md`).
- `MAXIMUM_GOSSIP_CLOCK_DISPARITY` 500 ms; `ATTESTATION_PROPAGATION_SLOT_RANGE` 32.

### 3.3 Attestation subnets and ENR

- `ATTESTATION_SUBNET_COUNT` 64 (= `MAX_COMMITTEES_PER_SLOT`). Each beacon node subscribes to `SUBNETS_PER_NODE` = 2 long-lived subnets for `EPOCHS_PER_SUBNET_SUBSCRIPTION` = 256 epochs, chosen by `compute_subscribed_subnet(node_id, epoch, index)`: take the top `ceillog2(64) + ATTESTATION_SUBNET_EXTRA_BITS` (= 6) bits of the node-id, permute them with `compute_shuffled_index` using seed `sha256(uint_to_bytes((epoch + node_id % 256) // 256))`, add `index`, mod 64. The `node_offset` staggers rotations so that not all nodes switch at the same epoch.
- Before PR #3312 (2023-05-10) the rule was per validator: `RANDOM_SUBNETS_PER_VALIDATOR` with `EPOCHS_PER_RANDOM_SUBNET_SUBSCRIPTION` 256 (v1.0.0 validator guide; see DR-18).
- ENR: `secp256k1` (33 bytes, MUST), optional `ip`, `ip6`, `tcp`, `tcp6`, `quic`, `quic6`, `udp`, `udp6`; `attnets` = `Bitvector[64]` (MUST be present if non-zero); `eth2` = SSZ `ENRForkID(fork_digest, next_fork_version, next_fork_epoch)` (16 bytes); Altair adds `syncnets`; Fulu adds custody group count (`cgc`).
- `MetaData(seq_number, attnets)` (v2 adds `syncnets`, v3 in Fulu adds custody count). `seq_number` is independent of the ENR seq.

### 3.4 Req/Resp domain

- Protocol ID `/eth2/beacon_chain/req/<MessageName>/<SchemaVersion>/ssz_snappy`. ONE stream per request. Grammar: `request ::= <encoding-dependent-header> | <encoded-payload>`; `response ::= <response_chunk>*`; `response_chunk ::= <result> | <encoding-dependent-header> | <encoded-payload>`.
- Result byte: 0 Success, 1 InvalidRequest, 2 ServerError, 3 ResourceUnavailable, `[4,127]` reserved, `>=128` client-specific. `ErrorMessage` = `List[byte, 256]`.
- ssz_snappy on req/resp uses snappy **frames**; header = unsigned protobuf varint of the *uncompressed SSZ* length (max 10 bytes); reader MUST NOT read more than `max_compressed_len(n)`.
- From Altair, v2 methods prefix each success chunk with a 4-byte `ForkDigest` context that selects the SSZ type. Example from the channel: first bytes `74, 38, 197, 139` (fork digest) then varint `200, 4` = 584, the SSZ size of `LightClientFinalityUpdate` (mikeneuder, `#networking 2022-10-28`).
- Messages: `Status` v1 (`fork_digest, finalized_root, finalized_epoch, head_root, head_slot`), v2 in Fulu adds `earliest_available_slot`; `Goodbye` (1 shutdown, 2 irrelevant network, 3 fault, >=128 custom); `BeaconBlocksByRange` (v1 deprecated; v2 since Altair; `step` deprecated, must be 1); `BeaconBlocksByRoot`; `Ping` (MetaData seq); `GetMetaData` (v1/v2/v3); Deneb `BlobSidecarsByRange/Root`; Fulu `DataColumnSidecarsByRange/Root`, and on master a new `BeaconBlocksByHead` v1 for backfill; Gloas `ExecutionPayloadEnvelopesByRange/Root`.
- Limits: `MAX_REQUEST_BLOCKS` 1024 (Deneb `MAX_REQUEST_BLOCKS_DENEB` 128); blocks must be served for `compute_min_epochs_for_block_requests() = MIN_VALIDATOR_WITHDRAWABILITY_DELAY + CHURN_LIMIT_QUOTIENT // 2` (33024 epochs, ~5 months, derived in issue #2116); blobs/columns for 4096 epochs.
- Concurrency and rate limiting: "The requester MUST NOT make more than `MAX_CONCURRENT_REQUESTS` [2] concurrent requests with the same protocol ID." "The responder MAY rate-limit chunks by withholding each chunk until capacity is available. The responder MUST NOT respond with an error or close the stream when rate limiting." No TTFB/response timeouts (removed 2024-10-31).

### 3.5 Discovery

discv5 (v5.1) over UDP on its own port, ENRs as signed records; libp2p Kademlia DHT not used. Subnet peers are found by walking the DHT and filtering ENRs on `attnets`/`syncnets` (divma, `#networking 2024-01-08`); discv5 topic advertisement was never deployed.

## 4. Decision records

### DR-1. libp2p (not devp2p) as the CL stack
- *Decision*: build the beacon chain on libp2p (gossipsub, multistream, Noise), with Ethereum's own discv5/ENR for discovery.
- *Options*: devp2p/RLPx (eth1); libp2p; a custom stack.
- *Why*: The Discord has no single "why libp2p" thread; the choice predates the channels (PR #935, 2019-05). Arguments given later: arnetheduck, `#accessible-gossip 2021-03-02`: "the main ones that stand out are better security in the p2p connection (noise vs insecure devp2p encryption scheme), some sense of transport independence (can use both tcp / quic / etc) and the default gossipsub implementation also does some smart mesh maintenance to better manage bandwidth consumption." vorot93, 2021-02-28: "RLP is hardwired in devp2p, and there is no way we move away without remaking the entire protocol." Spec rationale ("Why do we not just support a single transport?"): "Networks evolve. Hardcoding design decisions leads to ossification".
- *Consequences*: the CL inherited libp2p's roadmap risks: multiselect 2.0 never shipped (DR-5); mplex was deprecated upstream while Ethereum still mandated it (DR-4); implementations in many languages (Go, Rust, Nim, JVM, JS, later Zig, .NET, Elixir) must interoperate. Ethereum chose to keep discv5 rather than libp2p Kademlia (DR-25). The Portal network team, comparing both, chose neither and went to uTP over discv5 because of "the simplicity of everything going over a single UDP socket" (pipermerriam, `#accessible-gossip 2021-03-19`).
- *Status*: shipped (genesis 2020-12).

### DR-2. Transport: TCP baseline, then QUIC primary
- *Decision*: genesis: TCP MUST, QUIC optional. Since PR #5330 (merged 2026-07-06): QUIC and TCP both MUST be supported; QUIC is primary and preferred; TCP is the fallback.
- *Options*: TCP only; QUIC only; both. Also WebSockets/WebRTC as optional.
- *Why (2019)*: v1.0.0 rationale: "The QUIC standard is still not finalized (at working draft 22 at the time of writing), and not all mainstream runtimes/languages have mature ... QUIC support. One remarkable example is node.js".
- *Why (move to QUIC)*: arnetheduck, `#networking 2021-09-21`: "one longer-term option is to also support QUIC - that gives some options for hole punching and the like". ben_a_adams, `#consensus-dev 2024-10-12`: with "225ms RTT and 0.1% packet loss your max speed over TCP on ipv4 will be 200kbps". Clients in PR #3866 (2024-08/09) chose to "move straight to QUIC" instead of yamux (DR-4). New spec rationale "Why is QUIC the primary transport?": "native stream multiplexing, built-in TLS 1.3 security, lower connection-establishment latency (including 0-RTT), and superior NAT-traversal properties". wemeetagain, `#networking 2026-06-09`: "the desire is to use QUIC more directly in the future, so I see heavier reliance on QUIC enshrined now being a good stepping stone". raulvk, `#consensus-dev 2025-09-18`: "(near future) with QUIC session resumption and 0-RTT we can bypass the handshake and just send a message".
- *Counter-arguments*: Keep TCP because "ocassionally middleboxes block UDP traffic" (raulk, PR #3866, 2025-11-14). Answer: "we already have a de-facto hard requirement on UDP working (discv5)" (arnetheduck, 2025-11-18). Teku: "some users having issues with UDP port forwarding ... that made them choose to disable QUIC ... users can rely on the MPLEX fallback and might not even know they have some issue with their UDP config" (lucassaldanha, 2026-09-10). sukunrt (review of #5330) replaced "dial QUIC first" with a softer SHOULD because dialers use "happy eyeballs like" logic, and questioned the HTTP/3-camouflage claim: "We'd need ECH to make this work otherwise the ALPN is still sent in cleartext."
- *Consequences*: QUIC's TLS 1.3 handshake now carries the libp2p identity for most connections; Nimbus "doesn't quite yet" have QUIC on by default (tersec, `#networking 2026-06-09`); Teku added QUIC later (2026-09). PQ relevance: the CL now depends on two handshakes (TLS 1.3 in QUIC, Noise XX on TCP) whose key exchange and identity signatures (secp256k1) would both need PQ replacements.
- *Status*: shipped in spec (2026-07); clients defaulting to QUIC as of 2026.

### DR-3. Security handshake: SecIO, then Noise XX; TLS 1.3 only inside QUIC
- *Decision*: Noise (`XX`, secp256k1 identities) for TCP; SecIO removed before Altona (mid-2020); TLS 1.3 is used only because QUIC requires it.
- *Options*: SecIO (libp2p default then), TLS 1.3 over TCP, Noise.
- *Why*: spec: SecIO "requires several round trips to be sound, and doesn't support early data (0-RTT data), a mechanism that multiselect 2.0 will leverage"; "SecIO is not considered secure for the purposes of this specification." Noise: "lightweight and simple to understand, and are used in major cryptographic-centric projects like WireGuard, I2P, and Lightning", with cited formal analyses. TLS 1.3 was described positively (v1.0.0: "Old, insecure, obsolete ciphers and algorithms have been removed ... Handshakes are faster") but was only listed as the QUIC prerequisite; no message in the three channels argues "Noise over TLS" explicitly. Context from networking call #6 (2020-09-09, raulk in chat): "the Filecoin network is now running on Noise as the primary handshake ;-) TLS as fallback; and SecIO has been removed entirely".
- *Transition*: djrtwo, `#networking 2020-04-10`: "you should be able to upgrade in-flight without any issue ... upgraded nodes would support noise and the original protocol with a priority with noise." arnetheduck, 2020-06-30: a Noise-only Altona node "anecdotally gets maybe 80% peers of what my noise + secio nodes get". nishant0, 2020-06-25: "would like to confirm that NOISE works as expected with other clients before Altona's genesis, otherwise we would have a messy altona launch".
- *Status*: shipped (genesis). Still the TCP fallback in 2026.

### DR-4. Stream multiplexer: mplex MUST, yamux MAY, and the long mplex deprecation
- *Decision*: genesis spec "MUST support mplex and MAY support yamux"; yamux takes precedence if both. As of 2026-11, mplex is still MUST for the TCP fallback (PR #5330 kept it after arnetheduck's review: "yamux never made it to the required list of protocols so it's not implemented in all clients"). Spec editor targets mplex deprecation for the Glamsterdam Hoodi release (jtraglia, 2026-09-14).
- *Options*: mplex (simple, no flow control, head-of-line blocking); yamux (flow control, complex); QUIC native streams; Qmux (IETF draft, QUIC API over TCP).
- *Why mplex first*: spec: yamux "Implementations exist in a limited set of languages, and it's not a trivial piece to develop"; mplex "a simple, minimal multiplexer".
- *The debate*:
  - 2020-09-09 call: Jacek (arnetheduck): "What's the plan for yamux? Could we just drop it from the spec? ... QUIC obsoletes all our current protocols." Danny: "yamux is a better protocol that we should migrate to over time."
  - 2023-06-15 libp2p #553: Menduist: "Eth consensus still specifies `mplex` as a 'must have' multiplexer ... some eth2 clients still don't have a prod-ready yamux".
  - pawandhananjay, `#networking 2023-08-16`: "rust-libp2p recently deprecated and removed mplex ... should we maybe remove the hard requirement for mplex"; nishant0: "Go-libp2p removed it 1 year ago and we had to add it back since it is a requirement."
  - Incident: jimmygchen, `#consensus-dev 2023-08-17`: Lighthouse "forked ... We suspect it might be related to Lighthouse not supporting mplex ... lighthouse can't communicate with other clients other than Prysm".
  - PR #3866 (AgeManning, 2024-08-05): mplex "is now potentially becoming a security vulnerability as it is inefficient and unmaintained." arnetheduck (2024-08-08): "our preference would probably be to go straight to QUIC and skip the yamux step, given that yamux is pretty much a dead end anyway (de-facto unmaintained). `mplex` can hang on for a bit longer given its simplicity and battle-testing". Teku and ppopth agreed; AgeManning (2024-09-23): "Looks like consensus is to move straight to QUIC."
  - 2025-11 revival: raulk proposed QUIC primary, "TCP+Yamux+Noise as a fallback", yamux until Qmux stabilizes, "Only then, deprecate mplex"; arnetheduck: "TCP+Mplex+Noise - we never made the move to yamux formally"; on flow control: "mostly a theoretical issue ... if a peer is stuck on one stream, it's likely dead/useless and can be disconnected anyway"; yamux is "a lot more complex than mplex ... Having it in this spec means the security surface of the protocol increases without any real benefit." StefanBratanov (Teku): "Maybe we can deprecate Yamux instead?"
  - tersec, `#networking 2025-06-17`, on a zig-libp2p team asking whether to skip mplex: migrating everyone to yamux "was rejected as an option when it was proposed last week in the interop"; raulvk 2025-06-21: "We're prioritizing upgrading all clients to QUIC and deprecating mplex."
  - nashatyrev, `#networking 2026-06-05`: "yamux is a way more complex than mplex, provides not that many benefits (if any at all in our use case) ... I would prefer to keep fallback protocol simple and battle tested, i.e. TCP + Noise + Mplex".
- *Consequences*: Lighthouse disabled mplex by default (PR #9365, 2026-06-03, "and set stricter substream limits when enabled"); devnets immediately had peering failures with Nimbus and Teku, worked around with `--enable-mplex` (0xunclebill, `#consensus-dev 2026-06-03`; stefanbratanov 2026-06-04: "Teku doesn't support QUIC and yamux is not working properly"). This is the pattern of the whole saga: a library-level deprecation collides with a spec MUST, and the only safe exit is a coordinated move to a transport with native multiplexing.
- *Status*: mplex MUST (TCP), yamux MAY; deprecation proposed for Glamsterdam.

### DR-5. Protocol negotiation: multistream-select 1.0; multiselect 2.0 never arrived
- *Decision*: MUST multistream-select 1.0; multiselect 2.0 MAY "when the specification solidifies" (text still present in 2026).
- *Why one-stream-per-request despite the cost*: raulk (PR #1281, 2019-07-17): "this is currently a bit costly in libp2p due to multistream-select 1.0 negotiation being chatty and stateless. multiselect 2.0 will introduce 0-RTT negotiation"; the spec authors "opted for a forward-looking design, where we assume that multistream-select2 is adopted". djrtwo (2019-07-18): "the additional latency in negotiating streams in ms1 for RPC calls will likely not hinder the protocol too much ... The thing we would be most concerned about is latency wrt pubsub". Spec caveat: req/resp "is not the expected network bottleneck".
- *Later*: 2020-09-09 call: multiselect 2.0 "has limited benefits for Eth2, since we can optimistically open streams with the assumed protocol. Action: Remove multiselect 2.0 from the spec" (the text was never removed). 2021-08-24, agemanning flagged libp2p "protocol-select" (libp2p/specs #349) and security-in-multiaddr (#353); nishant0 proposed supporting both and switching at a hard fork. Neither was adopted.
- *Status*: multistream-select 1.0 in production; per-stream negotiation cost remains (QUIC removes the connection-level negotiation only).

### DR-6. Req/resp shape: one stream per request, one protocol ID per message, ordinal versions
- *Decision*: `/eth2/beacon_chain/req/<name>/<ordinal>/<encoding>`; streams half-closed to delimit request and response.
- *Options*: single long-lived stream with request IDs (old spec, devp2p style); per-message protocol IDs.
- *Why*: zah (PR #1281): "using a single stream requires quite a lot of additional code for tracking the requests that are in flight ... The multi-stream back-end is quite a bit simpler." Spec lists 7 reasons (libp2p routing, independent versioning, partial support, no request IDs). Ordinals: "Using semver for network protocols is confusing ... Network protocol agreement should be explicit."
- *Consequences*: every method upgrade creates a new protocol ID (`/2/` for Altair, `metadata/3` for Fulu); clients carry deprecated v1 handlers (`beacon_blocks_by_range/1` is now "deprecated", MAY return empty).
- *Status*: shipped.

### DR-7. Req/resp encoding: SSZ + snappy frames; prefix = uncompressed SSZ length
- *Decision*: PR #1606 (merged 2020-03-09): varint of the raw SSZ length, then snappy framed stream.
- *Options* (protolambda, `#networking 2020-02-03`): "A) we prefix the length of the compressor output to then decompress and decode the chunk as whole. B) we prefix the length of the actual data, stream compression and decompression ... Maybe we can do an option C: length prefix for both". Also: snappy block vs frames; drop the prefix entirely because snappy carries the length (agemanning).
- *Why*: protolambda: option A means "3 copies ... of the chunk in memory. Fine if we don't plan for big chunks, but not pretty"; with B "you can compress on the fly, and don't need to buffer the full compressed thing. Getting the byte-length of an ssz value should be super cheap". nishant0 (Prysm had A) argued gains were small "with the largest objects being blocks". zah: the "encoding dependent header" wording existed "exactly due to snappy". AgeManning (PR #1606): frames "may not be super important for us now ... but could be more useful for larger objects in the future." djrtwo: "I am pro frames." Spec adds DoS reasons: the prefix enables "much stricter message length limiting based on SSZ type information".
- *Consequences*: readers can pre-allocate and bound reads (`max_compressed_len(n)`); this framing carried unchanged into blob/column sidecars.
- *Status*: shipped.

### DR-8. Gossip encoding: snappy block, one encoding, encoding named in topic
- *Decision*: topic suffix `ssz_snappy`; one encoding network-wide; non-snappy removed (issue #1931, 2020-07).
- *Why topic suffix*: djrtwo (PR #1281): "specifying the compressed encoding via the protocol ID seems to be in the spirit of libp2p and gives us flexiblity"; AgeManning/zah/arnetheduck converged on "multiple topics segregating the encodings" because "during transition periods it's also easy for clients to publish to multiple topics" (arnetheduck). Spec: "Supporting multiple topics/encodings would require the presence of relayers to translate".
- *Why remove plain SSZ*: rauljordan (#1931): Prysm's "security audit concluded allowing these two options is a security risk that can result in a network partition". ajsutton: Teku "doesn't mix and match"; arnetheduck: "supporting both, when writing a new client, is more work".
- *Why snappy*: spec: "used in Ethereum 1.0 ... can calculate the size of the uncompressed object without inflating it in memory. This prevents DOS vectors".
- *Status*: shipped.

### DR-9. Network separation: fork digest in topics, ENR `eth2`, Status
- *Decision*: `ForkDigest` = 4 bytes of `hash_tree_root(ForkData(current_version, genesis_validators_root))`; in topic names, ENR `eth2` (`ENRForkID`), `Status`, and (Altair+) req/resp context bytes.
- *Options*: fork version only; EIP-2124-style forkID (fjl, 2019-12-17); chain ID; deposit contract address (djrtwo 2020-03-25).
- *Why*: arnetheduck (`#networking 2020-02-08`): broadcast messages become incompatible at forks and "it would be nice to be able to subscribe to a specific eth2 network without having to listen to all of them (ie etc vs eth)". PR #1624: "Gossipsub peers are separate from the ETH2 RPC protocol, and thus cannot rely on the application-level `Status` negotiation". m.kalinin (2020-05-07) on why not the whole `Fork` object: a contentious fork "could decouple the fork version with setting a few highest bits to `1`" (now in the spec FAQ).
- *Consequences*: pre-genesis peering problem (raulj, 2020-03-31: after genesis "we'll have to modify our ENR and basically resubscribe to all gossip topics ... seems really brutal"); resolved by forming ENRs only after genesis is known (7-day `GENESIS_DELAY`) with a zero-root bootnode ENR. The Fulu BPO XOR mask surprised a new Elixir client author who dropped all mainnet peers (ryg9705, 2025-12-25: "Is this covered in a test vector that I must have missed?").
- *Status*: shipped.

### DR-10. Message-id: content addressing, 8 vs 20 bytes, snappy domains, topic
- *Decision*: content-based message-id (not libp2p's `from`+`seqno`), now 20 bytes of SHA256 with domain separation by snappy validity.
- *History*: genesis drafts used base64 of the hash (agemanning 2020-07-27: message-ids "no longer need to be strings and can be bytes"; protolambda: "Base 64 has a `4/3` overhead"). PR #2044 (2020-09-14): raw SHA256 truncated to **8 bytes** after a bandwidth estimate (AgeManning: IHAVE can carry up to 5000 ids, "5000*21 = 105kb per heartbeat per peer per topic"; collision probability per epoch at 4M validators: "8 bytes ~ 5.5e-5%"; blacktemplar: "in average one collision (in the whole network) every 22 years"). PR #2089 (2020-10-07, djrtwo): back to 20 bytes because "8 byte messages unsafe due to ability for attacker to pre-compute lookup table" and "compressed snappy messages are not guaranteed to be unique for a given decompressed message".
- *Why content-based*: spec: duplicates arise from "A validator client connected to multiple beacon nodes", partial aggregates, re-publishing.
- *Consequences*: during Medalla "We have like 4 different versions of the message id" (nishant0, 2020-10-15) and Lighthouse held back scoring "because we're affraid lighthouse will segregate itself on the network unless we all agree on specific gossip params" (agemanning). nishant0 (2022-10-10) to an Erigon dev using keccak ids: the id must "delineate the message for a specific topic, otherwise a peer could send the same message for a different topic and we would simply 'accept' it"; using keccak "is guaranteed to have you banned by cl clients". The same 8-byte collision argument resurfaced in 2024: nishant0 on truncated digests, "The total hashrate of the bitcoin network is 600 exahashes / second ... Increasing it to 16 bytes would mitigate it for now" (`#networking 2024-04-04`).
- *Status*: shipped. Message-ids are now also the unit of IDONTWANT (DR-15).

### DR-11. Anonymous gossip: `StrictNoSign`
- *Decision*: omit `from`, `seqno`, `signature`, `key`; enforce strictly (PR #2060, 2020-09-30).
- *Why*: protolambda (issue #1981): "some clients use it, some randomize it, some verify it - it's a privacy issue - with enough effort, you can cause a little peer-scoring chaos". agemanning (2020-08-24): "We don't want the publisher to be verified or known". Spec: fields "Expose origin of sender (`from`), type of sender (based on `seqno`)".
- *Migration* (djrtwo 2020-08-24): "a. have all gossipsub implementations add support for empty fields ... b. roll this out as a default ... c. swap to strict validation requirement ~10 days after". Problems: empty-bytes `seqno` vs absent field (Nimbus bug, arnetheduck `#libp2p 2020-09-14`); Lodestar "should be sending random bytes as seq no" (wemeetagain 2020-08-29). agemanning's validation policy "If it exists, validate it ... I don't want to propagate invalid messages. Because if another implementation decides to validate something I've sent, they could think I'm malicious." Call #6: "We would prefer to be as strict as possible about message contents ... Does this mean that we're not really using protobuf? In principle, it does."
- *Status*: shipped.

### DR-12. Gossipsub mesh parameters
- *Decision*: D=8, D_low=6, D_high=12, D_lazy=6, heartbeat 0.7 s, mcache 6/3, fanout_ttl 60 s.
- *Why*: spec FAQ: D values are "recommended defaults"; 0.7 s heartbeat "recommended for the beacon chain in the GossipSub evaluation report by Protocol Labs"; `mcache_len` raised by one "to ensure that mcache is around for long enough for `IWANT`s to respond to `IHAVE`s in the context of the shorter `heartbeat_interval`".
- *Tuning debate*: nishant0 (2020-11-09): with 0.7 s heartbeats `mcache_gossip`=3 "gives a window of only 2.1 seconds" and Medalla showed unfulfilled IWANT promises; agemanning offered 12, nishant0 proposed 7-8 for Toledo. No spec change resulted.
- *Consequences*: the minimum peer count to hold D_low in every subnet became a real constraint after the attnets revamp: Menduist (PR #3312): "dLow in every subnet: `64 * 6 / 2` = 192 ... = 204 peers".
- *Status*: shipped, unchanged since 2020 except `seen_ttl` (now 2 epochs).

### DR-13. Gossipsub v1.1 peer scoring: adopted, never specified
- *Decision*: gossipsub v1.1 MUST (with extended validators); scoring parameters left to clients ("under investigation" since 2020).
- *Why v1.1*: hardening against attacks (Protocol Labs, call #4: "peer scoring, grey-listing, back-offs"; Least Authority audit 2020-07-07). djrtwo, 2020-05-13: protocol string unchanged at first because "v1.1 is fully backwards compatible with v1.0 (and even floodsub!)", corrected to `/meshsub/1.1.0`.
- *Problems raised*:
  - Syncing nodes look like censors. agemanning (`#libp2p 2020-06-22`): "A syncing peer shouldn't propagate any attestations ... It will then look like a censoring peer"; arnetheduck: "ideally one would subscribe as a listening-only peer ... subscribe-then-sync plugs all the race conditions". Lighthouse chose "not subscribe on start up and as soon as sync completes subscribe" (2020-08-24).
  - Per-topic parameters for dynamically joined subnets (go-libp2p-pubsub #346, nishant0 2020-05-29).
  - Pre-genesis messages (nishant0 2020-10-15): disable scoring until genesis.
  - Listen-only tools banned: 0x1dea (2020-08-25) said the v1.1 spec "made such possibility useless" for Nimbus's passive inspector; jgm (`#consensus-dev 2021-02-12`): peer scoring "would kick them out and blacklist them".
- *Parameter source*: blacktemplar's script derives topic weights from expected message rates per active validator count (issue #2009; gist link in `#networking 2020-11-04`; the gist raw file could not be fetched). agemanning (2021-08-19): "The gossipsub scoring parameters have been proposed amongst clients, but ultimately each client will tweak and modify their parameters".
- *Earlier philosophy*: fjl (2019-12-17): "there is no peer scoring in geth ... disconnect the peer for any protocol breach ... any reputation system can be gamed in some way". arnetheduck: scoring "is a client implementation detail that has no network-level implications".
- *Consequences*: IGNORE-based spam is unpunished by protocol (bd_0, 2021-08); arnetheduck's answer (2021-08-19): "you need to spend an equal amount of sending bandwidth as the amount of 'damage' you can cause - there's no amplification factor to exploit (per IGNORE)". Protocol hygiene still differs: agemanning (2025-08-04) found Prysm, Teku and Lodestar sending GRAFTs inside the prune back-off window (58/44/30 violations).
- *Status*: shipped as client-specific; no spec values.

### DR-14. Flood publishing
- *Decision*: 2020: use v1.1 flood publish on all topics; 2024: Lighthouse disabled by default; Teku offered opt-out.
- *Why on*: nashatyrev (2020-08-31): "handy to push own validator attestations and blocks for better propagation time"; djrtwo: "I think in general that we should use it across the board on our topics".
- *Why off*: large blob-carrying blocks from home stakers. .paulharris (`#allcoredevs 2024-09-27`): "working on bandwith solutions like allowing stakers to turn off flood publishing". pawandhananjay: "we have disabled flood publish by default for more than 6 months now and haven't seen any latency issues." With private blobs, jimmygchen (`#peerdas-testing 2025-04-03`) still suggests "a strategy similar to flood publishing, assuming the node has high bandwidth".
- *Status*: client choice.

### DR-15. IDONTWANT (gossipsub v1.2)
- *Decision*: libp2p PR #548 (Nashatyrev, Menduist), merged 2024-05-15; deployed in clients around Devcon 2024.
- *Why*: "notifies mesh peers to suspend sending back the full publish message based on its `messageId`"; "~30% traffic reduction and ~3-5% message delivery latency reduction" in simulations. Origin: Menduist's "ChokeMessage" study for 0.5 MB messages (HackMD `X1DoBHtYTtuGqYg0qK4zJw`), which also found "even eleminating 100% of duplicates has a very limited impact on propagation time in this scenario (about ~12%)" and proposed staggered relaying and BBR (">15%"). Ralexstokes (`#allcoredevs 2024-09-19`, ACDC summary): IDONTWANT "should save some bandwidth for a node and give us more room to consider raising the blob parameters, even ahead of PeerDAS". cskiraly (`#data-availability-sampling 2024-07-27`): some links carry a message "twice ... in both directions, due to information delay ... On the specific node this amounts to 30%".
- *Measured effect*: nishant0 (`#networking 2024-12-13`): "by the time we broadcast these control messages the blobs are already inflight from all our other mesh peers ... Would explain why there has been 0 improvement in bandwidth usage ... it does look like we are trying to optimize for a race." agemanning: hard to judge because "only 50% of our peers had updated"; proposed cancelling queued sends. jimmygchen (`#peerdas-testing 2025-02-20`): "IDONTWANT doesn't really work :/". cortze (2025-06-05) asks whether Nimbus cancels in-flight sends. MarcoPolo (ethresear.ch 23017): in a low-latency Kurtosis test "IDONTWANTs are not effective".
- *Status*: shipped; benefit disputed. Motivated push-pull designs (DR-17).

### DR-16. Batch publishing, staggered sends, choke
- *Decision*: client-local options, not spec.
- *Why*: cskiraly (`#peerdas-testing 2025-04-03`): batch publishing changes the default where "peers are selected, and a copy is immediately queued to each"; with many columns per block it interleaves messages so first copies of every message leave first. jimmygchen (2025-03-07): "useful change without requiring protocol coordination". Teku: "we don't have batch publishing".
- *Status*: implementation-level (go-libp2p and others); not specified.

### DR-17. Partial messages (gossipsub extension) for cell-level dissemination
- *Decision*: consensus-specs PR #4558 (MarcoPolo) merged 2026-03-25; libp2p spec PR #685.
- *Why*: with `getBlobs`, nodes often hold most of a column locally; "if even a single blob is missing then nodes must wait for the full columns". Partial messages use an application "Group ID" (block root) plus a bitmap; "does not require consensus changes, can be deployed in a backwards compatible way". Two-supernode Kurtosis test: "nodes send 10x less data" (ethresear.ch 23017).
- *Objection*: arnetheduck (`#networking 2025-12-10`): "this does not at all look like something that libp2p needs to concern itself - ie it looks very 'application-specific' and looks like it could ostensibly be solved in the ethereum spec instead".
- *Status*: specified (2026); a dedicated `#cell-level-deltas` channel continues the work (not read for this note).

### DR-18. Attestation subnets: 64 subnets, from per-validator random to per-node deterministic backbone
- *Decision*: 64 subnets. Genesis: each validator subscribes to a random long-lived subnet for 256 epochs and advertises it in ENR `attnets`. Since PR #3312 (2023-05-10): each *beacon node* subscribes to 2 subnets derived from its node-id.
- *Why 64*: fjl (2019-12-17): "if eth2 uses 64 shards initially, shard participation could be a bitmap because it fits into ENR"; djrtwo: subnets "loosely map to shard subnets that will fully form in phase 1"; spec: "currently set to be equal to `MAX_COMMITTEES_PER_SLOT` if/until network tests indicate otherwise".
- *Why a backbone at all*: spec: Phase 0 has no shard committees so "there is no stable backbone". Before persistent subnets existed clients subscribed to all subnets (arnetheduck 2020-02-27); "The biggest bottleneck of this 'workaround' is having to verify signatures of all unaggregated atts" (terencechain). Random subscriptions also hide validators: p_bitfly (2020-08-05) "very easy to identify validating nodes by their attestation subnetwork subscriptions"; nishant0: "not really a foolproof way, but it does help".
- *Why change in 2023*: PR #3312: "there currently is no way to enforce validators to subscribe to long-lived subnets"; per-node rule is enforceable, tunable via `SUBNETS_PER_NODE`, removes bandwidth penalty for big operators, would let the `attnets` field go ("improving validator privacy"), and lets discovery target node-id prefixes. Data: 4.2k mainnet nodes, "45% ... not subscribed to any long-lived subnets", "7% ... subscribed to 64 or more", ~500 nodes per subnet before, "just under 200" after with 2. Downsides listed: known-in-advance mapping "could lead to some additional forms of DOS vectors", node-id grinding. Nashatyrev (2021-11-09) had anticipated this: post-merge most nodes would be non-validating; "Does it probably make sense to obligate non-validator nodes to persist on at least 1 subnet?" nishant0 (`#consensus-dev 2023-07-14`): helps "at the cost of increasing bandwidth consumption for the average node".
- *Follow-up rejected*: PR #3545 (2023-11) wanted pure prefix mapping for prefix-targeted Kademlia lookups; djrtwo: "does this make it much easier to grind node-id's"; arnetheduck: if clients "optimising kad lookups by prefix, they will no longer connect to subscribe-all-subnets nodes". Closed 2024-08.
- *Status*: shipped (node-id backbone); down-scoring for non-compliant nodes was deferred to "a subsequent hard fork" and is not in the spec.

### DR-19. Aggregation path and attestation bandwidth
- *Decision*: unaggregated `Attestation` on subnets, `SignedAggregateAndProof` (with selection proof) on a global topic. Electra changed subnet messages to `SingleAttestation` (EIP-7549 context, PR #3559 discussion).
- *Why selection proofs*: spec: "an attacker can create any number of honest-looking aggregates and broadcast them to the global pubsub channel."
- *Bandwidth proposals in the channel*: funnygiulio (2024-03-31/04-01, ethresear.ch 19157) claimed attestations are "responsible for 90% of the traffic" and proposed gossiping `AttestationData` separately ("would halve attestation's related traffic"). Rejected: potuz: "Need a DA layer for the signed messages ... Need some anti-dos mechanism ... Definitely more complex on a critical time path"; agemanning: "For most attestations currently we can get them, check if they are good to send to others, then immediately send them ... Currently, this happens 95+% of the time ... we are coupling two gossipsub topics with the propagation rules ... To my knowledge, we don't do this anywhere currently"; "As soon as we add a signature, then the messages are unique and gossipsub cannot de-duplicate them (this is an annoying thing that is currently happening on the aggregate topics)"; nishant0: "You tradeoff bandwidth for increased latency". jgm (2024-04-01): let staking services broadcast one aggregate instead of "tens or even hundreds of separate attestations per slot". Sukun's "Bundling attestations EIP" was on the 2026-07-29 P2P call agenda.
- *Status*: unchanged design; bandwidth of attestations remains a live topic (relevant to PQ signatures, Section 6).

### DR-20. Liveness and peer metadata: Ping + MetaData, no `hello`
- *Decision*: `Ping(seq_number)` + `GetMetaData`; `Status` stays a sync handshake; no client-version field in the protocol (libp2p identify `agentVersion` used instead).
- *Options*: periodic `Status` as ping (Prysm practice: twice per epoch, jgm 2020-03-05); subnets in `Status`; ENR seq in ping; separate `hello` (issue #1531).
- *Why*: agemanning (2020-03-19): a discv5-like PING "gives us access to all peers ENR's"; djrtwo (2020-03-20): "there might be other items in the future that we want to exchange on a regular interval. A general ping with a light payload seems reasonable." Felix (call #4): "For real-time in-protocol information exchange ENR is not ideal ... If we are connected to a peer, we already have an authenticated session"; TCP keepalives "are not reliable". On `hello`: arnetheduck: "adding a special message with the 'at-connection' semantic represents an implementation burden"; client-id would start an arms race ("who will fingerprint the remote client the best?"); mpetrunic: it "would make quite easy to find nodes with vulnerable software". arnetheduck (2019-12-18): "you want the cost for a potential attacker to be at least as high as that on the node". arnetheduck (2021-10-20): "ping requests are pretty useless from a utility point of view - they basically announce that you have nothing important to say".
- *Status*: shipped (Ping/MetaData v1..v3).

### DR-21. Goodbye reason codes
- *Decision*: spec defines 1-3; clients use private codes >=128 (Teku 128 "failed to verify network", 129 "too many peers"; Lighthouse 250 BadScore, 251 Banned, 252/253 proposed).
- *Why not standardize more*: arnetheduck (2020-06-25): "whatever number the peer sends, the logic on the other side will be similar: reconnect later ... often these error numbers end up just being volumnious annoyances in the spec". Side effect: ajsutton (2020-08-04): Teku drops at handshake when full, so it never shows up "in node crawling stats".
- *Status*: shipped as is.

### DR-22. BlocksByRange semantics: empty responses, server picks branch, `step` deprecated
- *Decision*: zero chunks allowed (option 0); response from server's fork choice; `step` deprecated (must be 1).
- *Why*: arnetheduck (2019-12-18): empty range "can be resolved either by having no `response_chunk` or ... 'no data' error code, or ... a 'null' marker ... the first option seems the easiest and most consistent". Spec: a "null" signal "may be wrong - for example in the case of a malicious node". `step` was used by Prysm "to distribute requested blocks across peers" (nishant0 2019-12-09); Lighthouse rate-limited large steps (agemanning 2020-09-14); arnetheduck: "if sending a large step size is wrong, it would make more sense to put a limit on it in the spec (or remove stepsize altogether)".
- *Related*: `RecentBeaconBlocks` null-padding dropped (djrtwo's rationale for 1:1 was "fast or parallel verification", arnetheduck "we could also change the request to be single-block"); root lookups only from finalized to bound random DB misses (m.kalinin 2019-09-04 "random `null` lookups bypasses all caches and eventually hits disk").
- *Status*: shipped.

### DR-23. Rate limiting: error code vs withholding; removal of timeouts
- *Decision*: no rate-limit error code; responder withholds chunks; requester limited to `MAX_CONCURRENT_REQUESTS` = 2 per protocol; `TTFB_TIMEOUT`/`RESP_TIMEOUT` deprecated (PR #3767, 2024-10-31) and removed from config (PR #4532, 2025-08-27).
- *Options*: rate-limit error code with cooldown (mcdee PR #1577 2020; Lighthouse's `[Code -128] Rate limited: wait 400.633933ms`, seen by ajsutton 2020-09-14; nashatyrev 2021-10-19 `RateLimitExceeded`); max 1 in-flight (RLPx-like); server-side slow serving.
- *Why withholding*: arnetheduck (2020-09-14): "if a rate limiting error is added to the spec, then it's expected that clients will implement back-offs - that in consequence means that hammering small requests until rate limited is an expected behaviour". 2021-10-20: "the server withholds the response until the client is within the quota ... the client can judge how good a server is by the only metric that mattters: how many valid blocks is this server giving me, per second". agemanning's counter: slow responses look like timeouts and get the server penalised; "Having an RPC rate limit message distinguishes the two". jlokier (2021-10-21) against tight limits: "when the network bandwidth-delay product is high compared with the server's processing time, there will be gaps in the data flow with 2 in flight requests". PR #3767: PeerDAS sampling has no known availability time, so deadlines "artificially introduce latency"; "the timeouts have historically not been implemented fully in clients".
- *Trigger*: nashatyrev (2021-10-19): "On merge event we hit the issue when Teku was regularly disconnecting Lodestar due to exceeding block request rate limit."
- *Status*: shipped (Fulu-era spec). pawandhananjay (2025-08-25): Lighthouse still uses 10 s internally.

### DR-24. Maximum message sizes
- *Decision*: 1 MiB (genesis) to 10 MiB (Bellatrix) to unified `MAX_PAYLOAD_SIZE` 10 MiB (PR #4045, 2025-01) with derived compressed and frame limits; 15 MiB proposal rejected (ACDC, 2024-12).
- *Why*: Bellatrix: `transactions` "can validly exceed the `GOSSIP_MAX_SIZE` limit (1 MiB)". Spec: "blocks ... cannot be fully verified synchronously as part of gossipsub validity checks. This means that there exist cases where invalid messages signed by a validator may be amplified by the network"; limit on uncompressed size "to protect against decompression bombs". PR #4045 lets clients drop attestations far above their ~485-byte SSZ bound early.
- *Status*: shipped; Gloas adds per-type maxima.

### DR-25. Discovery: discv5 + ENR, shared with the EL, topics never shipped
- *Decision*: discv5 (upgraded to v5.1 before genesis), ENR with `eth2`, `attnets`, `syncnets`; shared DHT with EL nodes; no topic advertisement.
- *Why discv5 not libp2p Kad*: spec: Kad "is a fully-fledged DHT ... with content routing and storage capabilities, both of which are irrelevant"; sharing with eth1 gives "additive effect on network size". ENR vs multiaddr (donschoe 2020-04-28 operator complaints): fjl: "ENR is a metadata container format ... all info you could ever need to make a connectivity decision"; agemanning quoting discv5 rationale: "Signing records prevents any intermediary node from changing the content of a record"; ajsutton: a multiaddr carries a hash of the key but discv5 needs the public key.
- *Shared DHT cost*: jrhea (issue #1770): shared table "could significantly slow down the search for peers within specific attestation subnets"; nishant0: filtering "goes against the goal to have one global dht".
- *discv5.1*: call #6 (2020-09-09): v5.0 DoS (amplification, cheap random node-ids forcing hashing); "let's implement v5.1, definitely for mainnet". fjl (`#discv5-focus 2020-08-16`): "I wouldn't recommend rolling out the 5.1 upgrade in parallel with 5.0 ... incompatible". agemanning (2020-09-22) feared fragmentation; nishant0: "co-ordinated release of switching bootnodes".
- *Topics*: divma (2024-01-08): topics "were not implemented and are not currently in use"; fjl: "There is no general solution to the sybil problem ... In order to be shared by other nodes, a node must be reachable on the signed endpoint they are advertising"; "attacking the discovery for the purpose of attacking discovery is pointless"; on scoring in discovery: "scoring has other problems as well, which is why we don't really do it in EL networking". discv5.2 (2023-03-31): handshake DoS tweaks, NAT hole punching, optional ed25519 identities.
- *Eclipse resistance*: agemanning (2021-01-28): Lighthouse picks a random distance and does not "return the query early until all nodes close to a random distance have been contacted"; ajsutton (2021-02-16/17): keep outbound peers, "I think it's 10% are entirely randomly selected outbound connections".
- *Status*: shipped; PQ note: ENR identity is secp256k1 (`secp256k1` key MUST); fjl offered ed25519 identities in v5.2.

### DR-26. Gossip validation order and the proposer check
- *Decision*: block gossip requires correct `proposer_index` for the slot; if shuffling is unknown the block "MAY be queued".
- *Why*: djrtwo (2020-03-25): "This ensures that we don't have a size N-1 DoS vector at each slot (for non-assigned proposers)". paulhauner: "verify the signature, _then_ verify that the proposer index is correct ... protected against random people ... causing us to load some obscure state from disk"; djrtwo: "MAY queue" because "a cartel of N validators have an allowance of at least N-1 valid looking sigs per slot". Spec: "The prohibition of unverified-block-gossiping extends to nodes that cannot verify a signature due to not being fully synced".
- *Status*: shipped.

### DR-27. IGNORE then forward: attestations that arrive before their block
- *Decision (2026)*: go-libp2p-pubsub #719 re-runs validation for a locally re-published message that was earlier ignored; Lighthouse already defers the validation result until the block arrives.
- *Why*: sukunrt (`#networking 2026-07-02`): fanout peers that have not yet seen the block IGNORE early attestations and "won't forward the attestation to the mesh again"; the alternative "is for attestors to just attest at 4s mark". tersec: "'allows republishing', i.e. 'allows consuming significantly more resources' ... this also disables a certain aspect of DoS-protection", later "IGNORE turning into post-hoc ACCEPT ... it's safety-neutral, but no, Nimbus doesn't do this". danielknopik (2026-07-03): "LH does this, by not reporting a validation result to libp2p until the block has been received". potuz (2026-07-13): "We were badly affected by this".
- *Status*: implementation-level, divergent across clients.

### DR-28. Blob availability from the EL mempool (`getBlobs`) and distributed publishing
- *Decision*: Deneb clients SHOULD call `engine_getBlobsV1` on a valid block and re-publish blobs as if gossiped (PR #3864, 2024-10-30); Fulu: `engine_getBlobsV2`, convert to columns and publish only on subscribed column subnets (PR #4183, 2025-03-28).
- *Why*: home-staker blob blocks reorged because the uplink could not push 6 blobs in time (`#allcoredevs 2024-09-27`: block seen at ~1.8 s but a Teku node "gave up at about 5.8 seconds"). nishant0: with execution-apis #559 "We wont have to artifically restrict blobs packed in by homestakers. It allows the block + commitments to be broadcasted out first." terencechain: "The problem is if L2s switch to a private mempool"; nishant0: they "have more than enough bandwidth".
- *Status*: shipped (Deneb clients, Fulu spec). Basis for partial messages (DR-17).

### DR-29. Inbound connectivity, NAT and privacy
- *Decision*: spec requires publicly dialable endpoints but does not enforce; no anonymity layer.
- *Arguments*: ajsutton (2021-03-06): many nodes refuse inbound, so open-port nodes get "too many peers" pressure; potuz (2021-08-31) proposed a dial-back check; ajsutton: possible via ENR in metadata, but "I'm still a bit wary of making it a hard requirement"; nishant0 (2021-09-01): ISPs/VPNs mean "we can't make this a hard requirement without cutting off a non trivial amount of node operators". Privacy (2022-08-16..09-01): paulmillr raised Tor; nishant0: Tor "latency concerns for a validator"; ENRs "don't have support for onion services"; asn_d6: an anonymity network inside eth p2p is "gonna be a pretty huge task (you will basically have to do implement tor all over again)"; arnetheduck: "the gossip network is protected because we verify signatures - we can verify signatures because the messages are clear-text - without signature verification, we need a replacement mechanism (one such mechanism is RLN)". 2025-06-25: Dandelion++ for transactions discussed; marcopolo__: "Latency is the biggest concern ... make this a sidecar"; cskiraly: Dandelion++ epochs "in the order of 10 minutes" do not fit.
- *Status*: open; 2026 calls discussed SPREAD ("anonymous dissemination") on 2026-07-15.

### DR-30. Light clients and partial-protocol peers
- *Decision*: full nodes tolerate gossip-only or subset peers; light clients got separate req/resp and gossip topics later (Altair).
- *Arguments*: jonny.derp (2020-03-23) on dropping peers that do not implement all MUSTs; ralexstokes: "a good outcome here is that you can't (readily) distinguish a light peer from a full peer -- this would help us avoid the situation on eth1 where there are basically no light client servers"; m.kalinin: light clients cannot validate and so "Honest light client will never propagate a block"; arnetheduck's poll (2020-05-19); Prysm/Lighthouse kept gossip-only peers ("I might be a relay node").
- *Status*: shipped as client policy.

## 5. Numbers worth quoting

| Number | Context | Source |
|---|---|---|
| 419 of 633 attestations and 7 of 11 blocks discarded in 5 min | Prysm testnet, messages from peers before handshake ("about 2/3") | jgm, `#networking 2019-12-17` |
| ~100 nodes | Prysm testnet size 2019-12; "scaling beyond the ~100 range is very undertested"; expected 600-2000 beacon nodes in Phase 0 | jgm 2019-12-17; call #4 notes (Danny) |
| 1% | Status overhead if 100 B added to a 10 kB block request | arnetheduck 2019-12-18 |
| 80% | peers of a Noise-only vs Noise+SecIO node on Altona | arnetheduck 2020-06-30 |
| 2.1 s | IWANT window with `mcache_gossip`=3 at 0.7 s heartbeat | nishant0 2020-11-09 |
| 105 kB vs 85 kB | IHAVE bytes per heartbeat per peer per topic at 5000 ids, 20 vs 16-byte ids | AgeManning, PR #2044 |
| 5.5e-5% per epoch | 8-byte message-id collision probability at 4M validators ("one collision ... every 22 years") | AgeManning/blacktemplar, PR #2044 |
| 14-16 ms | Lodestar time to validate one aggregate on Prater | dapplion 2021-03-23 |
| 47 of 50 | peers with subnet subscriptions seen by a non-validating node (2021-11) | nashatyrev 2021-11-09 |
| 61 committees/slot, 122 validators/subnet, 976 aggregates/slot, ~2716 signatures/slot | ~250k validators, per-slot load estimate (aggregate count corrected 2021-11-24) | nishant0 2021-11-17/24 |
| 4.2k nodes; 45% no subnets; 7% >=64 subnets; ~500 nodes/subnet, ~200 after revamp | DHT crawl 2023 | AgeManning, PR #3312 |
| 204 peers | minimum to keep D_low in all 64 subnets plus D_high in own 2 | Menduist, PR #3312 |
| 95+% | attestations validated and forwarded immediately | agemanning 2024-04-03 |
| ~30% traffic, ~3-5% latency | IDONTWANT simulations | libp2p PR #548 |
| ~12% | propagation-time gain from removing all duplicates for 0.5 MB messages; BBR >15% | Menduist HackMD |
| 0 | bandwidth improvement from IDONTWANT on Prysm nodes | nishant0 2024-12-13 |
| 60 peers, block at ~1.8 s, blobs abandoned at ~5.8 s | Sept 2024 home-staker blob block reorg | tbenr, .paulharris, `#allcoredevs 2024-09-27` |
| 25 to 200 | default peer targets across CL clients | ajsutton 2024-03-02 |
| 58 / 44 / 30 | prune-backoff violations by Prysm / Teku / Lodestar in one Lighthouse experiment | agemanning 2025-08-04 |
| 10x | less `DataColumnSidecar` data sent with partial messages (2-node Kurtosis) | ethresear.ch 23017 |
| 162 ms per blob recovery; 5.18 s vs 40 ms CPU per reconstructor per slot at 32 blobs; 20.7 s vs 162 ms at 128 | PeerDAS vs RowDAS | ethresear.ch 25897 |
| 5-7 s | Teku identify time vs go-libp2p's new strict 5 s timeout | barnabasbusa 2026-08-07 |

## 6. Open questions and live debates (late 2026)

1. **mplex removal and the TCP fallback.** Spec editor wants mplex gone by the Glamsterdam Hoodi release; Teku/Nethermind-style users with broken UDP rely on it; raulk/MarcoPolo prefer yamux (flow control) or Qmux; arnetheduck/nashatyrev/Teku prefer keeping mplex or dropping TCP entirely (PR #3866 thread, `#networking 2026-06-05..09`).
2. **Whether gossipsub is the right primitive for large data.** IDONTWANT's real-world benefit is disputed; partial messages, batch publishing, RLNC/RS coding (potuz and nashatyrev's simulations, 2025-04), "Fast payload broadcast" (EIP-8411) and "Informed diffusion" were on the 2026 P2P call agendas. ethp2p (Raul Kripalani) is developed partly for the lean consensus effort ("minp2p and ethp2p efforts, which are lean-specific, but that cross feeds into lean network choices", `#consensus-dev 2025-10-24`).
3. **Attestation bandwidth and PQ signatures.** potuz (`#networking 2025-08-12`) on aggregation cost with 256-validator committees: "I do think that it has to be sublinear"; robertosaltini (2025-08-13): "a parallel effort to benchmark the perofrmance of post quantum signature aggregation". The 2026-06-03 P2P call had "PQ devnets simulations update". No CL networking decision about PQ signature sizes appears in these three channels.
4. **Peer-scoring standardization.** Still per client; a 2026 question from a new client team got "the peer scoring is mostly up to implementation ... kind of self-regulating" (nashatyrev, `#consensus-dev 2026-06-05`).
5. **Validator privacy at the network layer.** Unsolved; SPREAD presented 2026-07-15.
6. **Forwarding of IGNOREd messages.** Lighthouse defers; Nimbus does not; go-libp2p now re-validates local re-publishes.
7. **Networking conformance tests.** __flcl (2026-06-18) proposes execution-spec-test-style networking tests; fjl: devp2p has hive tests and "something similar is needed for CL testing".
8. **Service discovery** (Felix, 2026-10-07 call) and an ENR `snap` entry (2026-10-21) are on the agenda; topic discovery has been "WIP" since 2019.

## 7. Terms

- **libp2p**: modular p2p library (transports, security, muxers, pubsub) used by the CL.
- **devp2p / RLPx**: the EL p2p stack with its own encryption and RLP framing.
- **multistream-select 1.0**: libp2p negotiation of the protocol for a connection or stream, by exchanging protocol strings; costs round trips per stream.
- **multiselect 2.0 / protocol-select**: never-finished successors to multistream-select with fewer round trips.
- **Noise XX**: Noise handshake pattern with mutual static-key transmission; used on TCP connections.
- **SecIO**: early libp2p secure channel, removed in 2020.
- **mplex / yamux**: stream multiplexers on top of TCP; mplex has no flow control; yamux has per-stream windows.
- **Qmux**: IETF draft to run the QUIC stream API over TCP.
- **gossipsub**: libp2p pubsub with a mesh of D peers per topic for full messages plus lazy IHAVE/IWANT gossip.
- **IHAVE / IWANT / GRAFT / PRUNE**: gossipsub control messages: advertise ids, request messages, join/leave a peer's mesh.
- **prune back-off**: time after a PRUNE during which a peer must not GRAFT again.
- **fanout**: peers used to publish on a topic one is not subscribed to.
- **flood publish**: v1.1 option to send own messages to all topic peers, not just mesh.
- **mcache / seen cache**: message cache for IWANT answers; set of seen message-ids for deduplication.
- **extended validators (ACCEPT/REJECT/IGNORE)**: application validation results that feed peer scoring.
- **peer scoring (v1.1)**: weighted per-topic counters (mesh deliveries, invalid messages, etc.) determining mesh membership and gossip acceptance.
- **IDONTWANT (v1.2)**: control message telling mesh peers not to send a message with a given id.
- **partial messages**: gossipsub extension where messages are referenced by a group id plus bitmap of parts.
- **StrictNoSign**: pubsub policy forbidding author, seqno, signature fields.
- **message-id**: gossipsub dedup key; on the CL a truncated SHA256 of decompressed content with domain.
- **fork digest**: 4-byte hash prefix separating networks and forks.
- **ENR**: EIP-778 signed node record (key/value, sequence number).
- **ENRForkID / `eth2` key**: fork digest plus next fork version/epoch in the ENR.
- **attnets / syncnets**: ENR and MetaData bitfields of subscribed attestation/sync-committee subnets.
- **subnet backbone / long-lived subnet**: persistent subscriptions that keep a subnet's mesh populated.
- **aggregator / selection proof**: validator chosen pseudo-randomly to publish an aggregate; proof of that selection.
- **req/resp**: CL request/response protocols over one libp2p stream per request.
- **response chunk / result byte**: unit of a req/resp response, starting with a status code.
- **ForkDigest context**: 4-byte prefix on v2 response chunks that selects the SSZ type.
- **snappy block vs frames**: snappy raw format vs streamable framed format with checksums.
- **varint**: protobuf variable-length unsigned integer (7 bits per byte).
- **TTFB**: time to first byte timeout (removed).
- **weak subjectivity / checkpoint sync / backfill**: starting from a trusted recent state and downloading older blocks backwards.
- **getBlobs**: Engine API call letting the CL fetch blobs from the EL mempool.
- **distributed blob publishing**: nodes that rebuild sidecars from the EL re-publish them.
- **BPO fork**: blob-parameter-only fork that changes blob limits and the fork digest mask.
- **PeerDAS / data columns / custody**: Fulu data availability sampling where nodes custody and gossip columns of erasure-coded blobs.
- **RowDAS (EIP-8371)**: proposal adding row topics so reconstruction is distributed.
- **RLNC**: random linear network coding, studied for block propagation.
- **ethp2p**: new Ethereum-specific networking effort led by Raul Kripalani (2025-2026), discussed on P2P calls.

## 8. Sources

### Specs and EIPs
- consensus-specs phase0 p2p-interface (master, 2026-11-17): `raw/.../spec-phase0-p2p-interface.md`, https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md . Current rules plus the "Design decision rationale" FAQ.
- consensus-specs v1.0.0 phase0 p2p-interface (genesis spec): `raw/.../spec-v1.0.0-phase0-p2p-interface.md`. Baseline values, "Why are we not using QUIC from the start?".
- Altair, Bellatrix, Capella, Deneb, Electra, Fulu, Gloas p2p-interface (master): `raw/.../spec-<fork>-p2p-interface.md`.
- libp2p gossipsub v1.1 / v1.2 specs (linked from the channel), https://github.com/libp2p/specs/tree/master/pubsub/gossipsub .

### Repositories, PRs and issues (saved in `raw/discord-cl-networking/`)
- PR #935 (2019), #1281, #1328: initial standardization and the one-stream/protocol-id debate.
- PR #1534 ENR subnet bitfield; #1606 ssz_snappy frames; #1624 fork version in topics; #1796 gossipsub v1.1.
- Issues #1531 hello, #1637 ping/subnets, #1700 pre-genesis, #1770 shared DHT, #1931 snappy-only, #1981 StrictNoSign, #2009 scoring params, #2059 discv5.1 status, #2116 BlocksByRange under WS sync.
- PR #2044 and #2089: message-id size history (with collision math).
- PR #1577 (2020) and #2690 (2021): rate-limit proposals; PR #3767 (2024) the adopted solution (`cs-prs-misc-...md`).
- PR #3312 attnets revamp (mainnet statistics); PR #3545 prefix follow-up.
- PR #3866 deprecate mplex (2024-2026 thread); PR #5330 QUIC primary; sigp/lighthouse #9365 mplex off.
- PR #3874 tcp6/quic6/udp6; PR #4045 gossip limits (`cs-prs-misc-...md`); PR #4558 partial messages.
- libp2p/specs #553 mplex deprecation; #548 IDONTWANT; #349 protocol-select.
- go-libp2p-pubsub #719 forward after ignore.
- ethereum/pm P2P networking call issues #2051-#2302 (2026 agendas): `raw/.../pm-p2p-networking-calls-2026.md`.

### Forum posts
- MarcoPolo, "Gossipsub's Partial Messages Extension and Cell Level dissemination", 2025-09-03, https://ethresear.ch/t/23017 (`raw/.../ethresearch-23017.md`).
- Giulio2002, "Reduced attestation format for gossiping attestations", 2024-03-31, https://ethresear.ch/t/19157.
- cskiraly et al., "RowDAS (EIP-8371): distributed blob reconstruction, measured", 2026-09-12, https://ethresear.ch/t/25897.
- blagoj, "Ethereum consensus layer validator anonymity using Dandelion and RLN - conclusion", 2022-05-22, https://ethresear.ch/t/12698.
- Feist, Herold, Simkin, Wagner, "Robust Distributed Arrays", 2025-05-13, https://ethresear.ch/t/22328 (arXiv 2504.13757).

### Call notes and HackMD
- Ben Edgington, networking call #4 (2020-03-25): `raw/.../hackmd_benjaminion_rkEn7C_88.md`. Ping design, aggregation, discovery speed-ups.
- Ben Edgington, networking call #6 (2020-09-09): `raw/.../hackmd_benjaminion_HJjKsILED.md`. StrictNoSign, message-id, discv5.1, yamux/multiselect.
- jgm, libp2p hooks proposal (2019-12): `raw/.../hackmd_jgm_SJGg_VLCS.md`.
- Menduist, "GossipSub for big messages" (choke, staggered sends, BBR): `raw/.../hackmdX1DoBHtYTtuGqYg0qK4zJw.md`.

### Discord
- `sources/discord/archive/networking.md` (main source), `libp2p.md`, `accessible-gossip.md`.
- Spot quotes from `allcoredevs/2024.md` (2024-09-19, 09-27, 12-16), `consensus-dev/2021.md`, `2023.md`, `2024.md`, `2025.md`, `2026.md`, `peerdas-testing.md` (2025-02-20, 03-07, 04-03), `data-availability-sampling.md` (2024-07-27), `discv5-focus.md` (2020-08).

## 9. Not verified

- **"Why not TLS over TCP" has no explicit Discord record.** The spec only explains why SecIO was dropped and why Noise is good; TLS 1.3 is presented as the QUIC prerequisite. Any stronger claim (e.g. "TLS rejected because of X.509 complexity") is not supported by these sources.
- **Altair message-id with topic.** nishant0 (2022-10-10) implies the topic is part of the message-id; the Altair p2p spec section was downloaded but not re-read for this note. Check `raw/.../spec-altair-p2p-interface.md` before quoting.
- **`seen_ttl` inconsistency in the current spec**: the parameter list says `SLOT_DURATION_MS * SLOTS_PER_EPOCH * 2` ms (2 epochs, in seconds) while the FAQ still says `SLOTS_PER_EPOCH * SLOT_DURATION_MS / 1000 / heartbeat_interval` (one epoch, in heartbeats, the old "550"). The PR that changed it was not identified.
- **Final #5330 wording**: PR body says TCP downgraded to SHOULD and mplex to MAY; the merged master text says QUIC and TCP both MUST and mplex MUST for TCP (after sukunrt's and arnetheduck's review suggestions). The spec text wins.
- **Fulu mainnet date** (early December 2025) is inferred from `#fusaka-upgrade` activity (2025-12-02..04) and the BPO digest discussion; not checked against an announcement.
- **PR #4183 and #4532** are known only from gh search titles/dates and Discord mentions; bodies not read.
- **blacktemplar scoring gist** could not be downloaded (raw URL returned 8 bytes); its content is known only from issue #2009.
- **Teku's 10% random outbound** is ajsutton's recollection ("I think").
- **Forkcast P2P call pages** (forkcast.org/calls/p2p/004..007) are JavaScript-rendered; only the ethereum/pm agendas were read, not summaries or decisions from those calls.
- **funnygiulio's "attestations are 90% of CL gossip traffic"** (2024) is a single-node measurement shown as a screenshot; not independently verified.
- **2023-08-17 devnet fork cause** ("We suspect it might be related to Lighthouse not supporting mplex") was a hypothesis at the time.

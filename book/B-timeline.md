# Appendix B. Fork and upgrade timeline

This appendix puts every dated event of the book on one time line. Table B.1 lists the network upgrades (forks) from
Frontier to the planned ones. Table B.2 lists the versions of the networking protocols on both layers. Table B.3 lists
the research papers, forum posts, specification branches, workshops and calls that the chapters cite as turning
points. Table B.4 follows the days from 2 to 18 November 2026, when two drafts for a post-quantum consensus layer
appeared.

How to read the tables:

- **Dates are ISO dates** (2026-11-12). Where two sources give two dates for one event, the table gives both and says
  so. Where the chapters and a research note disagree, the table follows the chapter, and the section "Date conflicts"
  at the end lists the case.
- **The book was last checked on 23 December 2026.** It was written on the state of November 2026. Later updates, to
  7, 22 and 23 December, added what happened since. An event on or before 2026-12-23 in these tables is a fact. A later
  date is a plan or a target. Such cells say "expected", "target" or "strawmap". Table B.1 marks them by status, and the
  list of dates ahead under it names them. Re-check them before you rely on them.
- **Status labels** are the labels of the preface: Mainnet, Scheduled, Specified, Devnet, Proposed, Idea, Abandoned.
- **Chapter numbers** point to the chapters that explain the item. "n" means that the date comes only from a research
  note in `sources/notes/` and no chapter repeats it.
- A "call" is a developer call (All Core Developers: ACDE for the execution layer, ACDC for the consensus layer, ACDT
  for testing). Several call records are machine-made summaries; the chapters say so where it matters.

## B.1 Forks

Table B.1 - Network upgrades, 2015 to the strawmap (status on 2026-11-18; rows Glamsterdam to L* on
2026-12-23)

Pre-Merge forks have one name (execution layer). Their dates are the UTC dates of the activation blocks in the fork data
of forkcast (`src/data/generated/networks.json`, mainnet); the block numbers are those of the fork-ID test tables of
EIP-2124 and EIP-6122. Post-Merge forks have two
names, one per layer, and a nickname. The nickname of a pre-Merge fork is its only name.

| Fork | CL name / EL name | Nickname | Mainnet date or expected period | What it changed for the network | Status | Ch. |
|---|---|---|---|---|---|---|
| Frontier | - / Frontier | - | 2015-07-30 | devp2p starts: RLPx v4 handshake, discv4, `eth` (eth/60-61), bootnodes | Mainnet | 1, 8, 9, 10 |
| Homestead | - / Homestead | - | 2016-03-14 (block 1,150,000) | EIP-8 (created 2015-12-18) makes RLPx and discv4 ignore extra list elements: forward compatibility | Mainnet | 8, 9 |
| Tangerine Whistle, Spurious Dragon | - / same | - | 2016-10-18 and 2016-11-22 (blocks 2,463,000 and 2,675,000) | Fork-ID checkpoints only (EIP-2124 test table); no networking change recorded in the book | Mainnet | 8 |
| Byzantium | - / Byzantium | - | 2017-10-16 (block 4,370,000) | Fork-ID checkpoint only | Mainnet | 8 |
| Constantinople and Petersburg | - / same | - | 2019-02-28 (block 7,280,000, one block for both) | Fork-ID checkpoint only | Mainnet | 8 |
| Istanbul | - / Istanbul | - | 2019-12-08 (block 9,069,000) | Fork-ID checkpoint only | Mainnet | 8 |
| Muir Glacier | - / Muir Glacier | - | 2020-01-02 (block 9,200,000) | Fork-ID checkpoint only | Mainnet | 8 |
| Berlin | - / Berlin | - | 2021-04-15 (block 12,244,000) | Typed transactions (EIP-2718) and their gossip (EIP-2976) with no `eth` version bump | Mainnet | 10 |
| London | - / London | - | 2021-08-05 (block 12,965,000) | EIP-1559 type-2 transactions travel in the typed envelope | Mainnet | 10 |
| Arrow Glacier, Gray Glacier | - / same | - | 2021-12-09 and 2022-06-30 (blocks 13,773,000 and 15,050,000) | Fork-ID checkpoints only (EIP-6122 test table) | Mainnet | 8 |
| Phase 0 (beacon chain genesis) | Phase 0 / - (consensus layer only) | - | 2020-12-01 | The consensus-layer network starts: libp2p, gossipsub v1.1, discv5, Noise XX over TCP, 64 attestation subnets | Mainnet | 1, 14, 17-21 |
| Altair | Altair / - | - | 2021-10-27 (epoch 74240) | Sync-committee topics, light-client protocol, topic in the gossip message ID, req/resp v2 with context bytes, `syncnets` | Mainnet | 18, 19, 22 |
| Bellatrix and Paris (the Merge) | Bellatrix / Paris | The Merge | 2022-09-15 (Bellatrix was active on the CL from 2022-09-06) | Blocks move to the consensus-layer network; Engine API; `NewBlock` messages deprecated on devp2p; gossip and RPC limit 1 MiB to 10 MiB | Mainnet | 1, 10, 13 |
| Capella and Shanghai | Capella / Shanghai | Shapella | 2023-04-12 | `bls_to_execution_change` topic; Engine API V2 and payload-body requests | Mainnet | 13, 18 |
| Deneb and Cancun | Deneb / Cancun | Dencun | 2024-03-13 | Blobs (EIP-4844) as sidecars on 6 subnets, announce-only blob transactions on devp2p, target 3 and maximum 6 blobs | Mainnet | 1, 11, 23 |
| Electra and Prague | Electra / Prague | Pectra | 2025-05-07 | `SingleAttestation`, single-committee aggregates (EIP-7549), 9 blob subnets, blobs 6 and 9; clients may support eth/69 | Mainnet | 1, 16, 21 |
| Fulu and Osaka | Fulu / Osaka | Fusaka | 2025-12-03 (21:49:11 UTC) | PeerDAS: blob data in 128 columns with sampling, `cgc` and `nfd` ENR entries, 10 MiB block limit; eth/69 required | Mainnet | 1, 16, 23 |
| BPO1 (blob-parameter-only fork) | - (a parameter step of Fulu) | - | 2025-12-09 (epoch 412,672) | Blobs: target 10, maximum 15; gossip topic digests change | Mainnet | 23 |
| BPO2 | - (a parameter step of Fulu) | - | 2026-01-07 (epoch 419,072) | Blobs: target 14, maximum 21 | Mainnet | 23 |
| No attester slashings (soft fork) | - (a rule added to Fulu) | - | 2027-01-07 06:27:35 UTC (epoch 501,248); Sepolia 06:32:00 (epoch 373,880), Hoodi 06:30:48 (epoch 148,672) | A block with an attester slashing is invalid until Izar (EIP-8560) | Scheduled | 15, 41 |
| Glamsterdam | Gloas / Amsterdam | Glamsterdam | mainnet 2027-01-26 14:40:23 UTC (epoch 505,600), in the released specification since v1.7.0 of 2026-12-17; live on Sepolia since 2026-10-06 and on Hoodi since 2026-12-15 19:12:24 UTC (epoch 143,616) | Builders become a protocol role (ePBS, EIP-7732), new slot deadlines (25, 50, 50 and 75 %), block access lists (EIP-7928), cell-based blob pool (eth/72), gas limit 200,000,000 | Scheduled | 1, 13, 16, 23 |
| Hegotá | Heze / Bogotá | Hegotá | no date; a PQAI community call of 2026-12-15 said "Q1 2027"; specification freeze aimed at ACDE #252 (2026-12-29) | Scheduled for inclusion: frame transactions (EIP-8141), the registration of post-quantum keys (EIP-8483, fee zero), EIP-8015, 8365, 7851, 8151, 8163 and 4758; FOCIL (EIP-7805) declined (ACDC #193), as were fast payload broadcast (EIP-8411) and quick slots (EIP-8198) | Scheduled; no date | 16, 25, 39, 41, 43 |
| Izar ("I*" until 2026-12-10) | Izar / - | Izar | no agreed date; the authors of PQ Orbit showed about Q1 2027, a participant of ACDC #194 did not see it before 2027-04-20 | PQ Orbit (EIP-8558): a core of 7,168 and an orbit of 1,024 validators vote, with leanXMSS signatures (EIP-8530) and no aggregation; sync committees removed (EIP-8390); maximum balance 8,192 ETH (EIP-8561). A small fork about 1,000 epochs before it stops registrations | Scheduled for inclusion (PQ Orbit, 2026-12-22); no date | 25, 31, 41 |
| J* | placeholder | - | no date; early 2028 on the strawmap of 2026-12-14 | Strawmap: decoupled consensus, FOCIL, fast payload broadcast. The plan of the EF's post-quantum team: whatever needs leanVM (votes of all validators, leanDA sampling, aggregation of account signatures). A chat remark on ACDC #194: "J* headliner: leanVM and remove orbit" (aggregation, every validator votes each epoch) | Idea | 16, 25, 31, 40 |
| K* | placeholder (strawmap) | - | late 2028 on the strawmap | Quick slots; mandatory 1-of-1 execution proofs; payload sampling | Proposed | 16, 25 |
| L* | placeholder (strawmap) | - | mid 2029 on the strawmap | "1-round finality", "slot duration decreases" from here on, real-time proofs of the consensus layer, "p2p unification" of the two networks | Idea | 1, 13, 25, 32 |

Notes to Table B.1:

- The names J* to L* are placeholders of the strawmap, a draft roadmap that members of the Ethereum Foundation update a
  few times per year. It is a discussion tool, not a commitment (Chapter 1). The plan on
  pq.ethereum.org/plan (review draft of 2026-12-23) names Q1 2027 for Hegotá and "Q1/Q2 2027" for Izar, with the date
  open. The strawmap of 2026-12-14 has mid 2027 for Hegotá and late 2027 for I*. Neither is a schedule (Chapter 25,
  Section 25.10.2).
- The tooling site forkcast showed a projected activation 2026-12-02 for Glamsterdam when the book was first researched,
  2027-01-27 in its data of 2026-12-02, and 2027-01-26 since its commit `46682e5` of 2026-12-04. Projections are not
  fork dates.
- Glamsterdam on the Hoodi test network was postponed indefinitely at ACDE #248 (2026-10-22). ACDC #192 (2026-11-26)
  decided that it goes to Hoodi without protocol changes. The fork happened on 2026-12-15.
- The mainnet date of 2027-01-26 was pencilled in on ACDE #250 (2026-12-03), to be locked after the Hoodi fork. It is in
  consensus-specs v1.7.0 of 2026-12-17.
- Dates ahead on 2026-12-23: ACDE #252 on 2026-12-29; the last of the three leanXMSS audits starts on 2027-01-04; PQ-CL
  Breakout #12 on 2027-01-05; ACDC on 2027-01-07; Glamsterdam on mainnet on 2027-01-26.

## B.2 Protocol versions

Table B.2 - Versions of the networking protocols (status on 2026-11-18; rows `eth/73` to `eth/76`, Waggle and SEACAST
on 2026-11-27; rows Pollinate and `MetaData` v4 on 2026-12-07; rows `webtx`, QUIC, Waggle, WOOF, TopDisc and Izar on
2026-12-23)

Dates are the year or the day of the specification or of the first deployment, as the sources give them. A protocol
version is not tied to a fork: no version of `eth` activates at a fork (Chapter 10).

| Protocol and version | Date | What changed | EIP | Status | Ch. |
|---|---|---|---|---|---|
| **Execution layer: RLPx and the `p2p` capability** | | | | | |
| RLPx, version 4 | 2015-07 (Frontier) | ECIES handshake on secp256k1, AES-CTR frames, keccak MAC; cryptography unchanged since | - | Mainnet | 9 |
| RLPx handshake encoding of EIP-8 | EIP created 2015-12-18 | `auth` and `ack` become RLP lists with a length prefix; extra elements are ignored | 8 | Mainnet | 9 |
| RLPx "v5" handshake (chunked packets, new key derivation) | 2015 | A redesign discussed beside EIP-8; it stalled | - | Proposed (stalled) | 9 |
| `p2p` version 5 (called RLPx v5) | EIP created 2017-09-07 | Snappy compression of every payload after `Hello` when both sides announce version 5 | 706 | Mainnet | 3, 9 |
| QUIC transport for devp2p: `webtx/1` over WebTransport | draft opened 2026-07-23 (devp2p PR #276) as a QUIC transport for RLPx; merged 2026-12-08 as `webtx/1` | Browsers submit transactions over WebTransport; no EIP | - | Specified | 9, 32 |
| QUIC transport between devp2p nodes | pull request #340 to `network-specs`, opened 2026-12-15 | QUIC between nodes, the node record exchanged in the TLS handshake | - | Proposed (open pull request) | 9, 32 |
| Signature-free post-quantum RLPx handshake | 2026-03-17 (ethresear.ch) | A KEM-based handshake without signatures | - | Proposed | 38 |
| **Execution layer: discovery** | | | | | |
| discv4 | 2015 (Chapter 8); the discv4 text itself says "launch in 2016" | UDP Kademlia; every packet signed with ECDSA | 8 | Mainnet | 8 |
| discv4 ENR extension (`ENRRequest`, `ENRResponse`) | EIP created 2018-02-02; shipped 2019-10 | Adds `enr-seq` to `Ping`, signed records | 868 | Mainnet | 8 |
| Ethereum Node Records | EIP created 2017-11-23; Mainnet 2019 | Signed, versioned key/value record, at most 300 B | 778 | Mainnet | 8 |
| Fork ID in the `eth` ENR entry | EIP 2019-05 | CRC32 of genesis and past forks plus next fork | 2124 | Mainnet | 8, 10 |
| Fork ID with timestamps | EIP created 2022-12-13, after the Merge | Forks scheduled by timestamp are appended | 6122 | Mainnet | 8 |
| DNS node lists | EIP created 2018-09-26; geth and Besu 2019-2020 | Signed tree of records in DNS | 1459 | Mainnet (EIP Stagnant) | 4, 8 |
| discv5 v5.0 | designed 2017-2020 | `tag` and `magic` packet format; type-confusion bug found 2019-12 | - | Abandoned (replaced by v5.1) | 8 |
| discv5 v5.1 | merged 2020-10-07 | Masked header, `WHOAREYOU` handshake, AES-GCM; incompatible with v5.0 | - | Mainnet (CL since 2020-12-01; geth default since 2024-08; Reth default since 2026-04) | 8, 18 |
| discv5 v5.2 (unmerged branch) | 2023 | Topic advertisement removed from the draft | - | Proposed (not merged) | 8 |
| TopDisc topic discovery | merged 2026-06-15 (devp2p PR #270); the rewrite of pull request #338 is open, last changed 2026-12-15 | Advertisers, registrars and searchers for a service topic | - | Specified (not deployed) | 8, 46 |
| **Execution layer: `eth`** | | | | | |
| eth/60, eth/61 | 2015 | Download hashes, then blocks (`GetBlockHashes`, `GetBlocks`) | - | Abandoned | 10 |
| eth/62 | 2015 | `GetBlockHeaders`, `GetBlockBodies` pairs: headers first | - | Mainnet (messages live on) | 10 |
| eth/63 | 2016 | `GetNodeData`, `GetReceipts`; fast sync | - | Mainnet (receipts live on) | 10, 12 |
| eth/64 | 2019-11 | Fork ID in `Status` | 2364 | Mainnet | 10 |
| eth/65 | 2020-01 | Announce and fetch transactions | 2464 | Mainnet | 10, 11 |
| eth/65 with typed transactions | 2021 (Berlin) | Typed transactions over gossip; no version bump | 2976 | Mainnet | 10 |
| eth/66 | 2021-04 | Request IDs | 2481 | Mainnet | 10 |
| eth/67 | spec 2022-03 | `GetNodeData` removed | 4938 | Mainnet | 10 |
| eth/67 with the Merge | 2022-09-15 | `NewBlock` and `NewBlockHashes` deprecated; devp2p PR #280 (2026-08-27) says peers still sending them should be disconnected | 3675 | Mainnet | 10, 13 |
| eth/68 | EIP created 2022-10-18; geth implementation merged 2022-10-31 (go-ethereum PR #25980) | Types and sizes in announcements | 5793 | Mainnet until 2026; geth dropped it on 2026-02-28 | 10, 11 |
| eth/69 | devp2p merge 2025-05-12 | History range, no `td`, no bloom; MAY in Pectra (2025-05-07), required in Fusaka (2025-12-03) | 7642 | Mainnet | 10, 12 |
| eth/70 | devp2p merge 2026-03-30; live in Geth v1.17.3 on 2026-05-11 | Paginated receipts | 7975 | Mainnet since 2026-05-11; EIP in Last Call (deadline 2026-11-01) | 10, 12 |
| eth/71 | devp2p merge 2026-06-04 | Block access lists | 8159 | Specified; whether mainnet peers negotiate it is not confirmed | 10, 12 |
| eth/72 | EIP created 2025-10-29; devp2p merge 2026-07-02 | Cell masks, `GetCells` and `Cells`: sparse blob pool | 8070 | Specified; whether mainnet peers negotiate it is not confirmed; used on the Glamsterdam devnets | 10, 11, 23 |
| eth/73 | EIP-8408 created 2026-09-01, merged as Draft 2026-10-21. Until mid-November 2026 three drafts claimed the name: EIP-8408, EIP-8437 (pull request opened 2026-10-05) and EIP-8479 (created 2026-10-26, pull request #12604 opened 2026-11-01) | Indexed cell masks in `GetCells` and `Cells` (EIP-8408); since 2026-11-23 the base of `eth/74` to `eth/76` | 8408 | Specified | 10, 11, 23, 40 |
| eth/74 | Pull request #12551 opened 2026-10-20 as EIP-8498; assigned the number 8512 and merged as Draft on 2026-11-23 (front matter: created 2026-11-22) | `GetDependencyProofs` (`0x16`), `DependencyProofs` (`0x17`) for the block-level proof of EIP-8288; extends `eth/73` | 8512 | Specified | 10, 39 |
| eth/75 | Pull request #12423 opened 2026-10-05 as an `eth/73` draft; moved to `eth/75` and merged as Draft on 2026-11-23 | Proof wrappers of EIP-8288: `NewProofWrapperHashes`, `GetProofWrappers`, `ProofWrappers`, `GetProofWrapperManifests`, `ProofWrapperManifests` (`0x18`-`0x1c`); version and IDs "provisional". The open pull request #12784 (opened 2026-12-01) would make it an aggregate-only transport | 8437 | Specified | 10, 39, 40, 43 |
| eth/76 | Introduced in the open pull request #12604 of EIP-8479 on 2026-11-23; EIP-8518 (pull request #12713, opened 2026-11-24) also used the name and was closed unmerged on 2026-11-30 | Post-quantum blob transactions and Merkle-authenticated cells; inherits `eth/73` to `eth/75`; "provisional" | 8479 | Proposed (open pull request) | 10, 40, 43 |
| `eth/74` to `eth/76` as text for `eth.md` | `network-specs` pull requests #322 to #324, opened 2026-11-26, open | The three versions written into the specification, stacked | - | Proposed (open pull requests) | 10 |
| `snap/3` | `network-specs` pull request #341, open in December 2026 | A draft of the next `snap` version | - | Proposed (open pull request) | 12 |
| **Execution layer: `snap` and others** | | | | | |
| snap/1 | specified 2020-11; Geth default 2021-03-03 | State served as account and storage ranges with proofs | - | Mainnet | 10, 12 |
| snap/2 | Geth sync merged 2026-06-11 (note); devp2p text merged 2026-07-01 | Trie healing replaced by applying block access lists | 8189 | Specified; a Glamsterdam networking EIP | 10, 12 |
| Whisper (`shh`) | specification 2017-05-05; removed from Geth 2020-09-08 | Message protocol beside `eth` | 627 | Abandoned | 10 |
| **Consensus layer: gossip and discovery** | | | | | |
| Gossipsub v1.0 | spec revision r2 2020-03-12 | Mesh and gossip, no scoring; used by lean devnet-0 in 2025 | - | Mainnet history; Devnet (lean) | 19, 30 |
| Gossipsub v1.1 (`/meshsub/1.1.0`) | paper 2020-07-06; mainnet from 2020-12-01 | Peer scoring, flood publishing, prune backoff | - | Mainnet | 19, 20 |
| Gossipsub v1.2 (`/meshsub/1.2.0`) | libp2p PR #548 merged 2024-05-15; spec r2 2026-08-30 | `IDONTWANT` for large messages | - | Mainnet since late 2024 (all five CL stacks); not mandated by a fork | 19, 20 |
| Gossipsub v1.3 (`/meshsub/1.3.0`) | libp2p PR #684 merged 2025-08-15 | One-time `ControlExtensions` message so features ship alone | - | Specified | 20 |
| Partial messages extension | PR #685 opened 2025-06-25, merged 2026-02-26 | Exchange only the missing parts (cells of a column) | - | Specified; Lighthouse on by default on mainnet in October 2026 (call summary) | 20, 23 |
| SPREAD extension | merged 2026-10-09 (libp2p PR #726) | Sender-anonymous dissemination | - | Specified (experimental) | 20, 24 |
| Gossipsub v2.0 lazy mesh (`IANNOUNCE`, `INEED`) | draft since 2024-12-14 | Announce first on some mesh links | - | Proposed | 20 |
| Waggle (`/waggle/1.0`) | libp2p PR #732 opened 2026-08-05, still open; a specification merged into `network-specs` on 2026-12-11 (`broadcast/waggle.md`, "experimental") | A pubsub beside gossipsub for objects made of pieces: one stream per topic, `TopicSubscription` and `ObjectPieces` | - | Specified (experimental); not on mainnet | 20, 34 |
| SEACAST (libp2p stream `/seacast/2.0.0` and other bindings) | specification repository from 2026-10-05; named SEACAST 2026-10-21; release v0.13.0 on 2026-12-27 | Push a little, ask for the rest; coded chunks; holdings bitmaps; one protocol for payloads, columns and rows | - | Proposed | 35 |
| WOOF (EIP-8529) | ethereum/EIPs pull request #12792 opened 2026-12-02, numbered EIP-8529 on 2026-12-03, last commit `2d8a596` on 2026-12-11; `network-specs` pull request #343 opened 2026-12-22 | Aggregate proofs in pieces on a Waggle topic; only the aggregator pushes and the other nodes announce and pull. It serves a design with aggregation, so PQ Orbit does not need it | 8529 | Proposed (open pull requests) | 34, 36, 37, 43 |
| Chunks of the beacon block (EIP-8554, EIP-8577) | ethereum/EIPs pull requests #12890, opened 2026-12-10, and #13020, opened 2026-12-23; last commits `9b87332` and `ff0ad06` on 2026-12-26 | The block body in verifiable chunks of 16 KiB, on the gossipsub topic `beacon_block` (EIP-8554) or with bitmaps, preferably over Waggle (EIP-8577); optional for Izar | 8554, 8577 | Proposed (open pull requests) | 36, 37, 43 |
| Pollinate | specification on the `woof` branch of go-waggle (commit `18c45951`, 2026-12-02) | An announce-and-request design on Waggle; simulated with 100 and 200 nodes on 2026-12-04 | - | Proposed | 34, 36, 37, 43 |
| discv5 on the consensus layer | 2020-12-01 | The same v5.1 as the execution layer; ENR keys `attnets`, `syncnets` (Altair, 2021-10-27), `cgc` (Fulu) | 778 | Mainnet | 18 |
| ENR entries `quic`, `quic6` | merged 2024-12-02 (consensus-specs PR #3644) | Advertise the QUIC port | - | Mainnet | 17, 18 |
| BPO-aware fork digest and `nfd` ENR entry | merged 2025-06-11 (PR #4354) | Digest masked by the blob schedule | - | Mainnet since Fulu | 18, 23 |
| **Consensus layer: transports and request/response** | | | | | |
| TCP, Noise XX, mplex (MUST) and yamux (MAY) | 2020-12-01 | Baseline stack of the beacon chain | - | Mainnet | 17 |
| Req/resp v1; v2 with context bytes | 2020-12-01; Altair 2021-10-27 | Context bytes carry the 4-byte fork digest | - | Mainnet | 22 |
| `Status` v2, `MetaData` v3 | Fulu, 2025-12-03 | Custody group count and earliest available slot | - | Mainnet | 18, 22 |
| `MetaData` v4 without `syncnets` | `pq` branch commit `36dccb5`, 2026-12-03; in the Izar specification since 2026-12-16 (PR #6014) | `syncnets` removed from `MetaData` and the ENR; `GetMetaData` v4 | 8390 | Specified (Izar); not on mainnet | 18, 22, 43 |
| Izar gossip: one attestation subnet, no aggregate topic | EIP-8558 added to the Izar specification 2026-12-22 (PR #6044) | Every node subscribes to `beacon_attestation_0` and receives whole signatures | 8558 | Scheduled; no date | 28, 31 |
| `MAX_PAYLOAD_SIZE` | merged 2025-01-09 (PR #4045) | One limit for gossip and req/resp | - | Mainnet | 19, 22 |
| mplex deprecated in libp2p specs | PR #661 opened 2025-02-25, merged 2025-11-18 | The consensus specification still lists mplex as MUST for TCP | - | Specified (deprecation); removal from the CL spec is Proposed | 17 |
| QUIC mandated as primary transport | PR #5330 opened 2026-06-03, merged 2026-07-06; on P2P call #13 (2026-12-16): mandatory from Glamsterdam, end of TCP with Noise and of mplex planned for the fork after it | QUIC MUST and preferred; TCP kept as required fallback | - | Specified (specification text); client adoption differs | 6, 17, 32 |
| Hybrid X25519MLKEM768 in TLS 1.3 on QUIC | go-libp2p default; rust-libp2p PR #6568 opened 2026-07-27, merged 2026-07-31 | Hybrid key exchange when both sides support it; "about 80 %" of CL peers was an oral estimate of 2026-11-12; one node measured 96 % of its inbound and 76 % of its outbound QUIC connections (2026-12-09) | - | Mainnet for peers that both offer it | 17, 38 |
| Hybrid Noise handshake for libp2p | issue #723 2026-06; draft PR #727 2026-07 | New negotiated handshake with ML-KEM-768 mixed into the Noise chain | - | Proposed | 17, 38 |
| ML-DSA peer identities for libp2p | PR #710, 2026-04 | New key type for peer IDs | - | Proposed | 38 |
| Lean network (`lstar`): QUIC only, `/meshsub/1.2.0` | spec of 2026-09-02 | No TCP, no discv5, static peer lists in devnets | - | Devnet | 30 |
| ethp2p: ALPN `ethp2p_0p` or `ethp2p_0d`, secp256k1 identities | rewritten 2026-12-07 (PR #30); before, ALPN `ethp2p_0` | Own QUIC transport and broadcast stack, shares a connection with libp2p | - | Devnet (optional adapters in lean clients, July 2026) | 32, 33 |

## B.3 Research and specification events

Table B.3 - Papers, posts, drafts, branches, workshops and calls that the chapters cite as turning points

The list is selected, not complete. "Created" and "opened" describe a document or a pull request, not a decision.
The status of each mechanism is in Table B.1, Table B.2 and in the chapter named in the last column.

| Date | Event | Why it matters | Ch. |
|---|---|---|---|
| 1987 (report 1989) | Demers et al., epidemic algorithms for replicated databases | Origin of the push, pull and rumour-mongering analysis that gossip builds on | 5 |
| 2002 | Maymounkov and Mazieres, Kademlia | The XOR-metric overlay behind discv4 and discv5 | 4 |
| 2007 | Plumtree and HyParView papers | Tree-plus-gossip broadcast; ideas of the `episub` draft | 5, 19 |
| 2014-07-11 | Buterin, "Toward a 12-second Block Time" | Origin of the 12 s figure for the slot | 16 |
| 2015 | Heilman et al., eclipse attacks on Bitcoin (USENIX Security) | First model of eclipse attacks on a peer-to-peer cryptocurrency | 4 |
| 2015 | SPHINCS paper (Bernstein and eight co-authors, EUROCRYPT 2015; ePrint 2014/795) | The first practical stateless hash-based signature: a few-time key under each leaf and a hypertree; 41,000-byte signatures | 26 |
| 2017 | Casper FFG paper (arXiv 1710.09437) | The finality gadget that runs on top of the beacon chain | 7, 15 |
| 2018-01-09 | Marcus, Heilman and Goldberg disclose eclipse attacks on geth | First attack paper on Ethereum's discovery | 4, 8, 24 |
| 2018-02-14 | Geth v1.8.0 ships the first countermeasures (inbound cap, 17 buckets, /24 limits) | The repair of the 2018 paper | 4, 8 |
| 2018-05 | RFC 8391, "XMSS: eXtended Merkle Signature Scheme" (IRTF, Informational) | The reference description of the stateful scheme that leanXMSS generalises | 26 |
| 2018-06-28 | `episub` draft (Plumtree and HyParView ideas for libp2p) | An early alternative to the gossipsub mesh | 5, 19 |
| 2019 | SPHINCS+ paper (CCS 2019; ePrint 2019/1086) | FORS replaces HORST; tweakable hashes; the design that became SLH-DSA | 26 |
| 2019-04 | RFC 8554, "Leighton-Micali Hash-Based Signatures" (IRTF, Informational) | LMS and HSS, the second stateful family | 26 |
| 2019-08-05 | "Ethereum 2.0 Networking Specification" merged (consensus-specs PR #1328) | The consensus-layer network gets one written specification | 17, 18, 22 |
| 2019-08-27 | Henningsen et al., "Eclipsing Ethereum Peers with False Friends" (arXiv 1908.10141) | Second eclipse paper; fixes in geth v1.9.0, released 2019-07-10, before the arXiv posting | 4, 8, 24 |
| 2019-09 | Nakamura analyses the bouncing attack; spec fix merged 2019-11-07 (PR #1465) | First repair of Gasper's fork choice | 15 |
| 2019-12-18 | `attnets` ENR bitfield merged (PR #1534) | Subnet discovery through the node record | 18 |
| 2020-03-06 | "Combining GHOST and Casper" (Gasper paper, arXiv 2003.03052) | The protocol that the beacon chain runs | 1, 14, 15 |
| 2020-07-06 | Vyzovitis et al., gossipsub v1.1 evaluation (arXiv 2007.02754) | The attack-resilience argument for gossipsub scoring | 19, 20 |
| 2020-09-10 | Neu, Tas and Tse, ebb-and-flow protocols (arXiv 2009.04987) | Proves the availability-finality dilemma; balancing attack explained on 2020-10-06 | 7, 15 |
| 2020-10 | NIST SP 800-208 approves LMS, HSS, XMSS and XMSS^MT | Stateful hash-based signatures become a standard, with strict rules for keeping the state | 26 |
| 2021-02 and 2021-10-19 | Ex-ante re-org attacks; "Three Attacks on Proof-of-Stake Ethereum" | Show that Gasper's fork choice can be manipulated cheaply | 15 |
| 2021-11-23 | Proposer boost (70 %) merged (consensus-specs PR #2730); proposed on 2021-10-28 (ethresear.ch 11127) | Repair of the balancing and ex-ante attacks | 15 |
| 2022-01-24 | "Balancing Attack: LMD Edition" and the avalanche attack | Equivocating votes as a weapon; led to equivocation discounting | 15 |
| 2022-03-08 | Equivocating validators removed from the fork choice (PR #2845) | Slashing evidence must spread fast | 15 |
| 2022-05-16 and 2022-05-20 | Proposer boost lowered from 70 % to 33 % (PR #2888), then set to 40 % (PR #2895) | The boost cut both ways | 15 |
| 2022-06-10 | SPHINCS+ version 3.1 | The version that FIPS 205 is based on | 26 |
| 2022-09-07 | Goldfish paper (D'Amato, Neu, Tas, Tse) | The "heartbeat" protocol that decoupled consensus reuses | 14, 15, 31 |
| 2022-12-02 | Monnot, "Timing games in Proof-of-Stake" | Starts the study of proposers that delay blocks on purpose | 16 |
| 2023-03-15 | Fork-choice upgrade (PR #3290): unrealized justification | Closes the gap between FFG and the fork choice | 15 |
| 2023-05-15 | "Time is Money: Strategic Timing Games in PoS Protocols" (arXiv 2305.09032) | Puts a price on one second of delay | 16 |
| 2023-09-04 | Ryan, "PeerDAS" post (ethresear.ch 16541) | The sampling design that became Fusaka | 23 |
| 2023-10-23 | D'Amato and Dietrichs, SubnetDAS (ethresear.ch 17169) | The competing sampling design | 23 |
| 2023-12-05 | Schwarz-Schilling and Neuder, "Timing Games: Implications and Possible Mitigations" (ethresear.ch 17612) | The options against timing games | 16 |
| 2023-12-27 | Buterin, "Sticking to 8192 signatures per slot post-SSF" (ethresear.ch 17989) | The signature cap that post-quantum designs must now meet | 15 |
| 2023-12-28 | "From 4844 to Danksharding" (ethresear.ch 18046) | The staged path to data availability sampling | 23, 42 |
| 2024-01-12 | EIP-7594 (PeerDAS) created; spec PR #3574 merged 2024-04-04 (note) | The specification of sampling | 23 |
| 2024-02-20 | Codex: Kademlia DHTs scale badly for sampling (ethresear.ch 18732) | Why PeerDAS uses subnets and not a DHT | 23 |
| 2024-05-01 | Fast Confirmation Rule paper (arXiv 2405.00549) | Confirms blocks before finality; merged into the specs 2026-04-16 (PR #4747) | 15 |
| 2024-05-11 | FullDAS post (ethresear.ch 19529) | A 2D sampling design with topic routing | 23 |
| 2024-06-28 | EIP-7732 (ePBS) created | The specification behind Gloas | 16, 23 |
| 2024-07-05 | ProbeLab: 98 % of blocks arrive before 4 s (ethresear.ch 19982) | The measurement that anchors the attestation deadline | 16 |
| 2024-08-13 | NIST FIPS 205 (SLH-DSA) published and effective; draft on 2023-08-24 | The stateless hash-based standard: 7,856-byte signatures for the smallest set, at most 2^64 signatures per key | 25, 26, 39 |
| 2024-09 | "Deanonymizing Ethereum Validators" (arXiv 2409.04366; measurement May 2024) | Attestation subnets leak the validator's IP address | 4, 18, 24 |
| 2024-10-05 | EIP-7782 "Reduce Block Latency" (6 s slots) created | First formal slot-shortening proposal | 16 |
| 2024-11 (Devcon) | Drake proposes the "beam chain" | Start of lean consensus | 25, 29 |
| 2024-11-01 | EIP-7805 (FOCIL) created | Inclusion lists; the Hegotá consensus headliner until its champions withdrew it on ACDE #250 (2026-12-03) | 16, 43 |
| 2024-11-04 | "3-Slot-Finality" post (ethresear.ch 20927) | The finality design that 3SF-mini simplifies | 15, 29 |
| 2025-01-14 | ePrint 2025/055, hash-based multi-signatures (Drake, Khovratovich, Kudinov, Wagner) | The signature scheme behind leanSig | 2, 26 |
| 2025-01-23 | ProbeLab: gossip diameter of Ethereum is 7 hops (ethresear.ch 21561) | A measured input for latency estimates | 16, 19 |
| 2025-04-22 | PSE blog, "Towards a Quantum-Safe P2P for Ethereum" | First survey of post-quantum peer-to-peer | 9, 25, 38 |
| 2025-05 | Gidney: RSA-2048 with fewer than 1 million noisy qubits (arXiv 2505.15917) | A drop in resource estimates | 25 |
| 2025-05-01 | History-expiry decision: clients may drop pre-Merge history | Basis of eth/69 | 12 |
| 2025-05-07 | "Lattice-based signature aggregation" (ethresear.ch 22282) | First number for aggregating post-quantum signatures by proof | 21, 26, 27 |
| 2025-06-20 | ProbeLab: IDONTWANT adoption (crawl of 2025-05-27) and its effect on duplicates (ethresear.ch 22652) | Mean duplicate blocks fall from 3 to 2 | 20 |
| 2025-07-18 | First PQ interop breakout | Start of the lean devnet work | 30 |
| 2025-07-31 | EF blog "lean Ethereum" | The beam chain is renamed lean consensus | 25, 29 |
| 2025-08-01 | Buterin, "LMD GHOST with ~256 validators and a fast-following finality gadget" (ethresear.ch 22856) | Origin of the heartbeat idea and of decoupling | 29, 31 |
| 2025-08 | Minimmit paper (arXiv 2508.10862) | A finality protocol with a larger fault margin, cited in the threshold discussion | 31 |
| 2025-10-04 | Lean Week Cambridge: "P2P Performance" session | First public plan from libp2p towards an Ethereum-specific stack (AI-made summaries) | 32 |
| 2025-10-06 | pq-devnet-0 completed (Ream, Zeam, Qlean) | First lean interop network; no post-quantum signatures yet | 29, 30 |
| 2025-10-29 | EIP-8070 (sparse blob pool, eth/72) created | The cell-based blob pool | 10, 23 |
| 2025-12-03 | Fusaka mainnet | PeerDAS goes live | 23 |
| 2026-01 | Strawmap originates at an EF workshop | The multi-fork roadmap that defines I* to L* | 1, 25 |
| 2026-01-20 | pq-devnet-1 completed | First real leanSig signatures, concatenated | 29, 30 |
| 2026-01-23 | Shi et al., eclipse attacks on Ethereum (arXiv 2601.16560, WWW 2026) | Attack through the DNS list crawler | 4, 8, 24 |
| 2026-01-29 | EIP-8141 (frame transactions) created | The vehicle for post-quantum accounts | 39 |
| 2026-02-04 | First PQTS (post-quantum transaction signatures) call | Start of the call series on user signatures | 39 |
| 2026-02-18 | ePrint 2026/306, attacks on Poseidon2 | Pushes the signature hash to Poseidon1, later to Keccak-256 | 26 |
| 2026-02-27 | pq-devnet-2 completed (24 h of continuous finality, call #28 on 2026-02-25) | First proof-based aggregation | 29, 30 |
| 2026-03-10 | "Snap v2: Replacing Trie Healing with BALs" (ethresear.ch 24333) | The idea behind snap/2 | 12 |
| 2026-03-17 | EIP-8198 (quick slots) created; Tectonic Labs post on a signature-free RLPx handshake | Starts the 10 s slot debate; first post-quantum RLPx design | 16, 38 |
| 2026-03-26 | pq-devnet-3 completed (separate aggregators, 5 intervals of 800 ms) | The network layout that the lean specification keeps | 29, 30 |
| 2026-03-28 | D'Amato, "Unblocking faster finality with decoupled consensus" (ethresear.ch 24527) | The rationale of EIP-8453 | 14, 31 |
| 2026-03-29 | `ethp2p` repository made public | A network stack designed for Ethereum objects | 32 |
| 2026-03-30 | Babbush et al., secp256k1 resource estimate (whitepaper) | Fewer than 500,000 physical qubits for Ethereum's curve | 25 |
| 2026-04-13 | NIST SP 800-230, initial public draft (still a draft on 2026-12-02) | SLH-DSA sets limited to 2^24 signatures per key: 3,856 bytes at category 1, with much slower signing | 26, 39 |
| 2026-05-11 | Geth v1.17.3 live with eth/70; Edgington, "Upgrading Finality 1" | A deployed `eth` version after eth/69; the case for decoupling | 10, 15, 31 |
| 2026-05-13 | PQTS #8: execution layer and consensus layer use different post-quantum schemes | Fixes the split: stateful XMSS for votes, stateless hash-based for accounts | 25, 39 |
| 2026-05-20 | pq-devnet-5 specification merged (one proof per block) | Last devnet specification | 29 |
| 2026-06-01 | Registry post, "Design Space for a Post-Quantum Public Key Registry" (ethresear.ch 25040) | The origin of EIP-8483 | 26, 41 |
| 2026-06-02 | Consensus-specs PR #4484 (6 s slots) closed unmerged | Ends EIP-7782 as a path | 16 |
| 2026-06-03 | EIP-8288 (in-mempool signature and proof aggregation) created | Aggregation of post-quantum transactions | 39 |
| 2026-06-07 | EIP-8292 (post-quantum attestation aggregators) created | The aggregator role of the vote pipeline | 28, 29 |
| 2026-06-10 | pq-devnet-4 abandoned; all teams move to devnet-5 | Recursive aggregation per message did not meet its time budget | 29, 30 |
| 2026-06-27 | pq.ethereum.org last updated | Source of the older roadmap table | 25 |
| 2026-07-09 | EIP-8334, "Bundled Attestation Propagation", pull request opened (ethereum/EIPs #11905), over gossipsub partial messages | Votes of one committee with the same data travel as one bundle | 34 |
| 2026-07-29 | Last summarised PQ interop call (#49) | Interop calls pause | 29, 30 |
| 2026-07-29 | P2P call #5: EIP-8334 presented; a custom protocol with "20% better tail latency" set aside for deployability (forkcast transcript) | The vote binding starts on gossipsub | 34 |
| 2026-08-05 | Waggle draft opened (libp2p/specs PR #732); its text last changed on 2026-08-06 | A new pubsub for objects made of pieces, beside gossipsub | 20, 34 |
| 2026-08-06 | "LeanDA: Design and Benchmark" (ethresear.ch 25642) | Hash-based data availability proof | 23, 40 |
| 2026-08-12 | P2P call #6: Waggle presented as "gossip sub v2" (forkcast transcript) | The authors claim less code, not more speed | 34 |
| 2026-08-27 | ACDE #244: EIP-8141 Scheduled for inclusion in Hegotá | The execution-layer item with post-quantum use | 39 |
| 2026-09-02 | PQTS #14 chooses leanSPHINCS; last leanSpec commit before the archival commit of 2026-11-29 | No post-quantum precompiles; the lean specification stops changing | 25, 30, 39 |
| 2026-09-03 | RowDAS (EIP-8371) post (ethresear.ch 25897; the EIP was created 2026-08-05) | A distributed reconstruction idea, proposed for Hegotá | 23, 40 |
| 2026-09-05 | EIP-8411 (fast execution payload broadcast) created | A faster path for the payload under ePBS | 16 |
| 2026-09-17 | Kiraly, "EIP-8411: what segmented payload diffusion is made of" (ethresear.ch 26025) | Tiers 1-3 of the design later called SEACAST, measured | 33, 35 |
| 2026-09-23 | "EIP-8411 payload segmentation under the Shadow simulator" (ethresear.ch 26070) | A second simulator confirms the gain of segmentation | 33, 35 |
| 2026-09-24 | EIP-8198 feature specification merged into consensus-specs (PR #5592) | Quick slots specified, later declined for Hegotá | 16 |
| 2026-09-26 | EIP-8425 (quantum freeze and account recovery) pull request #12383 opened (front matter: created 2026-09-27); merged as Draft on 2026-10-24 | The emergency path for accounts | 25, 39, 41 |
| 2026-09-30 | EIP-8411 merged as Draft (commit `41ba25cc`, ethereum/EIPs #12299); still the only commit on master on 2026-12-02 | The gossipsub text that ACDC #190 later considered | 16, 34, 35 |
| 2026-10-05 | SEACAST's specification repository created (then `informed-diffusion-spec`), first release v0.3 (CHANGELOG) | An executable specification for a networking protocol | 35 |
| 2026-10-06 | Glamsterdam live on Sepolia (13:53:36 UTC) | First network with ePBS and block access lists | 16, 23 |
| 2026-10-07 | P2P call #9: Kiraly argues for "at least the minimum, the segmentation and the batch publishing"; the decision recorded by forkcast: Lighthouse will implement EIP-8411 regardless of Hegotá (forkcast transcript and notes) | The "consensus to proceed with minimal segmentation and batch publishing" is only in a machine-made summary | 16, 20, 33, 43 |
| 2026-10-08 | ACDE #247: EIP-8355 (ML-DSA precompile) declined for Hegotá | Closes the precompile route | 25, 39 |
| 2026-10-10 to 2026-10-12 | Second PQ Research Workshop, Cambridge | Hash-based signature and data-availability talks | 25 |
| 2026-10-13 to 2026-10-15 | Fast Finality Workshop, Cambridge | Decoupled-consensus design reworked; networking sessions | 15, 31 |
| 2026-10-13 | Kiraly, "Informed Diffusion: making home builders publish fast" (ethresear.ch 26151) | Tier 4: holdings bitmaps, a window per node, aimed pushes | 35 |
| 2026-10-13 to 2026-10-14 | sigp/waggle PR #2, "alternate design" (Daniel Knopik) | Waggle without its dissemination engine: the transport reading | 34 |
| 2026-10-15 | ACDC #189: EIP-8025 (optional execution proofs) declined for Hegotá | Fewer proof duties in the next fork | 16 |
| 2026-10-17 | EIPs PR #12535, "Update EIP-8411: separate bal", opened (Toni Wahrstätter) | The block access list would come first in the chunk stream | 16, 35 |
| 2026-10-21 | EIP-8453 (decoupled consensus) draft pull request #12566 | The written form of decoupled consensus | 31 |
| 2026-10-21 | SEACAST named and published (ethresear.ch 26167, 15:48 UTC); presented on P2P call #10 | One protocol for payloads and samples, compared with gossipsub and ethp2p in one simulator | 33, 35 |
| 2026-10-22 | ACDE #248: Glamsterdam on Hoodi postponed | No mainnet date; a December 2026 mainnet date "very unlikely" | 16 |
| 2026-10-23 | leanVM replaces BLAKE2s by Keccak-256 | The signature hash becomes Ethereum's own hash | 26 |
| 2026-10-26 | ACDT #102: no consensus to merge shorter-slot machinery into Heze; EIP-8479 created | Slot shortening stalls; the post-quantum PeerDAS draft appears | 10, 16, 40 |
| 2026-10-29 | ACDC #190: EIP-8411 Considered for Hegotá | Fast payload broadcast stays in the race | 16 |
| 2026-10-29 | EIP-8334 moves from partial messages to Waggle (commit `f7f0cfb` in PR #11905); the ACDC #190 transcript records "CFI8334" on the same day | The vote binding of Waggle; which text the decision covers is not recorded | 34 |
| 2026-10-29 | SEACAST living version 1 (reply on ethresear.ch 26167, data tag `seacast-u1`) | Adds FullDAS, the Shadow cross-check and 1,000- and 2,000-node runs | 33, 35 |
| 2026-10-29 | leanVM commit `990b935`: the first leanSPHINCS design, a forest of WOTS keys (4,276-byte signature, 267 Keccak-f permutations to verify) | Ethereum's stateless scheme for accounts gets a written specification; replaced six days later | 26, 39 |
| 2026-11-01 | Last Call deadline of EIPs 7975, 8070, 8159 and 8189; consensus-specs PR #5791 adds fork-choice specs for decoupled consensus (note) | Closes the review of the eth/70-72 and snap/2 EIPs; starts the DC branch | 10, 31 |
| 2026-11-02 | Strawmap revision | Places decoupled consensus in I*, post-quantum attestations in J* | 1, 25 |
| 2026-11-02 | arXiv 2611.03509 (Li, Paramonov, Vonlanthen): liveness attacks on gossipsub's first-delivery score and on DOG | Forwarding optimisations can be gamed | 34 |
| 2026-11-05 | nim-libp2p merges an experimental Waggle (PR #3341) | A third language implements the draft | 34 |
| 2026-11-09 | Potuz, "My Thoughts on the PQ Roadmap" | The case for shipping post-quantum Gasper first | 28, 31 |
| 2026-11-10 | `pq` branch started by Traglia | The PQ-Gasper draft | 25, 31 |
| 2026-11-12 | ACDC #191 | Quick slots declined; "BLS decoupled consensus declared dead" (machine summary); post-quantum named the focus | 16, 25, 31 |
| 2026-11-16 | ACDT #103 | Glamsterdam mainnet "targeting January 2027" | 16 |
| 2026-11-17 | `pq-dc` branch; PQ-CL Breakout #1 | The PQ-DC draft; first working-group call | 25, 31, 41 |
| 2026-11-17 | EIPs PR #12671, "Update EIP-8411: Disseminate payload chunks over Waggle" (draft), and Lighthouse draft PR #10604 opened (Daniel Knopik); SEACAST living version 2 (payload-size sweep, tag `seacast-u2`) | EIP-8411 gets a Waggle binding with fixed push, announce and request rules | 16, 34, 35 |
| 2026-11-18 | Kiraly, "EIP-8288: the networking side of recursive aggregation" (ethresear.ch 26263) | Simulations of proof gossip | 39, 40 |
| 2026-11-18 | `pq` branch: commit 98814e4 "Go back to the superset rule for aggregates"; commit ec4e216 "Increase the attestation inclusion delay to two slots" | The "only the best" rule of the day before is abandoned; votes of slot N are included from block N+2 | 28, 31 |
| 2026-11-18 | P2P call #11 (agenda "8411, waggle discussions"); SEACAST's repository renamed `seacast-spec` (release v0.10.4) | The last P2P call before 27 November 2026 | 34, 35 |
| 2026-11-19 | `pq` branch: commit 4595f0f "Stagger aggregators and skip redundant aggregates" | Aggregators cut off at 4.8-6.6 s and broadcast at 7.2-9.0 s; a redundant aggregate is not sent | 28, 31 |
| 2026-11-19 | EIPs PR #12674 opened as a draft stacked on #12671 (Csaba Kiraly): chunking descriptor, Reed-Solomon code, schedule left to nodes; Kiraly's comment on #12671 with preliminary Waggle runs (p99 985 ms for #12671's rules, 556 ms for SEACAST's tier 4) | The first same-carrier comparison of two Waggle policies (1 MiB payloads); leansim later ran WOOF and SEACAST on one vendored Waggle library with 200 kB proofs, with SEACAST behind (row of 2026-11-24) | 34, 35, 36 |
| 2026-11-22 | SEACAST release v0.12.0 (files renamed `seacast-lite.md` and `seacast.md`) | The two documents have their present names | 35 |
| 2026-11-23 | ethereum/EIPs merges EIP-8512 (`eth/74`, PR #12551, until then numbered EIP-8498) and EIP-8437 (`eth/75`, PR #12423) as Drafts; the open pull request of EIP-8479 introduces a provisional `eth/76` | The three-way claim on `eth/73` ends in a chain `eth/73` to `eth/76` | 10, 39, 40, 43 |
| 2026-11-23 | EF blog "PQAI #0: Preparing Ethereum for a post-quantum, post-AI world" (Kev Wedderburn) | Drake "put forward December 2028 as a target, with 2029 still the EF's internal deadline with a timeline review planned for January" | 25, 26, 40 |
| 2026-11-23 | Kamil Salakhiev's draft EIP "Fast leanVM Proof Broadcast" (HackMD note; requires EIP-8450) | Aggregate proofs in 64 signed Merkle pieces on a Waggle topic instead of gossipsub; named WOOF on 2026-11-27 | 34, 36, 43 |
| 2026-11-23 | leanVM README at commit `f9182f4f` (22:27 -0500, which is 2026-11-24 UTC): 1,400 leanXMSS signatures aggregated in 0.702 s (203.6 KiB proof), 500 leanSPHINCS signatures in 0.722 s (285.6 KiB) | The newest published aggregation benchmark; five days earlier it was 0.885 s and 209.4 KiB | 2, 26, 27, 39 |
| 2026-11-24 | PQ-CL Breakout #4; dc-networking posts "Can PQ Gasper run on gossipsub?" (draft); leanVM commit be190e90a | A small PQ devnet-0 of the `pq` branch is running; the first Shadow study of one PQ-Gasper subnet finds home nodes failing at 1,600 votes per subnet; leanVM's benchmark now gives 204 KiB per 1,400-signature proof and 280 KiB after 16-to-1 recursion | 27, 28, 31, 36 |
| 2026-11-24 | EF blog "PQAI #1" (Keccak-256 for the post-quantum era); Benedikt Wagner, "Post-quantum DAS with improved provable security" (ethresear.ch 26285); EIPs pull request #12713 (EIP-8518, a second `eth/76`) opened | One hash for the post-quantum designs; a LeanDA variant with a bound close to 128 bits, at the price of a second SNARK per commitment | 2, 26, 40, 43 |
| 2026-11-24 | kamilsa/leansim publishes its proof-propagation report on GitHub Pages (commit `6c5f3e49`) and adds a SEACAST implementation (commit `84e5dbac`) | The only public harness that runs several broadcast designs for the aggregate proofs (3,713 hosts, 200 kB proofs) | 34, 35, 36 |
| 2026-11-25 | ethereum/dc-networking PR #1 merged (commit `5254f1af`): the Shadow simulations behind the posts dated 2026-11-24 | The simulation study of post-quantum votes on gossipsub is public | 36 |
| 2026-11-25 | Jihoon Song, "FOCIL and Ethereum's PQ transition" (ethresear.ch 26292) | FOCIL with leanXMSS; inclusion lists with recursive proofs would need a one-slot enforcement delay or 8 includers | 39, 43 |
| 2026-11-25 | ethpandaops images `pq-devnet-0-seacast` built from a Prysm branch and Gattaca's `pq-silver` (image builder PRs #460, #461) | SEACAST over gossipsub as running code; no results published by 2026-12-02 | 35 |
| 2026-11-26 | ACDC #192; `pq` branch at b73c695 | Both post-quantum drafts still unmerged and "still in the research phase"; the whole Hegotá scope is to be decided "in two weeks' time" (Ben Edgington), at ACDC #193 on 2026-12-10; Glamsterdam to go to Hoodi without protocol changes (EF blog of 2026-12-01) | 16, 28, 31, 33, 43 |
| 2026-11-26 | Jihoon Song, "A better pipeline toward PQ and censorship resistant Ethereum" (Ethereum Magicians 30522) | Keep FOCIL in Hegotá, work on PQ-DC in parallel, post-quantum preregistration first | 43 |
| 2026-11-26 | SEACAST living version 3 (size tuning, tag `seacast-u3`); release candidate v0.13.0-rc.1 tagged (its changelog says 2026-11-25) | "No rule changed" against v0.12.0 | 35 |
| 2026-11-27 | LambdaClass, "Paths to post-quantum execution in Hegotá: an experimental comparison" (ethresear.ch 26304) | Four designs for leanSPHINCS transactions in Hegotá, implemented in ethrex and ethlambda and measured | 27, 39, 43 |
| 2026-11-27 | PQ-CL Breakout #5 (pm issue 2319): "Just the aggregation proofs are going to go into an alternative P2P stack" (Barnabas); the name "Woof" for Kamil's proof design proposed and accepted in the chat; Csaba Kiraly creates seacast-go (release v0.1.0) | The proof broadcast is split from the rest of the post-quantum network; a first SEACAST library in Go | 35, 36 |
| 2026-11-29 | `pq` branch: commit `241e84f19` "Add EIP-8453 decoupled consensus on top of PQ" | PQ-DC is also written on the PQ-Gasper branch; its aggregation topics remain to be specified | 36, 43 |
| 2026-11-29 | leanSpec archived (commit `657c740`, "docs: archive the repository and point to EthLib") | The lean consensus specification takes no new text | 30, 43 |
| 2026-11-30 | Anthropic publishes four lattice papers with a Lean 4 formalisation (anthropics/formal-math) | A quantum quasi-polynomial algorithm for search Module-LWE at fixed rank, "not practical for the parameter sets of ML-KEM and ML-DSA" | 25, 38 |
| 2026-11-30 | EIP-8526 "SSZ Keccak Merkleization" merged as Draft (EIPs PR #12774; renamed "SSZ SHAKE256/320 Merkleization", with 40-byte nodes, on 2026-12-18, commit `d80f23f`); EIPs PR #12713 (EIP-8518) closed unmerged; `pq` branch commit `4619847` (rewards rebased onto EIP-8453); lock rules of EIP-8453 updated again (`d36376e`) | One claimant of `eth/76` fewer; PQ-DC on the `pq` branch gets rewards | 3, 10, 31, 43 |
| 2026-11-30 | SEACAST `main` at `cda2a27` with unreleased rule changes after v0.13.0-rc.1 (among them commit `3ec1ecd` of 2026-11-26: no key for the push degree by size); branch `pq-block-type` (`aa302e0`); ethereum/dc-networking at `2736814` (properties, agent-written Weave draft) | The specification moves beyond its newest release; a first SEACAST object type for the post-quantum block's proof | 35, 36 |
| 2026-12-01 | kamilsa/leansim removes SEACAST (commits `894fadf7`, `70632ad9`, no reason given) and leansim PR #3 "add seacast node" is opened; PQ-CL Breakout #6 (pm issue 2321); `pq` branch head `66f143ec8` | The only multi-design harness for proofs loses a candidate, and the removal is challenged; a gossipsub baseline first on pq-devnet-2; "end of January" proposed as the deadline for PQ-Gasper or PQ-DC (Justin Traglia) | 35, 36, 43 |
| 2026-12-01 | EF blog "Glamsterdam Hoodi Testnet Reschedule"; Cloudflare, "Post-quantum cryptography is still safe"; consensus-specs master commit `a0d94fd` adds EIP-8483 as a feature on Heze; EIPs PRs #12784 (EIP-8437, aggregate-only `eth/75`) and #12787 (EIP-8288 for proof frames) opened | Glamsterdam on Hoodi on 2026-12-15 at epoch 143,616; the mainnet date "has not yet been decided" | 10, 16, 25, 38, 39, 43 |
| 2026-12-02 | P2P call #12 (pm issue 2326) | No objection to a new proof protocol on Waggle, named WOOF, for the devnet; its techniques left to a call on 2026-12-03 (machine summary); the SEACAST item not reached | 33, 35, 36, 43 |
| 2026-12-02 | Joint statement of ONCD, NSA and CISA; joint statement of Amazon, Anthropic, Apple, Cloudflare, Google, Meta, Microsoft, OpenAI and Oracle on post-quantum cryptography; Filippo Valsorda, "What to Make of the NSA Advisory" (the advisory is dated 2026-12-01 in its file path and was read here only through his quotations) | "Recently, American SI companies have disclosed discoveries that impact the security of some cryptography currently in use" (ONCD, NSA, CISA; "SI" is the statement's "Super Intelligence"); no algorithm named | 25, 38, 43 |
| 2026-12-02 | WOOF opened as EIPs PR #12792 (commit `5e9964d`); Pollinate specification on go-waggle branch `woof` (`18c45951`) | The proof broadcast of the devnets gets a written form | 34, 36, 43 |
| 2026-12-03 | ACDE #250 (pm issue 2316); Justin Drake's post on X ("cryptographic war mode") | FOCIL withdrawn as headliner of Hegotá by its champions, the six execution clients agreeing; Drake: a classical attack on elliptic curves, "We don't yet know exactly the details of the attack"; Glamsterdam mainnet pencilled for 2027-01-26 | 16, 25, 38, 41, 43 |
| 2026-12-03 | EIP-8530 "Post-Quantum Consensus Signatures" and EIP-8483 "Post-Quantum Material Registration" merged as Drafts; EIP-8529 sets `PUSH_PHASE` and `REQUEST_DELAY` to 0; `pq` branch commit `36dccb5` removes `syncnets` | PQ-Gasper and the registry become EIPs; WOOF becomes announce-and-pull | 26, 31, 34, 36, 41, 43 |
| 2026-12-03 | Yann Vonlanthen's PQ-DC networking write-up in ethereum/dc-networking (rounds of 32 slots, 64 vote subnets, 4 aggregation subnets); Csaba Kiraly's report on WOOF variants and "Wildcomb" against #12671 | The first networking strawman for PQ-DC (text written by agents); a cross-check of Kamil's WOOF figures | 31, 34, 36, 37, 43 |
| 2026-12-04 | PQ-CL Breakout #7 (pm issue 2333); `pq` branch commit `9e6a7e4` stops enforcing the XMSS leaf; EthLib removes its leanXMSS and leanSPHINCS modules; EIPs PRs #12809 (finality participation cap) and #12807 (EIP-8531) opened; strawman Shadow runs | One leanXMSS tree of height 32 for devnet 3 and after; WOOF "frozen"; devnets planned for 2026-12-08; registrations to go into Hegotá | 26, 27, 28, 31, 36, 41, 43 |
| 2026-12-05 | leanVM commit `2af6d8f4` (leanXMSS one tree of height 32); `pq` branch commits `60f3e77` (leaf counter) and `3105519` (payload timeliness committee of 128); consensus-specs master commits `3389435` (FOCIL out of Heze) and `02c6914` (EIP-8483 into Heze); EIPs PR #12714 merged (`PROOF` frames in EIP-8141); joint statement of Anthropic and OpenAI; Kiraly's full post-quantum slot over SEACAST | Anthropic and OpenAI: findings that "do not affect NIST's post-quantum standards" | 16, 25, 26, 28, 31, 35, 36, 39, 43 |
| 2026-12-06 | EF blog "A security warning about the BN254 curve" (Justin Drake, Antonio Sanso); ethresear.ch 26358, "In-place account migration leaves ECDSA authority alive" | BN254 "should now be treated as insecure, including against classical, non-quantum attackers"; "Ethereum L1 is not at risk" | 2, 25, 38, 39, 41, 43 |
| 2026-12-07 | `pq` branch commit `67c1688`: `XMSS_SIGNATURE_SIZE` 2404 to 1556; Kiraly, "The MTU budget for post-quantum votes" (eth-networking-studies `1949be1`); Obol `pqdv` commit `ea41e3d7` | The vote signature of the specification shrinks to 1,556 bytes | 26, 28, 36, 41, 43 |
| 2026-12-07 | ethp2p repository rewritten (PR #30): 27 engineering notes and new reference code | One `HELLO`, gossipsub over ethp2p and Reed-Solomon broadcast; RLNC dropped | 32 |
| 2026-12-08 | The consensus-layer networking specification gets a second home in `network-specs` (`consensus/`); `webtx/1` over WebTransport merged (PR #276) | One repository now holds networking texts of both layers | 9, 17, 32 |
| 2026-12-09 to 2026-12-11 | The schemes move into the new repositories `ethereum/lean-sphincs` (first commits 2026-12-07) and `ethereum/lean-xmss`, with 18-byte hash values (143 bits): leanSPHINCS 5,646 bytes, leanXMSS 1,894 bytes; `pq` branch commit `764c4c7` and leanVM commit `ae8153db` adopt them | First step away from 128 bits; the Lean specification `formal/Scheme/Spec.lean` becomes the normative text | 26 |
| 2026-12-10 | ACDC #193; the PQ Orbit proposal (Ethereum Magicians 30718, authors Francesco D'Amato, Barnabé Monnot and Caspar Schwarz-Schilling) | The fork after Hegotá is named Izar; FOCIL declined for Hegotá; no choice yet between PQ-Gasper and PQ Orbit, and PQ-DC is set aside as the long-term line | 31, 41, 43 |
| 2026-12-11 | `network-specs` merges the Waggle specification (PR #334) and a set of repairs: the ECIES tag covers `AUTHDATA`, the Hello node key must match the handshake key, `skip` leaves out blocks; EIP-8558 (PQ Orbit) created | Waggle has a merged text | 9, 10, 31, 34 |
| 2026-12-14 | Vitalik Buterin, "Why 160 bits should be Ethereum's long-term security level" (Ethereum Magicians 30775); lean-xmss commit `5856693` and lean-sphincs commit `b8baf1b` move to 20-byte hash values; ACDT #107: 160 bits "will sort of be the new standard for the Ethereum protocol" (Kevaundray Wedderburn) | leanXMSS 2,264 bytes, leanSPHINCS 6,772 bytes, public keys of 40 bytes | 2, 26 |
| 2026-12-14 | Strawmap revision | Moves "leanXMSS attestations" and leanDA sampling to I* (Izar), decoupled consensus to J*, quick slots to K* | 1, 25 |
| 2026-12-15 | `pq` branch commit `4aa9b2e` (`XMSS_SIGNATURE_SIZE` 2264, 40-byte keys and VRF roots); leanVM commit `f8e8dad1`, "leanXMSS and leanSPHINCS at 160 bits" | A post-quantum vote is 2,408 bytes, about ten times a BLS vote; a proof of 1,300 votes is about 252 KiB | 26, 27, 28 |
| 2026-12-15 | Glamsterdam on the Hoodi test network, 19:12:24 UTC, epoch 143,616 | The last test network before mainnet | 16 |
| 2026-12-16 | P2P call #13: first devnet report with aggregate proofs (65,536 validators, 182 nodes); consensus-specs starts `specs/izar/` (PR #6014); EIP-8560 written | Announce and pull was the safest for the whole network, gossipsub the fastest among large nodes | 36, 41 |
| 2026-12-17 | ACDE #251; consensus-specs v1.7.0 | Hegotá gains EIP-7851, 8151 and 8163 and declines about 20 more; the release holds the Glamsterdam mainnet date | 16, 39, 43 |
| 2026-12-18 | PQ-CL Breakout #11 | Attester slashings to be switched off from Glamsterdam until the post-quantum signatures arrive (EIP-8560); proposer slashings stay | 15, 41 |
| 2026-12-17 and 2026-12-18 | lean-sphincs and lean-xmss add theorems about quantum attackers and replace their Solidity verifiers by EVM assembly; leanXMSS keys may be pruned only to the leaves 0 to 2^b - 1; a wallet key derivation for leanSPHINCS from a phrase of 24 words. Both repositories are under audit | The security claims cover a quantum attacker in the random permutation model; the text "may change for security reasons" | 26 |
| 2026-12-21 | EIP-8141 takes the 40-byte leanSPHINCS key and message without padding (EIPs PR #12932, commit `4f04861`): 6,772-byte signature, 23,500 gas | The draft for post-quantum accounts uses the 160-bit scheme | 26, 39 |
| 2026-12-22 | ACDC #194 | PQ Orbit scheduled as the main feature of Izar; EIP-4758 scheduled for Hegotá; EIP-8560 in Gloas; the registration fee of EIP-8483 set to zero; a second small fork about 1,000 epochs before Izar to stop registrations | 31, 41 |
| 2026-12-22 | Consensus-specs: EIP-8558 added to Izar (PR #6044), EIP-8560 to Gloas (PR #6043), preregistration removed (PR #6056); v1.7.1 | The Izar specification describes the chosen design | 31, 41 |
| 2026-12-23 | consensus-specs v1.7.2; the first of three leanXMSS audits starts; PQ-CL Breakout #12 is moved to 2027-01-05 | The leanXMSS design is frozen except for audit findings | 26, 41 |
| 2026-12-24 | consensus-specs v1.7.3: EIP-8560 gets a start of its own, epoch 501,248 (PR #6072); exit and sweep-threshold requests leave Izar (PR #6069) | Attester slashings end on 2027-01-07, before Glamsterdam; Izar needs no new kind of request | 15, 31, 41 |
| 2026-12-26 | EIP-8483 without a fee and with separate proofs for validators and builders (EIPs PR #12998 merged); network-specs PRs #345 (Gossipsub-Plus) and #346 (Gossipsub-PushPull) opened | The registration contract has the form for the next devnet; gossipsub gets two written upgrades | 20, 36, 41 |
| 2026-12-27 | SEACAST release v0.13.0 | `seacast.md` states the whole protocol, with new rules for the source, repair and blobs from the mempool; `seacast-lite.md` is frozen | 35 |

## B.4 One week in November 2026

Table B.4 - One week in November 2026, day by day from 2026-11-02 to 2026-11-18

The two drafts for a post-quantum consensus layer, PQ-Gasper (branch `pq`) and PQ-DC (branch `pq-dc`), were written
within one week (Chapter 31: 2026-11-10 to 2026-11-17). The table also shows the days before and after. The table starts
on the day of the strawmap revision. Days with no entry in the chapters and notes say so; that does not mean that
nothing happened. Everything in the table is an event that happened by 2026-11-18. The effects in the last column are
the consequences stated in the chapters, not plans.

| Date | Event | What it means for the drafts | Ch. |
|---|---|---|---|
| 2026-11-02 (Mon) | Strawmap revision published; the day before (2026-11-01), consensus-specs PR #5791 added the first fork-choice specification for decoupled consensus (note) | Decoupled consensus sits in I* (2028), leanXMSS attestations in J* (2028-29); the drawing was made before the pqai27 post | 1, 25, 31 |
| 2026-11-03 (Tue) | No entry in the sources | - | - |
| 2026-11-04 (Wed) | EIPs PR #12616 (open, not merged) proposes adding the `LEANSPHINCS` scheme (7,740-byte signature, 12,600 gas) to EIP-8141 | Post-quantum accounts get a concrete signature size; the execution-layer side of the story | 39 |
| 2026-11-04 (Wed) | leanVM commit `1753fde3` (#655) replaces the first leanSPHINCS design by FORS and a three-layer hypertree: 7,740-byte signature, 492 permutations to verify, 2^30 signatures per key | The shape of FIPS 205 with Ethereum's hash; the source of the numbers in PR #12616 | 26, 39 |
| 2026-11-05 (Thu) | No entry on the consensus drafts. On the execution layer, a forum post reports that clients disagree on the request-id layout of `GetCells` and `Cells` (note) | Context only: eth/72 details were still moving | n |
| 2026-11-06 (Fri) | No entry on the drafts. Context: the leanVM commit `df7d122` of this day is the one that a later measurement post reproduced (265.1 KiB proof for 1,500 signatures) | Proof size changed again within the month | 27 |
| 2026-11-07 and 2026-11-08 (Sat, Sun) | terence pushes the branches `dc-lock-updates` (fast and slow lock rules of EIP-8453; head commit 2026-11-07) and `dc-optimistic-confirmation` (head commit 2026-11-08) | Decoupled consensus gains lock rules; Chapter 31 says the lock rules were adopted in October 2026 and head-vote rewards are not specified | 31 |
| 2026-11-08 (Sun) | leanVM stops serializing the claims next to the proof, because Ethereum uses bitvectors; a post on folding versus full-verifier recursion in leanVM (ethresear.ch 26227) reports negative results for folding | Smaller aggregate messages in the vote pipeline; recursion stays the aggregation path | 27 |
| 2026-11-08 (Sun) | leanVM commit `5e3ade21` (#662) moves leanSPHINCS "closer to FIPS205": still 7,740 bytes, now 515 permutations to verify | The present structure; PR #12616 still prices the older 492 permutations on 2026-12-02 | 26, 39 |
| 2026-11-09 (Mon) | Potuz publishes "My Thoughts on the PQ Roadmap": ship PQ and Gasper first if viable, decoupled consensus later | The public case for PQ-Gasper | 28, 31 |
| 2026-11-10 (Tue) | Justin Traglia starts the `pq` branch, "Add PQ feature replacing BLS with XMSS signatures" | The PQ-Gasper draft begins | 25, 31 |
| 2026-11-11 (Wed) | The "pqai27" post of the research group Ethlabs on Ethereum Magicians (topic 30351, created 2026-11-11 20:51 UTC; the saved copy shows 2026-11-17, the time of its last edit) | Proposes post-quantum consensus in Hegotá, either PQ-Gasper or PQ-DC, and withdrawing quick slots | 25, 31 |
| 2026-11-12 (Thu) | ACDC #191: EIP-8198 (quick slots) moves from Considered to Declined for Hegotá at its champion's request; the summary records "BLS decoupled consensus declared dead"; post-quantum named the collective focus; EIP-8483 proposed for inclusion in Hegotá; an oral estimate puts hybrid key exchange at about 80 % of consensus-layer peers; malicious ePBS payloads caused up to 12 s of execution on a devnet | Decoupled consensus continues only as PQ-DC; no short slots to design around; the oral 80 % figure is not a measurement. The call records are machine-made summaries | 16, 25, 31, 38, 41 |
| 2026-11-13 (Fri) | leanVM commit "128 bits field" (#751) | A smaller proof: 209.4 KiB for 1,400 signatures in the later README, against 265.1 KiB for 1,500 on 2026-11-06 | 27 |
| 2026-11-14 (Sat) | No entry in the sources | - | - |
| 2026-11-15 (Sun) | No entry in the sources | - | - |
| 2026-11-16 (Mon) | ACDT #103: Glamsterdam mainnet "targeting January 2027", decision deferred to the next execution-layer call | The base fork of the `pq` branch has no mainnet date | 16 |
| 2026-11-17 (Tue), branch `pq` | Commits at head `ee867e91`: committees per slot cut from 64 to 16, aggregators selected deterministically (4 per committee), only aggregates with more attesting balance propagate during their slot (removed the next day, commit 98814e4) | PQ-Gasper: 16 subnets and up to 64 proofs per slot on the global topic | 28, 31 |
| 2026-11-17 (Tue), branch `pq-dc` | terence's commit `bde2349e` "Replace PQ-Gasper with decoupled consensus in the PQ specs" says the aggregation load of PQ-Gasper "looks infeasible within a slot" | PQ-DC: about 1,024 head votes and finality votes handled separately | 25, 31 |
| 2026-11-17 (Tue), PQ-CL Breakout #1 (pm issue 2304) | First call of the working group: PQ-Gasper drafted on top of Glamsterdam as emergency preparedness; 100 KiB per proof assumed; the 64 proofs per slot are the main open bandwidth problem; fallback is to move to decoupled consensus; design points of the EIP-8483 registry decided | Both drafts are unmerged branches; no choice made | 28, 31, 41 |
| 2026-11-17 (Tue), leanVM site | Benchmarks report 209 KiB for a proof of 1,400 signatures, against the 100 KiB assumed at the call | The load of PQ-Gasper is about twice the call's assumption for the proofs (6.25 MiB against about 13 MiB for 64 proofs) | 28, 31 |
| 2026-11-18 (Wed) | A comment by Justin Traglia on pm issue 2310 (the agenda issue of PQ-CL Breakout #2, held this day) summarises the specification changes since the first breakout (16 committees, exactly 4 aggregators each, 300 KiB proofs on `beacon_aggregate_and_proof`); Kiraly posts "EIP-8288: the networking side of recursive aggregation" (ethresear.ch 26263); the research snapshot counts 786,795 active validators; on the breakout call developers object to the balance rule for aggregates, and the `pq` branch drops it (commit 98814e4) and sets the attestation inclusion delay to two slots (commit ec4e216) | The draft's changes are public; the reference validator count of the book; the first reversal in the draft | 15, 28, 39 |

Note to the rows of 2026-11-17: the "about 1,024 head votes" and the "6.25 MiB against about 13 MiB" are figures of
Chapters 25 and 31 (the second is derived there from the two proof sizes). They are listed here only to place the
drafts; the chapters carry the derivations.

## Date conflicts found while compiling this appendix

The conflicts found during compilation were resolved from primary sources: the fork data and call summaries of forkcast
(pre-Merge fork dates; Glamsterdam on Hoodi cancelled at ACDE #248), the leanEthereum `pm` repository (pq-devnet-0
completed 2025-10-06), the EIP front matter and pull requests (EIP-8479, EIP-8498, eth/68), the forum topics' own
creation times (ethresear.ch 22856, 25040, 25642; Ethereum Magicians 30351), GitHub pull requests (rust-libp2p #6568,
proposer boost #2730, #2888, #2895), `ethereum/pm` issues 2304 and 2310, and the merged consensus specification (mplex
is still MUST for TCP). The tables above give the resolved dates. Four conflicts remain open.

| Item | Sources | Followed here |
|---|---|---|
| discv4 start | 2015 (Chapter 8); "launch in 2016" in the discv4 text quoted by Chapter 8 | 2015, with the 2016 remark |
| Launch of pq-devnet-2 on the `pq` branch | 2026-12-08 in the PQ-CL #7 transcript and chat ("Tuesday") and in forkcast's report of 2026-12-04; "Tuesday, December 9" in the machine summary of PQ-CL #7 | 2026-12-08, the Tuesday |
| Commits `3389435` (FOCIL out of Heze), `60f3e77` (leaf counter) and `3105519` (committee of 128) | 2026-12-05 in each commit's own time zone (UTC+9 for the first, UTC-6 for the others); in UTC 2026-12-04 20:51, 2026-12-06 00:59 and 2026-12-06 02:12 | 2026-12-05, the commit dates, as in the chapters |
| NSA advisory "Immediate Actions to Push Toward Post-Quantum" | 2026-12-01 in the file path of the advisory (`/2026/Dec/01/`); the advisory and the NSA press release dated "1-2 Dec" in the research note; Valsorda's post of 2026-12-02; the advisory itself could not be read | 2026-12-01 or 2026-12-02, both given |

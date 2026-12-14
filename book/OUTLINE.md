# Book plan

**Title:** *Ethereum's PQ P2P.* Subtitle: *Ethereum networking, from devp2p to the post-quantum era - how the
execution and consensus networks work, why they were built this way, and what changes when elliptic curves stop being
safe.*

Read `book/STYLE.md` first. This file fixes the chapter numbers, file names, scope and the design decisions each
chapter must explain. Facts come from `sources/notes/*.md` and the primary sources, never from this outline: where the
outline and a primary source disagree, the source wins and the author reports the difference.

## The idea of the book in five sentences

Ethereum is two peer-to-peer networks that share one chain: the execution-layer network (devp2p, from 2015) and the
consensus-layer network (libp2p, from 2020). Each network is the sum of many design decisions, and each decision was an
answer to a concrete problem under concrete constraints: anyone may join, many nodes run at home, many independent
clients must interoperate, and attackers are assumed. The post-quantum transition removes two tools on which those
decisions rest - cheap aggregatable signatures (BLS) and elliptic-curve key agreement - and makes signatures tens of
times larger. So the network must be re-thought, not only the cryptography: lean consensus, proof-based aggregation,
new finality designs, and a new stack (ethp2p). The book teaches the present network through its decisions, so that
the reader can judge the decisions now being made.

## Parts and chapters

| # | File | Title | Part |
|---|---|---|---|
| 00 | `00-preface.md` | Preface: how to use this book | Orientation |
| 01 | `01-the-map.md` | The map: two networks, one chain | Orientation |
| 02 | `02-cryptography-for-network-engineers.md` | Cryptography for network engineers | I Foundations |
| 03 | `03-encodings.md` | Encodings: RLP, SSZ, Protobuf, Snappy | I |
| 04 | `04-finding-peers.md` | Finding peers: overlays, Kademlia, Sybil and eclipse | I |
| 05 | `05-spreading-messages.md` | Spreading messages: flooding, gossip, trees, coding | I |
| 06 | `06-transports-and-secure-channels.md` | Transports and secure channels | I |
| 07 | `07-consensus-basics.md` | Consensus basics for network engineers | I |
| 08 | `08-el-discovery.md` | Discovery on the execution layer: discv4, ENR, DNS, discv5 | II Execution-layer network |
| 09 | `09-rlpx.md` | RLPx: the devp2p transport | II |
| 10 | `10-eth-protocol.md` | The `eth` protocol, version by version | II |
| 11 | `11-transactions-and-blobs-in-the-pool.md` | Transactions and blobs in the pool | II |
| 12 | `12-sync-and-history.md` | Synchronisation and history: full, fast, snap, expiry, Portal | II |
| 13 | `13-the-merge-and-the-engine-api.md` | The Merge and the Engine API | II |
| 14 | `14-gasper-1-lmd-ghost.md` | Gasper I: slots, committees, votes, LMD-GHOST | III Consensus: what the network carries |
| 15 | `15-gasper-2-casper-ffg.md` | Gasper II: Casper FFG, finality, attacks and repairs | III |
| 16 | `16-the-slot-as-a-schedule.md` | The slot as a schedule: deadlines, timing games, ePBS, FOCIL, shorter slots | III |
| 17 | `17-libp2p.md` | libp2p as Ethereum uses it | IV Consensus-layer network |
| 18 | `18-cl-discovery-and-peers.md` | Discovery and peer management on the consensus layer | IV |
| 19 | `19-gossipsub-1-the-mesh.md` | Gossipsub I: the mesh | IV |
| 20 | `20-gossipsub-2-scoring-and-evolution.md` | Gossipsub II: scoring, attacks and evolution | IV |
| 21 | `21-attestations-and-bls-aggregation.md` | Attestations on the wire: subnets and BLS aggregation | IV |
| 22 | `22-reqresp-sync-light-clients.md` | Request/response, sync and light clients | IV |
| 23 | `23-blobs-and-data-availability.md` | Blobs and data availability: from sidecars to PeerDAS and beyond | IV |
| 24 | `24-attacks-privacy-measurement.md` | Attacks, privacy and measurement | IV |
| 25 | `25-the-quantum-threat.md` | The quantum threat and Ethereum's exposure | V Post-quantum era |
| 26 | `26-hash-based-signatures.md` | Hash-based signatures, from zero to leanSig | V |
| 27 | `27-aggregation-without-bls.md` | Aggregation without BLS: proofs of many signatures | V |
| 28 | `28-the-pq-attestation-pipeline.md` | The attestation pipeline, redesigned | V |
| 29 | `29-lean-consensus.md` | Lean consensus: 3SF-mini and the lean chain | V |
| 30 | `30-lean-networking.md` | Lean networking: specification and devnets | V |
| 31 | `31-roads-to-pq-finality.md` | Roads to post-quantum finality: PQ-Gasper, PQ-DC and their relatives | V |
| 32 | `32-ethp2p-1-architecture.md` | ethp2p I: a network stack built for Ethereum | V |
| 33 | `33-ethp2p-2-coded-broadcast.md` | ethp2p II: erasure-coded broadcast | V |
| 34 | `34-waggle.md` | Waggle: a pubsub for objects made of pieces | V |
| 35 | `35-informed-diffusion-and-seacast.md` | Informed diffusion and SEACAST: push a little, ask for the rest | V |
| 36 | `36-pq-votes-on-the-wire.md` | Post-quantum votes on the wire: what the simulations found | V |
| 37 | `37-choosing-the-broadcast-layer.md` | Choosing the broadcast layer: gossipsub, ethp2p, Waggle with its bindings, and SEACAST side by side | V |
| 38 | `38-pq-channels-and-identity.md` | Secure channels and node identity after elliptic curves | V |
| 39 | `39-pq-transactions.md` | Post-quantum transactions and the execution-layer network | V |
| 40 | `40-pq-data-availability.md` | Data availability after KZG | V |
| 41 | `41-migration.md` | Migration: changing the engine in flight | V |
| 42 | `42-decision-catalogue.md` | The decision catalogue | VI Synthesis |
| 43 | `43-open-problems.md` | Open problems and how to follow the research | VI |
| 44 | `44-laboratory.md` | Laboratory: experiments you can run | VI |
| 45 | `45-hash-functions-in-full.md` | The hash functions in full: SHA-2, Keccak and SHA-3 | VII Deep dives |
| 46 | `46-discv5-and-topic-discovery.md` | discv5 in full, and topic discovery | VII Deep dives |
| A | `A-glossary.md` | Glossary | Appendices |
| B | `B-timeline.md` | Fork and upgrade timeline | Appendices |
| C | `C-message-catalogues.md` | Message catalogues (execution and consensus layer) | Appendices |
| D | `D-parameters.md` | Parameters and constants | Appendices |
| E | `E-eip-index.md` | EIP index | Appendices |
| F | `F-sources.md` | Sources: forums, repositories, calls | Appendices |
| G | `G-discord-record.md` | The Discord record | Appendices |

Cross-references use the chapter number and title: "Chapter 19 (Gossipsub I)".

## Threads that run through the whole book

Authors should connect their chapter to these threads wherever it is natural.

1. **The four constraints.** Permissionless membership (so: Sybil attacks are assumed), home nodes (so: bandwidth and
   NAT matter), client diversity (so: simple, specifiable protocols win over clever ones), and adversaries with money
   (so: every message type is an attack surface). Most decisions are explained by one of these.
2. **The duplicates-latency-robustness triangle.** Every dissemination design trades redundant bytes against speed and
   against resistance to faults. Flooding, the gossipsub mesh, announce-and-pull, IDONTWANT, erasure-coded broadcast
   and RLNC are points on this triangle.
3. **The aggregation thread.** Why one million validators can vote in 12 seconds today (BLS aggregation, committees,
   subnets, aggregators), and what remains of that when signatures are a few kilobytes and cannot be added together.
   Chapters 2, 14, 21, 26, 27, 28, 29, 31 form one argument.
4. **The time budget.** A slot is a schedule of deadlines. Every proposal that adds a message, enlarges one, or
   shortens the slot spends the same few seconds. Chapters 5, 16, 19, 23, 28, 33.
5. **Identity and keys.** secp256k1 node keys, ENRs, handshakes, BLS validator keys: what each key authenticates, and
   which of them a quantum computer breaks. Chapters 2, 6, 8, 9, 17, 18, 25, 38.
6. **Two layers, converging?** devp2p and libp2p solve the same problems twice, differently. The book compares them
   decision by decision, and asks what a unified stack (ethp2p) would keep from each.

## What the research found (authors: this overrides older assumptions in the briefs)

The state of the world in November 2026, as established by the notes in `sources/notes/`. Check each point in the notes
and primary sources before you use it; this list only tells you what to look for.

**Update of 7 December 2026.** The list below is kept as it was written in November. Several of its points changed in
the first week of December 2026: leanXMSS is one tree with a 1,556-byte signature, the `pq` branch has a leaf counter
and contains EIP-8453, FOCIL was withdrawn from Hegotá, and statements about classical attacks on elliptic curves
appeared. For these changes read `sources/notes/update-2026-12-*.md` and `sources/briefs/update-2026-12.md`.

**Forks and calendar** (`slot-timeline-block-pipeline.md`)
- Fulu/Osaka (Fusaka, PeerDAS) is on mainnet. Glamsterdam (Gloas + Amsterdam: ePBS, block-level access lists) is **not**
  on mainnet: it runs on Sepolia since 2026-10-06, its Hoodi fork was postponed, mainnet is expected around January 2027.
  The fork after it is Hegotá (consensus-layer name Heze), with FOCIL as headliner. Later forks have placeholder names
  I*, J*, K*, L* on the "strawmap" (strawmap.org, version of 2026-11-02).
- Gloas changes the slot deadlines to fractions of the slot (attestations 25 %, aggregates and payload 50 %, payload
  timeliness votes 75 %). Quick slots (EIP-8198) were declined for Hegotá on 2026-11-12 because of post-quantum
  signatures. Fast payload broadcast (EIP-8411) became a candidate on 2026-10-29.

**Execution-layer network** (`el-networking.md`, `discord-el-networking-blobs-slots.md`)
- The `eth` specification is at eth/72: eth/69 (EIP-7642), eth/70 (partial receipts), eth/71 (block access lists),
  eth/72 (sparse blobpool, EIP-8070). **eth/73 has three competing drafts: EIP-8408, EIP-8437 and EIP-8479.** eth/70 is live on mainnet since May 2026. snap/2 (EIP-8189)
  replaces trie healing with block access lists. A new discv5 topic-discovery design was merged in June 2026 but is not
  deployed. RLPx cryptography is unchanged since Frontier in 2015 (EIP-8 and EIP-706 changed only encoding and compression); a QUIC transport draft exists (devp2p PR #276).

**Post-quantum consensus: two tracks** (`consensus-evolution.md`, `lean-consensus.md`, `discord-post-quantum.md`)
- *Track 1, lean consensus (2025-2026).* A clean-slate chain specified in `leanEthereum/leanSpec` (fork name `lstar`):
  4 s slots in 5 intervals of 800 ms, 3SF-mini finality, hash-based signatures, proof-based aggregation, a cut-down
  libp2p/QUIC/gossipsub network. Devnets pq-devnet-0 to pq-devnet-5 ran from 2025-10 to 2026-07. They never met the
  time budget (aggregation took seconds, not 800 ms). The spec has not changed since 2026-09-02.
- *Track 2, post-quantum on the beacon chain (autumn 2026).* The "pqai27" proposal wants post-quantum consensus in
  Hegotá. Two specification branches of `ethereum/consensus-specs` compete, both in `specs/_features/pq/`:
  - **PQ-Gasper** (branch `pq`, started 2026-11-10): keep Gasper, replace BLS by leanXMSS signatures (2,404 bytes) and
    STARK aggregation, 16 committees per slot, 4 sampled aggregators per committee, no sync committees.
  - **PQ-DC** (branch `pq-dc`, 2026-11-17): **decoupled consensus** (EIP-8453, its available chain is called
    Goldilocks) with post-quantum signatures: about 1,024 head votes per slot on the critical path, and a finality gadget
    in which every validator votes once per 8-slot round, off the critical path. Its commit message says the aggregation
    load of PQ-Gasper "looks infeasible within a slot".
  - The choice is open as of 2026-11-18. Related drafts: EIP-8292 (aggregator role), EIP-8483 (key registration).
- Chapters 28, 29, 30 and 31 must keep the two tracks apart and say which numbers come from which.

**Post-quantum cryptography** (`pq-signatures-aggregation.md`)
- Names changed over time: leanSig (generalised XMSS, Poseidon over KoalaBear, 52-byte key, 2,536-byte signature in
  leanSpec) and leanMultisig; since autumn 2026 **leanXMSS** and **leanVM** (binary fields, Keccak; 32-byte key,
  2,404-byte signature). EIP-8292 quotes a different instance of about 1.17 KiB. Say which instance each number belongs to.
- Aggregate proofs are a few hundred KiB (about 209 KiB for 1,400 signatures, about 303 KiB for a 16-to-1 recursion,
  hard bound 512 KiB in leanSpec). Folding was measured and is not preferred.
- Transactions: the choice is hash-based **leanSPHINCS** through frame transactions, with signatures aggregated in the
  mempool (EIP-8288); the ML-DSA precompile (EIP-8355) was declined for Hegotá (`pq-threat-roadmap-transport.md`).

**Transport and data** (`pq-threat-roadmap-transport.md`, `data-availability-networking.md`, `ethp2p.md`)
- Hybrid X25519MLKEM768 key exchange is negotiated on consensus-layer QUIC/TLS connections when both sides support it (an oral estimate at a core developers' call put this at about 80 % of the network; not a measurement); Noise over TCP and
  all of devp2p are still classical. The only concrete post-quantum RLPx design is the signature-free, KEM-based
  "Tectonic" proposal. No post-quantum signature fits the 300-byte ENR limit.
- PeerDAS as shipped is subnet sampling only (custody 4 of 128 columns, sample 8). Next: sparse blobpool (EIP-8070),
  cell-level dissemination with gossipsub partial messages, RowDAS (EIP-8371, declined for Hegotá in the meta EIP of 2026-11-17). Post-quantum data availability: EIP-8479
  draft (Merkle commitments plus a LeanDA proof).
- ethp2p: QUIC transport plus erasure-coded broadcast (Reed-Solomon and RLNC strategies); two lean clients ran it as an
  extra transport in July 2026; the strawmap places "ethp2p unification" in L*.

**The Discord channel named in the task** (`sources/discord/README.md`) was created on 2026-11-10, the day the `pq`
branch was started, and is newer than the public archive. Its content is not in the sources yet.

## Chapter briefs

Each brief lists: **Goal**, **Scope** (sections to cover), **Decisions** (each needs a decision box with a concrete
counterfactual), **Material** (notes files, experiments). Authors may reorder sections for teaching value and may add
decisions they find in the sources.

### 00 Preface: how to use this book
Goal: tell the reader what the book is, what it assumes, how it is organised, and how to read it (linear path, and
three shorter paths: "execution-layer engineer", "consensus-layer engineer", "post-quantum only"). Explain the status
labels, the decision boxes, the experiments folder, the sources folder, and the cut-off date (November 2026). Written
last.

### 01 The map: two networks, one chain
Goal: give the whole picture in one chapter so that every later chapter has a place.
Scope: what a node is (execution client + consensus client + validator client); the two peer-to-peer networks and the
Engine API between them; what travels (transactions, blocks, blobs/columns, attestations, aggregates, sync data) and
how often; one slot followed end to end at low resolution; the four constraints; the three eras (proof-of-work devp2p
2015-2022; the Merge and the libp2p beacon network 2020-2026; the lean / post-quantum era being designed now); the
fork calendar at a glance; the table "what a quantum computer breaks" as a preview; how the rest of the book is laid out.
Decisions: two separate networks instead of one (history, cost, the current wish to unify); many clients instead of
one reference implementation.
Material: all notes (overview level); `slot-timeline-block-pipeline.md` for the fork calendar.

### 02 Cryptography for network engineers
Goal: the minimum cryptography needed to read the rest, taught through what each primitive lets a network do.
Scope: hash functions (Keccak-256, SHA-256, Poseidon2 preview) and what collision/preimage resistance mean; Merkle trees
and proofs; digital signatures - ECDSA on secp256k1 (recoverable signatures, why Ethereum node IDs and addresses come
from them), BLS on BLS12-381 (aggregation with a worked intuition, proof of possession, why verification is slow but
aggregates are cheap); key agreement (ECDH), key derivation, authenticated encryption; KZG commitments in two pages
(what "commit to a polynomial, open at a point" gives a network); security levels in bits; a first look at what Shor's
and Grover's algorithms change (details in Chapter 25).
Decisions: secp256k1 for node identity (re-use of the account curve) vs Ed25519; BLS for consensus instead of ECDSA or
Schnorr (the aggregation argument with numbers); KZG instead of Merkle/FRI commitments for blobs (proof size vs
trusted setup vs quantum safety).
Material: `pq-signatures-aggregation.md` (size table), `pq-threat-roadmap-transport.md`, `experiments/hash-sigs`.

### 03 Encodings: RLP, SSZ, Protobuf, Snappy
Goal: read any Ethereum message on the wire.
Scope: why a canonical encoding matters for hashing and signatures; RLP rules with byte-level examples; SSZ (fixed vs
variable parts, offsets, bitlists, hash_tree_root and Merkle proofs, why light clients and proofs need it); where
Protobuf appears (libp2p control messages, gossipsub RPC frames) and varints; Snappy (block vs frame format, where each
is used, compression ratios); message size limits; the progressive move of the execution layer toward SSZ.
Decisions: SSZ instead of RLP or Protobuf for consensus objects; Snappy instead of no compression or zstd/gzip; keeping
RLP on the execution layer (cost of change) and the proposals to change it; `ssz_snappy` as the only encoding.
Material: `cl-networking.md`, `el-networking.md`, `experiments/wire-formats`.

### 04 Finding peers: overlays, Kademlia, Sybil and eclipse
Goal: the theory of discovery, before the Ethereum protocols.
Scope: overlay vs underlay; bootstrapping; unstructured vs structured overlays; Kademlia in full (XOR metric, k-buckets,
lookup, why long-lived nodes are preferred) with a hand-sized worked lookup; what Ethereum uses a DHT for (finding
random peers, not storing values) and what it does not; Sybil attacks and why identities must cost something or be
limited; eclipse attacks (the 2018-2019 attacks on Ethereum and the repairs); NAT and reachability basics.
Decisions: a Kademlia-like discovery instead of address gossip (Bitcoin) or trackers/central servers; node ID =
hash of public key (cheap IDs, so Sybil limits must come from elsewhere: IP limits, bonding, scoring).
Material: `p2p-foundations-attacks-alternatives.md`, `el-networking.md`, `experiments/kademlia-sim`.

### 05 Spreading messages: flooding, gossip, trees, coding
Goal: the theory of dissemination; the triangle of duplicates, latency and robustness.
Scope: the broadcast problem; flooding and its cost; epidemic theory (push, pull, push-pull, fan-out, O(log n) rounds);
spanning trees and why they are fast but fragile; hybrid designs (Plumtree, gossipsub's mesh plus lazy gossip);
announce-and-request; publish/subscribe and topics; set reconciliation; erasure coding and network coding as a way out
of the duplicate problem for large messages; what other chains do (Bitcoin compact blocks and Erlay, Solana Turbine)
and why Ethereum's constraints lead elsewhere.
Decisions: mesh gossip instead of flooding, a tree, or stake-weighted/leader-driven broadcast.
Material: `p2p-foundations-attacks-alternatives.md`, `experiments/gossip-sim`, `experiments/erasure-coding`.

### 06 Transports and secure channels
Goal: what happens between "I know your address" and "we exchange protocol messages".
Scope: TCP, UDP, QUIC (streams, head-of-line blocking, handshake round trips, connection migration); stream
multiplexing; what a secure channel must provide (confidentiality, integrity, peer authentication, forward secrecy);
the three handshake families used in Ethereum - ECIES-based (RLPx), Noise XX (libp2p), TLS 1.3 (QUIC) - compared
step by step with bytes and round trips; protocol negotiation; NAT traversal techniques in practice.
Decisions: encrypt peer-to-peer traffic of a public chain at all (why: identity, tamper resistance, traffic
fingerprinting; what it does not give); QUIC adoption on the consensus layer and why TCP stays.
Material: `el-networking.md`, `cl-networking.md`, `pq-threat-roadmap-transport.md`, `p2p-foundations-attacks-alternatives.md`.

### 07 Consensus basics for network engineers
Goal: the vocabulary of consensus that the network chapters need.
Scope: what agreement means; safety and liveness; synchrony, partial synchrony, asynchrony and the role of the message
delay bound; the one-third and one-half thresholds; longest-chain protocols versus BFT protocols with quorums;
the availability-finality dilemma and why Ethereum runs an available chain plus a finality gadget; accountable safety
and slashing; weak subjectivity; why network delay is a consensus parameter (a slot is a synchrony assumption).
Decisions: proof-of-stake with a very large validator set and low minimum stake (the origin of the aggregation
problem); dynamic availability plus finality instead of a pure BFT chain that halts.
Material: `consensus-evolution.md`.

### 08 Discovery on the execution layer: discv4, ENR, DNS, discv5
Goal: implement-level understanding of Ethereum node discovery.
Scope: node identity, enode URLs; discv4 packets, endpoint proof, expiration, lookups, weaknesses; Ethereum Node Records
(format, signature, sequence number, size limit, key/value pairs, the `eth` fork ID entry of EIP-2124); DNS discovery
(EIP-1459 trees); discv5 in full (packet masking, WHOAREYOU handshake and session keys, FINDNODE by distance, TALKREQ,
topic advertisement and why it never shipped); how clients use discovery in practice (peer selection, fork ID filter,
dial ratios); crawlers.
Decisions: UDP for discovery; endpoint proof; ENR as a signed, size-limited, extensible record; encrypting discovery
(discv5) and its cost; distance-based FINDNODE; fork ID in the record; keeping discv4 alive for years.
Material: `el-networking.md`, `discord-discovery-sync.md`, a Kademlia implementation note kept outside this repository,
`experiments/kademlia-sim`, `experiments/wire-formats`.

### 09 RLPx: the devp2p transport
Goal: follow an RLPx connection byte by byte and judge its design.
Scope: the handshake (auth and ack, ECIES, ephemeral keys, EIP-8 padding and forward compatibility), secret derivation,
framing and the unusual MAC, the `Hello` message and capability negotiation, message ID offsets, Snappy (EIP-706),
disconnect reasons, ping; known weaknesses and the long list of things people wanted to change; why it was never
replaced (so far).
Decisions: a custom transport instead of TLS in 2014-2015; capabilities multiplexed by message ID instead of streams;
no real multiplexing (and what that cost); EIP-8 forward compatibility.
Material: `el-networking.md`, `pq-threat-roadmap-transport.md` (PQ handshake proposal, detailed in Chapter 38).

### 10 The `eth` protocol, version by version
Goal: know every message of the execution-layer wire protocol and why each version changed.
Scope: `Status` and the handshake checks; the pre-Merge block propagation messages and their removal; headers, bodies,
receipts; transactions and announcements; request IDs; the full version history from eth/62 to the current and proposed
versions (eth/69 and later: exact content per the notes, including the EIPs behind eth/70, eth/71, eth/72 and eth/73);
the companion capabilities (`snap`, and the abandoned `les`, `pip`, `wit`); how version negotiation and rollout work
across clients.
Decisions: announce-then-fetch for transactions; request IDs; removing `GetNodeData`; removing total difficulty and
bloom filters after the Merge; history ranges in `Status`; one growing `eth` capability versus many small capabilities.
Material: `el-networking.md`, `discord-el-networking-blobs-slots.md`.

### 11 Transactions and blobs in the pool
Goal: understand transaction dissemination as a distributed system with its own attackers.
Scope: what the pool is for; admission and replacement rules that exist for network reasons (price bump, nonce gaps,
per-account limits); propagation rules (full broadcast to a subset, announcements to the rest, fetch scheduling);
blob transactions (never pushed in full, the sidecar, the blob pool); what PeerDAS changed (cell proofs in the pool,
`getBlobs`); the sparse blobpool (EIP-8070) and cell requests (EIP-8408 / eth/73); private order flow and what it does
to the public pool; origin privacy; encrypted mempools in one page.
Decisions: a public gossip pool instead of direct submission to block producers; never broadcasting blobs in full;
sampling blobs in the pool instead of full replication.
Material: `el-networking.md`, `discord-el-networking-blobs-slots.md`, `data-availability-networking.md`, `experiments/gossip-sim`.

### 12 Synchronisation and history: full, fast, snap, expiry, Portal
Goal: explain how a new node catches up, and what "the network stores history" means today.
Scope: full sync; fast sync and its failure mode; snap sync (ranges, proofs, healing) with numbers; what the Merge
changed (the consensus client drives sync; optimistic sync); checkpoint-style starts; history expiry (EIP-4444, era
files) and what replaced peer-to-peer history serving; the Portal network (design, why it struggled, status);
state sync ideas based on block access lists.
Decisions: snap sync over fast sync; dropping pre-Merge history from the peer-to-peer network; out-of-band history
distribution versus a dedicated DHT network.
Material: `el-networking.md`, `discord-discovery-sync.md`.

### 13 The Merge and the Engine API
Goal: understand the seam between the two networks.
Scope: what was on the execution-layer network before the Merge and what moved to the consensus layer; the Engine API
calls and when they happen in a slot; blobs across the seam (`getBlobs`); why the two layers kept separate networks;
what a unified network would need.
Decisions: re-using the proof-of-work clients as execution engines under a new consensus network (minimal change)
instead of one integrated client and network; an authenticated local RPC between the two.
Material: `el-networking.md`, `slot-timeline-block-pipeline.md`.

### 14 Gasper I: slots, committees, votes, LMD-GHOST
Goal: know exactly which consensus messages exist and why, so the network chapters have their payload.
Scope: slots and epochs; the validator set and the 32 ETH unit; committees and shuffling; what an attestation says
(source, target, head); the LMD-GHOST fork choice with worked examples; why "latest message"; why one vote per
validator per epoch; block proposal; the first look at aggregation as a need.
Decisions: GHOST instead of longest chain; every validator votes every epoch (instead of sampling a small committee);
epochs of 32 slots; 12-second slots.
Material: `consensus-evolution.md`, `cl-networking.md`.

### 15 Gasper II: Casper FFG, finality, attacks and repairs
Goal: understand finality and the fragile interface between the two halves of Gasper.
Scope: checkpoints, justification, finalization, the two slashing conditions, accountable safety, inactivity leak;
how FFG votes ride inside attestations; the attacks (balancing, bouncing, ex-ante and ex-post reorgs, others) each
with the repair (proposer boost, equivocation handling, unrealized justification, view-merge ideas, late-block reorgs);
why finality takes about 13 minutes; what all this demands from the network (timeliness assumptions).
Decisions: finality gadget on top of an available chain; proposer boost and its weight; accepting about 13 minutes to
finality in exchange for a very large validator set.
Material: `consensus-evolution.md`.

### 16 The slot as a schedule: deadlines, timing games, ePBS, FOCIL, shorter slots
Goal: see the slot as a network time budget, today and in the next forks.
Scope: today's 12-second slot with its deadlines; measured propagation; block size limits and gas limit growth;
MEV-Boost and relays as a second, private network; timing games; ePBS (EIP-7732) and the payload timeliness committee;
block access lists and payload size; FOCIL (EIP-7805); shorter slots (EIP-7782), quick slots (EIP-8198), fast payloads
(EIP-8411) - exact content per the notes; execution proofs on the wire; the physical limits (latency between
continents, hops, bandwidth).
Decisions: 4-second attestation deadline; enshrining proposer-builder separation; how far the slot can shrink.
Material: `slot-timeline-block-pipeline.md`, `discord-el-networking-blobs-slots.md`, `consensus-evolution.md`.

### 17 libp2p as Ethereum uses it
Goal: know the consensus-layer stack below gossip, and why each layer was chosen.
Scope: what libp2p is; peer IDs and multiaddresses; transports (TCP, QUIC); the security handshake (Noise XX, the
identity binding), stream multiplexers (mplex, yamux), multistream-select negotiation, identify; connection setup cost
in round trips; what Ethereum does not use from libp2p (DHT, relay, pubsub signing); implementations per client.
Decisions: libp2p instead of extending devp2p or writing a new stack (2018-2019); Noise instead of SecIO or TLS;
yamux/mplex; QUIC later; disabling libp2p message signing in gossipsub.
Material: `cl-networking.md`, `discord-cl-networking.md`.

### 18 Discovery and peer management on the consensus layer
Goal: understand how a beacon node finds the right peers for its duties.
Scope: discv5 on the consensus layer; ENR fields (`eth2`, `attnets`, `syncnets`, `cgc`, `nfd`, QUIC ports); fork digest;
finding subnet peers; peer limits, peer scoring at the client level, connection pruning; bootnodes; NAT issues;
network crawls and what they show (node counts, client shares).
Decisions: re-using discv5 instead of the libp2p DHT; advertising subnets in the ENR instead of topic discovery;
custody advertisement.
Material: `cl-networking.md`, `discord-cl-networking.md`, `discord-discovery-sync.md`, `data-availability-networking.md`.

### 19 Gossipsub I: the mesh
Goal: implement-level understanding of gossipsub as used by Ethereum.
Scope: topics and subscriptions; the mesh and its degree bounds; heartbeat; GRAFT and PRUNE; fan-out; the lazy gossip
path (IHAVE/IWANT) and the message cache; message IDs as Ethereum defines them; validation before forwarding and the
three results; flood publishing; all parameters with Ethereum's values and reasons; a message followed hop by hop;
the measured cost (duplicates, bandwidth).
Decisions: D = 8; content-based message IDs; validate-then-forward; no message signing; one topic per message type and
subnet; maximum message size.
Material: `cl-networking.md`, `discord-cl-networking.md`, `experiments/gossip-sim`.

### 20 Gossipsub II: scoring, attacks and evolution
Goal: understand the defences and the continuing redesign.
Scope: the attacks on a mesh (Sybil, eclipse, censorship, flash attacks); v1.1 defences (peer scoring P1-P7, peer
exchange, backoff, opportunistic grafting, flood publish) and how hard scoring is to tune in practice; v1.2 IDONTWANT;
later extensions (partial messages, choke proposals, batch publishing, v2.0 ideas); what measurements say; where
gossipsub stops being enough (large messages, a million small ones) - the bridge to Part V.
Decisions: scoring instead of identity-based admission; IDONTWANT instead of announce-first; extend gossipsub or replace it.
Material: `cl-networking.md`, `discord-cl-networking.md`, `p2p-foundations-attacks-alternatives.md`, `ethp2p.md`.

### 21 Attestations on the wire: subnets and BLS aggregation
Goal: the full arithmetic of how a million votes cross the network every epoch. This chapter is the "before" picture
for Chapter 28.
Scope: committees per slot; the 64 attestation subnets; unaggregated attestations; aggregator selection; the global
aggregate topic; inclusion in blocks; the changes of EIP-7549 and EIP-7251; long-lived subnets and the backbone;
sync committees; bytes and message counts per slot for a node and for the network; where the time goes in the slot;
what fails when aggregation is slow or subnets are thin.
Decisions: subnets plus aggregators instead of one global topic or direct sending to the proposer; 64 subnets; about
16 aggregators per committee; secret self-selection of aggregators; BLS aggregation as the foundation of all of it.
Material: `cl-networking.md`, `discord-cl-networking.md`, `consensus-evolution.md`, `experiments/attestation-bandwidth` (written together with Chapter 28; Chapter 21 has its own short script).

### 22 Request/response, sync and light clients
Goal: know the consensus-layer protocols that are not gossip.
Scope: the req/resp domain (protocol IDs, `ssz_snappy`, response codes, chunks, rate limits); every message per fork;
`Status` and the handshake; range sync and its problems; checkpoint sync and weak subjectivity; backfill; optimistic
sync; light client protocols; the limits on what peers must serve.
Decisions: request/response over libp2p streams instead of gossip or the DHT; checkpoint sync as the normal path
(social trust in a checkpoint); retention windows for blocks, blobs and columns.
Material: `cl-networking.md`, `discord-cl-networking.md`, `discord-discovery-sync.md`.

### 23 Blobs and data availability: from sidecars to PeerDAS and beyond
Goal: understand data availability as a networking problem and PeerDAS as its current answer.
Scope: the availability problem; EIP-4844 (blob transactions, sidecars, subnets, retention); erasure coding of blobs;
PeerDAS (EIP-7594): cells, columns, custody groups, subnets, sampling, reconstruction, validator custody, `getBlobs`;
blob-parameter-only forks; measured behaviour; the designs that lost (2D sampling over a DHT, SubnetDAS, peer sampling)
and the ones coming (sparse blobpool, cell-level dissemination with partial messages, FullDAS/2D, coded broadcast).
Decisions: sidecars separate from blocks; subnet-based custody instead of a DHT; 1D before 2D; node-ID-based custody;
reliance on the execution-layer pool for blobs.
Material: `data-availability-networking.md`, `discord-el-networking-blobs-slots.md`, `experiments/erasure-coding`.

### 24 Attacks, privacy and measurement
Goal: see both networks through the eyes of an attacker and of a measurer.
Scope: denial of service by message type; eclipse and Sybil at each layer; validator deanonymisation (the 2024 result
and its mechanism); proposer privacy and the abandoned secret leader election; transaction origin privacy; what was
proposed (Dandelion, mixnets, Tor) and why little shipped; how the networks are measured (crawlers, sentries, public
datasets) and the main numbers (node counts, client and geography distribution, bandwidth, propagation).
Decisions: no network-level anonymity in the base protocol; no stake-weighted peering.
Material: `p2p-foundations-attacks-alternatives.md`, `pq-threat-roadmap-transport.md`, `cl-networking.md`.

### 25 The quantum threat and Ethereum's exposure
Goal: an exact map of what breaks, when it might, and what the plan is.
Scope: Shor and Grover in plain terms; current resource estimates and expert timelines; forgery versus
harvest-now-decrypt-later, and which matters for a public chain and for its network; the exposure map of Ethereum,
mechanism by mechanism (accounts, validators, BLS aggregation, KZG, RLPx, discv5, ENR, libp2p Noise/TLS identities);
the candidate replacements at a glance; Ethereum's PQ roadmap (the EF PQ team, pq.ethereum.org, the strawmap, lean
Ethereum) with the fork sequence as planned.
Decisions: hash-based signatures as the long-term base instead of lattices; a clean-slate lean consensus instead of
patching the beacon chain; start now rather than wait for a clear quantum signal.
Material: `pq-threat-roadmap-transport.md`, `pq-signatures-aggregation.md`, `lean-consensus.md`, `discord-post-quantum.md`.

### 26 Hash-based signatures, from zero to leanSig
Goal: understand the signature scheme that replaces BLS well enough to reason about its sizes and its operational rules.
Scope: Lamport; Winternitz and the checksum; target-sum encodings; Merkle trees of one-time keys (XMSS); statefulness
and what it means for validators (key lifetime, slashing-like risks on state loss, key generation time); the generalised
XMSS of leanSig (hash function, field, parameters, sizes, timings); why a SNARK-friendly hash was chosen; comparison
with lattice signatures and stateless hash-based signatures.
Decisions: stateful hash-based instead of stateless (SPHINCS+) or lattice (Falcon, ML-DSA); Poseidon2 instead of
SHA-256/Keccak inside the signature; parameter choices trading signature size against proving cost.
Material: `pq-signatures-aggregation.md`, `experiments/hash-sigs`.

### 27 Aggregation without BLS: proofs of many signatures
Goal: understand how thousands of hash-based signatures become one object, and what that costs.
Scope: why algebraic aggregation is gone; aggregation as a proof ("I know valid signatures from these validators on
this message"); the proving stack (leanVM, the proof system, the hash) at the level a network engineer needs; proof
size, proving time, verification time as functions of the number of signatures; recursion (aggregating aggregates);
hardware assumptions; alternatives (folding, lattice-based aggregation, committee sampling).
Decisions: SNARK-based aggregation instead of sending individual signatures or shrinking the validator set; a minimal
purpose-built zkVM; recursion depth and aggregator roles.
Material: `pq-signatures-aggregation.md`, `lean-consensus.md`, `discord-post-quantum.md`.

### 28 The attestation pipeline, redesigned
Goal: the central networking chapter of the PQ era - redo the arithmetic of Chapter 21 with post-quantum objects.
Scope: the new objects and their sizes; the stages (sign, gossip on subnets, aggregate, re-aggregate, include);
bandwidth per node and per subnet for realistic validator counts; the time budget inside a short slot; who can be an
aggregator (hardware), how aggregators are chosen (EIP-8292), what happens when they fail or are attacked; gossip
parameters that must change; the options to reduce load (fewer validators voting per slot, rotating committees,
set reconciliation, coded dissemination).
Decisions: aggregator role and its incentives; subnet count and committee size; what goes on chain (proof vs bitfield
plus proof); validator-set size and voting frequency.
Material: `pq-signatures-aggregation.md`, `lean-consensus.md`, `discord-post-quantum.md`, `experiments/attestation-bandwidth` (written together with Chapter 28; Chapter 21 has its own short script).

### 29 Lean consensus: 3SF-mini and the lean chain
Goal: understand the lean consensus design as specified.
Scope: goals of lean Ethereum; what is kept from the beacon chain and what is removed; containers and state; the slot
and its intervals; 3SF-mini justification and finalization with worked examples; fork choice; validator duties;
how signatures and aggregation plug in; the devnet sequence; open design questions.
Decisions: 3SF-mini instead of Casper FFG epochs or full 3SF; short slots; simplifications (no committees at first,
small validator set on devnets) and when they must be revisited.
Material: `lean-consensus.md`, `consensus-evolution.md`, `discord-post-quantum.md`. (No fork-choice experiment exists: compute the worked examples by hand and check them.)

### 30 Lean networking: specification and devnets
Goal: know the lean network protocol as it is run today and what devnets taught.
Scope: the transport choices; gossip topics and parameters; req/resp; discovery and records; encodings; every
difference from the beacon-chain network with the reason; the interop history (which bugs, which fixes); client
implementations and their stacks; what is temporary.
Decisions: QUIC first; staying on libp2p/gossipsub for now versus ethp2p; topic layout for attestations and aggregates.
Material: `lean-consensus.md`, `discord-post-quantum.md`, `ethp2p.md`.

### 31 Roads to post-quantum finality: PQ-Gasper, PQ-DC and their relatives
Goal: compare the candidate consensus designs for the PQ era by what they demand from the network. This is the
chapter in which the book's three main threads (aggregation, time budget, decisions) meet; it must be exact.
Scope: the constraint (signatures per slot, aggregation latency); the research line that led here (single-slot
finality, Goldfish, RLMD-GHOST, 3SF, the "256 validators plus trailing finality" idea) in brief; **decoupled consensus
(EIP-8453)** in full: the available chain Goldilocks (head-vote committee, vote expiry, view-merge, fast and slow
locks), the finality gadget (rounds of 8 slots, heights, target/timeout/finality votes, slashing conditions), the
slot timing; **PQ-Gasper** (branch `pq`) in full: what is kept, what is removed, leaf indices for a stateful
signature, committees and sampled aggregators, the proof in the block, the VRF-style RANDAO replacement; **PQ-DC**
(branch `pq-dc`): what changes relative to both; the network load of each, derived step by step from the constants;
the arguments of each side in the November 2026 debate; the comparison table of all designs (votes per slot, sizes,
time to finality, fault assumptions, aggregation needs, status); one-round finality proposals and where they sit on
the strawmap; what is decided and what is open, and which measurements would settle it.
Decisions: coupled versus decoupled voting; PQ-Gasper versus PQ-DC for the first PQ fork; sampled aggregation
committees versus self-selection; removing sync committees; slot length versus post-quantum signatures.
Material: `consensus-evolution.md` (sections 3.4-3.10, decision records 4-8), `lean-consensus.md`,
`discord-post-quantum.md`, `sources/raw/consensus-evolution/` (spec branches, EIP-8453 draft, Cambridge slides, the
blog and forum posts of the debate), `slot-timeline-block-pipeline.md`.

### 32 ethp2p I: a network stack built for Ethereum
Goal: understand why a new stack is proposed and how it is structured.
Scope: the critique of libp2p plus gossipsub for Ethereum's workloads; design goals; the layers (transport, identity
and records, sessions, streams, protocol families, control plane); how protocols are negotiated; what is specified,
implemented, planned; other implementations; relation to lean clients and to the fork roadmap.
Decisions: a purpose-built stack instead of evolving libp2p; QUIC-only; what to keep from devp2p and libp2p.
Material: `ethp2p.md`.

### 33 ethp2p II: erasure-coded broadcast
Goal: understand coded broadcast well enough to evaluate the claims.
Scope: the broadcast abstraction; the Reed-Solomon strategy and the RLNC strategy step by step; chunk verification;
duplicate suppression and completion signals; the wire messages; simulation results from the project next to our own
small simulation; where coded broadcast helps (large messages, bandwidth-limited nodes) and where it does not
(small messages); interaction with data availability columns and with partial messages.
Decisions: Reed-Solomon versus RLNC; coded broadcast versus gossipsub with IDONTWANT and partial messages; chunk
authentication.
Material: `ethp2p.md`, `data-availability-networking.md`, `experiments/gossip-sim`, `experiments/erasure-coding`.

### 34 Waggle: a pubsub for objects made of pieces
Goal: understand what Waggle is (a framework for exchanging the pieces of an object), what it leaves out on purpose,
and how two Ethereum proposals put a dissemination policy on top of it.
Scope: why partial messages on gossipsub were felt to be a retrofit; the object model (object, pieces, piece
metadata, the view a node keeps of each peer); subscription by opening a stream, one stream per topic; the wire
messages; what the draft says about publishing and forwarding and what it leaves to the application (no mesh, no
scoring, opaque fields); stream priorities in QUIC; the review discussion on the pull request; prototypes. Then the
two bindings: EIP-8411 over Waggle (payload chunks: metadata with bit vectors, the push phase, announcements,
requests, timeouts, validation), compared step by step with the gossipsub text of EIP-8411 from Chapters 16 and 20;
EIP-8334 (bundled attestations) and its Waggle variant, where the pieces are votes. Framework versus policy: why "is
Waggle fast?" is the wrong question. Status, and who supports what.
Decisions: a new protocol instead of more gossipsub extensions; no stable mesh; scoring moved to the application;
opaque metadata; one stream per topic; the push-then-pull parameters of the payload binding; what the vote binding
pushes and what it announces.
Material: `waggle.md`, `cl-networking.md` (gossipsub extensions), `slot-timeline-block-pipeline.md` (EIP-8411),
`pq-vote-dissemination.md` (how the vote study rates Waggle).

### 35 Informed diffusion and SEACAST: push a little, ask for the rest
Goal: understand the most complete design for broadcasting large objects from a home connection, and how to read its
measurements.
Scope: the problem restated with a builder at home; the tiers from whole-message gossip to informed diffusion, one
mechanism at a time (forward chunks on arrival; announce and ask instead of blind pushes; erasure coding; then the
push budget, holdings, one ask at a time, a window sized to the uplink, rarest first, projection, paced gossip);
SEACAST's name and scope: sampled diffusion, interest versus duty, object types (payloads, columns, rows), bindings;
where the mechanisms come from (peer-to-peer streaming, BitTorrent, Plumtree, fountain codes, FullDAS); the
measurements against gossipsub, ECBroadcast (Chapter 33) and FullDAS, elasticity on thin uplinks, the lower bound,
and the caveats of each comparison; the specification that runs and the formal model (what is checked, what is
proved, which gaps were found); the relation to EIP-8411 and the pull request that adds Reed-Solomon coding to it;
what is open (source privacy, timers, limits).
Decisions: push a little and pull the rest, instead of pushing to everyone; holdings bitmaps instead of blind
duplicates and cancellation after the fact; one window per node instead of sending on every connection; coding
before diffusion; one protocol for broadcast and for sampling; an executable specification.
Material: `seacast-informed-diffusion.md`, `ethp2p.md`, `data-availability-networking.md`, `experiments/gossip-sim`.

### 36 Post-quantum votes on the wire: what the simulations found
Goal: know what was measured about carrying hash-based votes on today's network, why it fails on home connections,
and which ways out are on the table.
Scope: the load restated from Chapters 28 and 31 next to the study's own numbers; the dc-networking project; the
simulation set-up (nodes, client mix, the link classes of EIP-7870, loss, TCP); the pass rule and the results by
signatures per subnet; the failure mechanisms one by one, each with its evidence (uplink queues, expiry of queued
forwards, control messages behind data, TCP after loss and after idle, scoring); what one subnet needs from a node;
the avenues (more subnets or a validator cap, a two-tier mesh, a lower degree, votes straight to aggregators and the
privacy cost, builders as aggregators, longer slots, bundling with EIP-8334, a new broadcast such as the Waggle vote
binding of Chapter 34) and what each was shown to do; what this means for PQ-Gasper against PQ-DC; how to read a
simulation study (what is not modelled).
Decisions: keep subnets and shrink them, or change the dissemination protocol; everybody forwards, or home nodes as
leaves; broadcast, or direct delivery to aggregators; who aggregates.
Material: `pq-vote-dissemination.md`, `waggle.md`, `pq-signatures-aggregation.md`, `consensus-evolution.md`,
`experiments/attestation-bandwidth`.

### 37 Choosing the broadcast layer
Goal: put gossipsub with its extensions, ethp2p's coded broadcast, Waggle with its three bindings and SEACAST side
by side, so that the reader can make a choice, defend it, and say which evidence would change it.
Scope: the separate questions that the choice consists of (the carrier, the rules that say who sends what to whom,
the coding, the object: payload, blob columns, votes, aggregate proofs) and who decides each, where and when; each
candidate on one page; the candidates in tables with the same rows (the wire, the rules and constants, state,
validation and attacks, published measurements, implementations and maturity, what a client must build); the
comparisons that others ran in one harness, and the book's own model with all candidates on one network; the cost
for a home node; behaviour under attack; object by object; the recorded positions; what nobody has measured; how
to decide.
Decisions: one transport for everything or one per object type; push first or announce first; coded or uncoded
pieces; a framework with bindings or one protocol with a fixed policy; where the rules live; a gossipsub baseline
first or Waggle now; which commitment goes into the bid.
Material: `broadcast-choice.md`, `waggle.md`, `seacast-informed-diffusion.md`, `ethp2p.md`,
`pq-vote-dissemination.md`, `experiments/gossip-sim` (experiment `choice`).

### 38 Secure channels and node identity after elliptic curves
Goal: redo Chapters 6, 8, 9 and 17 for a world where ECDH and ECDSA are broken.
Scope: what an attacker with a quantum computer can do to each handshake (decrypt recorded traffic, impersonate a
node); post-quantum key encapsulation (ML-KEM) and hybrid key exchange; sizes and round trips; the signature-free
post-quantum RLPx proposal; TLS 1.3 / QUIC hybrid groups and their deployment; Noise with KEMs; node identity and the
ENR 300-byte limit versus post-quantum keys and signatures; discovery handshakes; what lean clients and ethp2p do
today; priorities (confidentiality of gossip matters less than authenticity of identities - and why).
Decisions: hybrid versus pure post-quantum key exchange; KEM-based authentication versus large signatures;
node IDs as hashes of large keys; when to migrate.
Material: `pq-threat-roadmap-transport.md`, `el-networking.md`, `cl-networking.md`, `ethp2p.md`. (No handshake experiment exists: derive sizes from the standard parameter sizes and show the arithmetic.)

### 39 Post-quantum transactions and the execution-layer network
Goal: understand what post-quantum accounts do to transaction dissemination.
Scope: candidate signature schemes for accounts and their sizes; account abstraction as the migration path (frame
transactions and related EIPs); effect on transaction size, pool memory, gossip bandwidth, block size; aggregation of
transaction signatures in blocks; exposed public keys and emergency plans; the leanSPHINCS competition.
Decisions: scheme agility through account abstraction versus one enshrined scheme; where verification happens.
Material: `pq-threat-roadmap-transport.md`, `pq-signatures-aggregation.md`, `discord-post-quantum.md`.

### 40 Data availability after KZG
Goal: understand why PeerDAS's commitments are not quantum-safe and what the replacements change for the network.
Scope: what KZG gives PeerDAS (small proofs per cell, cheap verification); hash-based alternatives and their costs
(proof size per cell, proving time); effects on column size, subnets, sampling and the blob pool; status of research.
Decisions: when to replace KZG; proof size versus sampling design.
Material: `data-availability-networking.md`, `pq-threat-roadmap-transport.md`.

### 41 Migration: changing the engine in flight
Goal: understand how a live network can move, and in what order.
Scope: what must change in which fork according to the roadmap; running old and new side by side (dual keys, a
validator key registry, two networks); the transition of the consensus chain (beacon chain to lean chain); client
work; failure and emergency scenarios; what can be done early and cheaply at the network level.
Decisions: big-bang fork versus staged migration; key registry design; order of protection (validators, accounts,
transport).
Material: `pq-threat-roadmap-transport.md`, `pq-signatures-aggregation.md`, `lean-consensus.md`, `consensus-evolution.md`.

### 42 The decision catalogue
Goal: all decision boxes of the book in one place, grouped by layer, each reduced to five lines, with chapter
references - so the reader can review the whole design space in one sitting. Compiled from the finished chapters.

### 43 Open problems and how to follow the research
Goal: the list of unsolved problems as of November 2026, each with the current positions; then a practical guide:
which calls, channels, forums and repositories to follow, how to read an EIP and a spec PR, how to take part.
Material: all notes, `sources/links.md`.

### 44 Laboratory: experiments you can run
Goal: a guided tour of `experiments/`: what each one shows, how to run it, exercises with expected results; plus
pointers to real tools (devnets, simulators, crawlers) named in the notes.

### 45 The hash functions in full: SHA-2, Keccak and SHA-3
Goal: the reader can implement SHA-256, SHA-512 and Keccak-f[1600] with all its modes from the chapter alone,
compute a small example by hand, and give the reason for every design choice. Content: vocabulary and family tree;
SHA-256 bit by bit (padding edge cases, σ/Σ, Ch/Maj, constants and their derivation, Davies-Meyer, Merkle-Damgård,
the "abc" example); SHA-224/384/512 and SHA-512/t; length extension, HMAC, HKDF; the sponge and Keccak-f[1600]
step by step; pad10*1 and the suffixes 0x01/0x06/0x1F/0x04; the instances (SHA-3, SHAKE, SP 800-185, TurboSHAKE,
KangarooTwelve); worked Keccak-256 of "" and "abc"; security (generic bounds, reduced-round attacks to December
2026, multi-target, quantum); cost (calls, cycles, instructions, proof systems, gas); where Ethereum uses each
function and why. Decisions: Merkle-Damgård for SHA-2; Keccak for SHA-3; 24 rounds; the domain suffix; the 2013
capacity dispute; Keccak-256 for the execution layer; SHA-256 for the consensus layer.
Material: `hash-functions.md`, `experiments/hash-functions/`.

### 46 discv5 in full, and topic discovery
Goal: the reader can implement discv5 (packets, handshake, sessions, messages, table, lookup) and TopDisc from the
chapter alone, follow a real handshake byte by byte, compute a TopDisc waiting time by hand, and give the reasons
and the open issues. Content: roles and state; the ENR fields the handshake needs; XOR and log distance, buckets,
liveness, endpoint learning, IP limits; masking, the static header, the three packet kinds, AES-GCM and its
associated data, nonces, sizes; the handshake with every KDF and signature input, worked byte by byte from the
specification's test vectors; messages, request IDs, timeouts; the lookup and its cost; security; versions v5.0,
v5.1 and the v5.2 draft. Then topic discovery: the problem and three designs; TopDisc in full (service tables,
registration, tickets, the waiting-time function, the IP tree, lower bounds, search, auxiliary ENRs, wire
messages, the ENR entry) as merged in June 2026 and as open PR #338 (December 2026) proposes to change it; the
parameters; the security analysis and the admission study; costs; use in Ethereum; the open pull requests.
Decisions: masking; WHOAREYOU challenge; FINDNODE by distance; not storing topics at the closest nodes; waiting
times and tickets; IP similarity; ad lifetime and cache size; adaptive search.
Material: `discv5-topic-discovery.md`, `experiments/discv5/`.

### Appendices
A Glossary (all "Terms introduced", merged and de-duplicated). B Timeline (forks, protocol versions, key research
posts). C Message catalogues (devp2p `eth`/`snap`, consensus-layer gossip topics and req/resp, lean topics).
D Parameters and constants. E EIP index (every EIP mentioned, with status and chapter). F Sources (annotated
bibliography; forums; repositories; calls). G The Discord record (what is in `sources/discord`, how to export a
channel, which channels to read for which topic).

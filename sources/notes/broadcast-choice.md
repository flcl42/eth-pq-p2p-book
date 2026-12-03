# Choosing how to spread large objects and PQ votes: gossipsub, ethp2p, Waggle, SEACAST

> **What remains open in this note (2026-12-02).** SEACAST Lite constants in 7.6 come from the earlier note, not
> re-read in the release text today. Some leansim SEACAST cells are not copied (marked "n/c"). The follow-up WOOF
> call of 2026-12-03 and PQ-CL #7 of 2026-12-04 come after this note.

Research note for a new chapter. Collected on **2026-12-02**. Every fact below was taken from a primary source
opened on 2026-12-02 unless it is marked otherwise. Marks used in this note:

- **[inference]** my own reading or arithmetic, not stated by any source;
- **[machine summary]** text written by an AI summariser or an agent (Magicians call summaries, forkcast summaries,
  the agent-written parts of `ethereum/dc-networking`), never quoted as anyone's words;
- **[earlier copy]** read from a copy saved before today, where the upstream head was checked today and found
  unchanged (the commit is given);
- **[not re-opened]** taken from an earlier note and not re-opened today; listed again in Section 11.

Copies of the primary sources first saved for this note are in `sources/raw/broadcast-choice/` (each starts with
its URL and the fetch date). Copies saved earlier and still current are in `sources/raw/waggle/`,
`sources/raw/seacast/`, `sources/raw/ethp2p/`. The baseline is the state recorded in `sources/notes/waggle.md`,
`sources/notes/seacast-informed-diffusion.md` and `sources/notes/ethp2p.md` (27 November 2026) and in Chapters 33-36
and 42.

## 1. Scope

The chapter compares four candidate ways of spreading objects that are too large, or too many, for today's
whole-message gossipsub:

1. **gossipsub and its extensions**: v1.1 as Ethereum runs it, IDONTWANT (v1.2), the Extensions control message
   (v1.3), the Partial Messages Extension (merged), choke, topic streams, v1.4, v2.0 (open);
2. **ethp2p's erasure-coded broadcast** (ECBroadcast; Reed-Solomon and RLNC strategies);
3. **Waggle** (libp2p/specs #732) with its Ethereum bindings: EIP-8411 on Waggle (EIPs #12671), the coded descriptor
   variant (EIPs #12674), EIP-8334 on Waggle (EIPs #11905), and the proof-pieces design called WOOF;
4. **informed diffusion / SEACAST** (cskiraly/seacast-spec, formerly informed-diffusion-spec) and its bindings.

Objects in scope: the execution payload (EIP-7732 envelope, EIP-8411 chunks), blob columns and cells (PeerDAS
partial columns), PQ votes and aggregates (single attestations of ~2.5 kB, leanVM aggregate proofs of
~200-300 kB) and the PQ block's proof.

Not in scope: discovery, secure channels, the content of PQ signatures (Chapters 26-27), sync.

## 2. What changed since 2026-11-27

"Checked" means I listed commits, comments and reviews after 2026-11-27T00:00Z on 2026-12-02.

### 2.1 Waggle (libp2p/specs #732) and its implementations

- **#732**: still open, head `9328b68` (text unchanged since 2026-08-06). Reviews now 31 (one more than the book's
  30). One new review comment after 27 November: cskiraly, 2026-11-30T00:31Z (comment 4733929404, line 50), on
  which end writes `ObjectPieces`:
  > "The implementations now split on this: - The subscriber opens the stream, writes `TopicSubscription` and then
  > only reads it; the other end writes `ObjectPieces` on it. sigp/waggle (`master`, and #2), go-waggle, nim-libp2p's
  > implementation (as described above) and bomanaps/js-libp2p `feat/waggle` do this. - Each side opens its own
  > stream for the topic and writes `TopicSubscription` and then its own `ObjectPieces` on it ... gattaca-com/pq-silver's
  > `seacast-waggle` branch does this ... Could the draft say which end writes `ObjectPieces`?"

  Still unanswered: vladimir-ea's 2026-11-25 question ("is that core protocol defined somewhere else?") and
  Nashatyrev's single-piece question. Copy: `libp2p-specs-pr732-comments-after-2026-11-24.md`.
- **sukunrt/go-waggle**: main `070f0112` (2026-12-01). The spec moved to `spec/waggle.md`; its only textual addition
  is a 2026-11-19 open question, "How to limit damage a single peer can do by sending too many garbage
  attestations?". A new file `spec/pq-data-per-topic.md` lists PQ object sizes taken from consensus-specs
  `pq@241e84f19` (SingleAttestation 2,509 B, which at this commit is the PQ-DC finality vote, while a PQ-Gasper
  SingleAttestation is 2,548 B: Chapters 28 and 31; HeadVoteMessage 3,477 B; SignedAggregateAndProof 303,018 B;
  SignedBeaconBlock 311,593-316,901 B; execution payload assumed 500,000 B; DataColumnSidecar 44,072 B).
  PR #1 (cskiraly, 2026-11-30) adds `WithOutboundSendStreams()`. Copies: `go-waggle-waggle-070f0112.md`,
  `go-waggle-pq-data-per-topic-070f0112.md`.
- **sigp/waggle** master `4a42568` unchanged; PR #2 open. **dknopik/waggle** `alternate-design` `f437548` unchanged.
- **dknopik/lighthouse** `waggle-eip-8411` now `1b890a93` (only merges from `unstable`; the Waggle payload code is
  unchanged since `5f71a08`). **sigp/lighthouse #10604** draft, open, updated 2026-12-02.
- **New implementations seen since 27 November**: bomanaps/js-libp2p `feat/waggle` (`873e0e4e`, 2026-11-29) and
  libp2p/js-libp2p PR #3743 "add waggle prepare build support"; iftech/nim-libp2p PR #3521 (2026-11-25, tests of
  request-based recovery); lambdaclass/ethlambda PR #940 (pablodeymo, 2026-11-27) "broadcast PQ aggregates over
  Waggle", which ports dknopik/waggle `f437548` and the Lighthouse rules (push 2, announce, request, timeout, window)
  and defines an `AggregateHeader` with a `proof_chunks_root` over 64 chunks; kamilsa/lighthouse
  `leanvm-proof-broadcast` (`4edcd335`, 2026-11-30, "Disseminate PQ aggregates over waggle as chunked proofs");
  gattaca-com/pq-silver `seacast-waggle` (8 commits, 2026-11-29 to 12-01: "seacast waggle", "single stream for waggle
  topic", "pull only feature", "striping fix", "configurable congestion thresholds"); the Waggle binding of
  cskiraly/seacast-go (below).
- **Devnet images**: the ethpandaops image builder lists `pq-devnet-0-waggle` (kamilsa/lighthouse@leanvm-proof-broadcast)
  and `pq-devnet-0-seacast` (cskiraly/prysm@seacast-devnet-clean, gattaca pq-silver@seacast-gossip).
  ethpandaops/pq-devnets mentions neither; pq-devnet-0 (launched 23 November 2026) runs consensus-specs
  `pq@2f43bc0f` on plain gossipsub. No results from either image were found.

### 2.2 EIPs binding a candidate

- **EIPs #12671** (EIP-8411 on Waggle, dknopik): draft, open, head `cb6bac6`; last activity 2026-11-27T02:32Z
  (dknopik's replies). Nothing after. Full thread copied: `eips-pr12671-comments-2026-12-02.md`.
- **EIPs #12674** (descriptor, Reed-Solomon; author cskiraly, stacked on dknopik's #12671): draft, head `c87a264`
  (2026-11-22), last update 2026-11-23.
  No change.
- **EIPs #11905** (EIP-8334 on Waggle, sukunrt): head `f7f0cfb`, last update 2026-11-03. No change.
- **EIPs #12706**: head `3063a526` (2026-11-23, "Add Vladimir Eatwell as co-author"). **#12535** unchanged
  (`b8abf437`).
- **EIP-8411 on master**: only commit `41ba25c` (2026-09-30). No change.
- **EIP-8081** (Hegotá meta): last commit `25b1952395` (2026-10-20); lists neither EIP-8411 nor EIP-8334.
- Forkcast (`495d23a`, 2026-12-02): EIP-8411 Proposed (ACDC 187, 2026-09-17) then Considered (ACDC 190,
  2026-10-29), champion Kamil Salakhiev; EIP-8334 Proposed (ACDC 183, 2026-07-23) then Considered (ACDC 190),
  champion Sukun. No later status.
- The "Fast leanVM Proof Broadcast" draft EIP named in ethlambda #940 is not in the EIPs repository; it exists as
  Kamil's HackMD (notes.ethereum.org/@kamilsa/rk_I4TMJme, created 2026-11-23), linked by him on PQ-CL #4 chat.

### 2.3 SEACAST

- **Releases**: none after `v0.13.0-rc.1` (tags: v0.13.0-rc.1, v0.12.0, ...). No issues or PRs on the repository.
- **main `cda2a27` (2026-11-30)** now has a changelog section "After v0.13.0-rc.1 — not yet released" with rule
  changes (the book says main changes no rule):
  - a new lower bound on `MAX_PENDING_GROUPS`;
  - `seacast.md`: the window's first writer is woken after a discard (replaces §4.11 "Open");
  - any queued entry wakes the peer's writer (Lite §7.2);
  - a connection close may count as a window timeout (§4.7/§5.1);
  - `MAX_SEGMENT_SIZE` equals the payload type's `MAX_CHUNK_SIZE` (`seacast.md` §6.3);
  - BCP 14 keywords; rationale split into separate files;
  - "Three passages no longer say that gossipsub or its Partial Messages Extension is the deployed path";
  - push degree: "Each node sets `R` within its bound ... reference value, 2 ... This document gives no degree by
    size and no key for one" (replaces "should be keyed on K"; change made in `3ec1ecd`, 2026-11-26);
  - Lite §5.1 now reads "The source pushes each chunk to `R` peers (§8.3)";
  - `GUARD_GRACE` 200 ms gets clock-start text and "The measured runs recorded demotions of honest peers at 200 ms".
  The `seacast-lite.md` header still says "DRAFT v0.13.0-rc.1, 2026-11-25".
- **Branch `pq-block-type` (`aa302e0`, 2026-11-30)**: a draft object type §1.7, "The post-quantum block's proof":
  header = the signed block with an empty proof, plus the proof data root and length; slices of `UNIT` bytes, each
  with a branch to the data root; no erasure code ("a coded form is open"); one group per slot and proposer; header
  on the urgent lane once per link; recovery fetches the whole block; proposer push degree open ("2 is currently
  recommended in this draft"); six open points, including bindings (the gossipsub binding cannot send the header to
  one link only).
- **New code**: cskiraly/seacast-go (created 2026-11-27; tags v0.1.0 2026-11-27 to v0.4.0 `d7a05cf9` 2026-12-01 and
  v0.5.0 `f0baa197`; `bindings/waggle` v0.1.0-v0.2.0, `bindings/stream` v0.1.0-v0.2.0, `bindings/gossipsub` v0.1.0 in
  a go-libp2p-pubsub fork). README: follows `seacast.md` at v0.12.0 plus commit `764031b`; the Waggle binding is
  "experimental ... go-waggle's API limits its recovery from a failed write"; "This is research code"; LGPL-3.0.
  Copy: `seacast-go-README-9ba782c6.md`. Also cskiraly/go-waggle (fork, 2026-11-30); satushh/seacast-toy
  (2026-11-26/30, "advanced simulator with every SEACAST card"); cskiraly/prysm `seacast-devnet-clean` `eb30ffca`
  (2026-11-30) and cskiraly/prysm PR #1 "pq devnet 1 aggregates"; pq-silver `seacast-waggle` and `seacast-gossip`.
- **ethresear.ch**: topic 26167 still 3 posts (last 2026-11-26); 26025, 26151, 26070, 26263, 26236 no new replies;
  26264 last post 2026-11-23; no new topics in the networking category after 2026-11-19.
- **Living post** notes.ethereum.org/@cskiraly/seacast: still "Version 3" (26 November). Copy:
  `hm-seacast-living-v3.md`.
- **Independent runs**: kamilsa/leansim ran an implementation of SEACAST v0.12.0 (tier 4, Waggle binding) on 200 kB
  proofs from 2026-11-24 and removed it on 2026-12-01 (Section 4.13). kamilsa/leansim PR #3 "add seacast node"
  (vladimir-ea, opened 2026-12-01T23:43Z, based on seacast-rs) proposes to put it back.

### 2.4 ethp2p

- main `63111f76` unchanged since 2026-10-19; latest PR #29; issues #7, #12, #19, #20 open and unchanged. The
  repository's `pushed_at` is 2026-11-30, but no visible branch changed (unexplained). No reply to SEACAST's
  comparison was found.

### 2.5 ethereum/dc-networking

- `5254f1a` -> `2736814` (2026-11-30). New: `properties/` (attestation-broadcast.md, aggregation-broadcast.md, with
  formal Lean); `research/pq-aggregation/` (agent-written, provenance "agent"), including blob-propagation
  arithmetic and "Weave" draft v0 (2026-11-30), an aggregation design on gossip topics
  `attestation_aggregate_{subnet_id}` / `attestation_aggregate`. No new broadcast simulation runs. Copies:
  `dc-networking-2736814-*.md`.

### 2.6 gossipsub (libp2p/specs) and consensus-specs

- **libp2p/specs master `6c9c2dcc` (2026-12-01)**. Recent merges are clarifications by tcoratger: #753
  (2026-11-23, flood publish at the threshold), #745/#746 (2026-11-20; Partial Messages SubOpts names; v1.3 protocol
  ID typo), #754 (2026-11-30, RPC length-prefixed with uvarint), #755 (2026-11-30, do not forward back to the
  source or sender), #756 (2026-11-30, names `MaxIHaveMessages` 10, `MaxIHaveLength` 5000, `GossipRetransmission`
  3). None changes the protocol's behaviour for this choice [inference].
- Open and unchanged since 27 November: #729 topic streams (updated 2026-11-12), #737 (2026-09-08), #681 choke
  (2025-07-14), #654 v1.4 (2026-02-24), #653 v2.0 (2026-08-27), #720 design doc (2026-05-18).
  `implementation-status.md` is stale (lists v1.3 as alpha, Partial Messages only as a Go PR).
- **consensus-specs dev `a0d94fd` (2026-12-01)**: partial columns in `specs/fulu/partial-columns` and
  `specs/gloas/partial-columns` (from #4558, merged 2026-03-25). #5835 (2026-11-16) restored the Gloas group-ID
  version byte `0x01`: "Lighthouse and Prysm use `0x01` for Gloas, Nimbus uses `0x00`, and each ignores the other's
  Gloas partial messages". #5844/#5845 (2026-11-20). phase0 still `/meshsub/1.1.0`, D=8, D_low 6, D_high 12,
  D_lazy 6, heartbeat 0.7 s, fanout_ttl 60 s, mcache_len 6, mcache_gossip 3; no IDONTWANT anywhere in
  consensus-specs. Heze p2p has no payload-chunk binding.
- **consensus-specs #5820** (wemeetagain; payload root in the bid, drop the envelope signature) was **closed
  unmerged on 2026-11-26**.
- **consensus-specs #5464** (sukunrt, EIP-8334 bundled attestations): open, last activity 2026-09-15. Prysm #17210
  draft (2026-07-21).
- **`pq` branch** head `66f143ec8` (2026-12-01). EIP-8453 (decoupled consensus) was added on `pq` in `241e84f19`
  (2026-11-29) and #5896 (2026-11-30); its p2p file says of `attestation_aggregate`: "*TODO*: Specify this topic".
  Everything on `pq` uses gossipsub. `pq-dc` is still `bde2349`.
- **fjl/network-specs** `eae96c60` (2026-11-26): no broadcast directory; `consensus/beacon-draft07-heze.md` contains
  partial columns; `transport/libp2p.md` lists `/meshsub/1.1.0` as MUST.

### 2.7 Forks and calls

- Ethereum Magicians t/30522 (jihoonsong, 2026-11-26): "we're rescoping Hegotá"; a PQ Gasper devnet "gives us a place
  to prototype future p2p changes such as Waggle, SEACAST and fast proof broadcast"; proposes to keep FOCIL in Hegotá,
  run PQ DC in parallel and do PQ preregistration first.
- P2P networking call #12 (ethereum/pm #2326) was held on 2026-12-02 at 09:00 UTC. Agenda: "– Silver p2p (Vlad) –
  PQ proofs broadcast: WOOF (Kamil) – PQ simulations with gossipsub (Sukun) – SEACAST (Csaba)". Artifacts appeared
  around 12:06 UTC (forkcast `12987333`; recording https://youtu.be/1glZeY1ocuE; Magicians t/30557 has only the automatic agenda post, no summary:
  `calls/p2p-2026-12-02_012-status.md`; the machine summary is forkcast's `tldr.json`).
  Outcome: no objection to building the PQ proof protocol on Waggle rather than gossipsub, under the name WOOF; the
  technique set is to be chosen on a follow-up call on 2026-12-03 and brought to PQ-CL #7 on 2026-12-04; the SEACAST
  item was not reached (Section 5.2).
- Kamil's "Fast leanVM Proof Broadcast" draft EIP (WOOF) is a HackMD dated 2026-11-23 (Section 7.5).
- Upcoming: follow-up WOOF call (2026-12-03), PQ-CL breakout #7 (pm #2333, 2026-12-04), ACDE #250 (pm #2316,
  2026-12-03), ACDC #193 (pm #2322, 2026-12-10).
- Call records: Section 5.2.

## 3. What exactly must be chosen

### 3.1 The decisions on the table, by object

| Object | Today (spec) | Open proposals | Fork / track | Who decides | Forum | Deadline |
|---|---|---|---|---|---|---|
| Execution payload (ePBS envelope) | one gossipsub message on `execution_payload` (EIP-7732, Gloas) | EIP-8411 chunks on gossipsub (master); on Waggle (#12671); with RS descriptor (#12674); SEACAST Tier 3/4 as schedule (cskiraly, #12671 comment) | Hegotá; EIP-8411 "Considered" since ACDC 190 (2026-10-29) | ACDC (inclusion); EIP authors and client teams (wire) | ACDC, P2P calls, EIPs PRs | none published; Hegotá is being rescoped (Magicians t/30522) |
| Blob columns / cells | gossipsub `data_column_sidecar` + Partial Messages for cells (Fulu/Gloas partial-columns) | SEACAST as cell schedule ("a use of SEACAST, not a rival" [machine summary], dc-networking) | deployed path; changes per fork | consensus-specs maintainers, client teams | consensus-specs PRs, PeerDAS calls | none |
| Bundled attestations (EIP-8334) | not specified | partial messages variant (consensus-specs #5464); Waggle variant (#11905) | Hegotá; "Considered" since ACDC 190 | same | same | none |
| PQ single votes (~2.5 kB) | gossipsub subnets on `pq` | Waggle (go-waggle size tables; EIP-8334 Waggle variant); no SEACAST binding for single votes found | PQ devnets (pq-devnet-0, ...) | PQ-CL breakout | PQ-CL calls | devnet cadence |
| PQ aggregates (~200-300 kB) | gossipsub; `attestation_aggregate` "*TODO*" in EIP-8453 | WOOF (leansim, kamilsa/lighthouse, ethlambda #940); SEACAST; announce-and-pull; gossipsub whole | PQ devnets; images `pq-devnet-0-waggle` / `-seacast` | PQ-CL breakout, P2P calls | P2P #12 (2026-12-02): Waggle, name WOOF, no objection; techniques open | WOOF v1 techniques 2026-12-03, spec to PQ-CL #7 2026-12-04 [machine summary targets]; devnet "this week, or maybe latest next week" (Kamil) |
| PQ block proof | whole block on gossipsub | SEACAST `pq-block-type` draft (2026-11-30) | PQ track | — | — | none |

Only the PQ proof protocol has dates (from the P2P #12 machine summary and Kamil's words on the call). The payload
choice is tied to the Hegotá scope review at ACDC #193 (2026-12-10; Ben Edgington, ACDC #192); the PQ Gasper vs DC
choice, which decides which vote objects exist, has Justin Traglia's proposed deadline "end of January" (PQ-CL #6).

### 3.2 Do the candidates exclude each other?

They are on different layers and can be stacked, with two real conflicts [inference, from the sources below]:

- **Carrier vs schedule.** Waggle is a carrier (streams, topic subscription, opaque metadata and pieces); EIP-8411's
  bindings and SEACAST are schedules (what to push, announce and request). cskiraly, EIPs #12671, 2026-11-19: "As
  agreed, Waggle fits EIP-8411 well as its low-level transport, but I don't think it fits as protocol logic"; "I
  agree with Waggle as the transport, not with the dissemination logic this PR puts on it." SEACAST's living post:
  "SEACAST is not bound to gossipsub ... Its bindings carry them on a libp2p stream of their own, on Waggle, on
  gossipsub's wire with or without gossipsub's Partial Messages Extension ..., and, as a draft, on native QUIC.
  Another transport needs only another binding."
- **#12674 invites SEACAST mechanisms**: "Leaving them to nodes lets clients adopt better scheduling one release at
  a time, without a fork and without waiting for their peers, for example mechanisms of SEACAST such as a push budget
  that shrinks as peers come to hold a chunk, or sending first the chunk the fewest peers hold."
- **Conflict 1, the commitment.** EIP-8411 commits to 64 plain chunks with a depth-6 Merkle tree; #12674 commits to a
  descriptor (plain or RS, 16 KiB chunks); SEACAST's payload type uses its own RS code and chunk ids; ethp2p uses its
  own preamble with SHA-256 hashes (builder signature planned). Whichever commitment goes into the bid fixes the
  chunking for everyone [inference].
- **Conflict 2, the transport.** ethp2p's broadcast runs on its own QUIC stack and handshake (`ethp2p_0`); Waggle
  and gossipsub run on libp2p connections. Running both means two stacks [inference; ethp2p note §3.5, not re-opened].
- dknopik, EIPs #12671, 2026-11-27: "Yes, waggle builds upon libp2p and does not care about the underlying
  transport".
- Aarsh, EIPs #12671, 2026-11-19: "I really think Waggle should get it's own EIP..." (asks to separate the carrier
  from the payload binding).
- cskiraly on the naming confusion (#12671, 2026-11-19): he distinguishes "two 'Waggles'": the libp2p carrier and
  the dissemination logic in #12671 (see copy for the full text).

## 4. Side-by-side matrix

Sources per cell are short keys; the key list is in Section 10. "n/s" = not specified; "n/p" = not published.

### 4.1 Problem, unit, wire

| Row | gossipsub (+IDONTWANT, Partial Messages) | ethp2p ECBroadcast | Waggle + EIP-8411 bindings | SEACAST (Lite / main) |
|---|---|---|---|---|
| Problem | general pubsub for whole messages; Partial Messages for app-defined parts [GS-PM] | broadcast of large objects with erasure coding, relays forward before reconstructing [EP-002] | pubsub for objects rebuilt piece by piece; schedule left to bindings [W732] | push-then-pull schedule for a coded object, home nodes [SC-L] |
| Unit and id | message, message-id 20 B (Ethereum); PM: group ID + app-defined parts [GS-PM] | session per object; chunk `ChunkIdent{index}` [EP-002] | object ID (32 B in #12674) + opaque `piecesMetadata`/`pieces` [W732, 12674] | group (object) and chunk; 56-byte ids [SC-L] |
| Wire messages | RPC (length-prefixed uvarint, #754): publish, IHAVE, IWANT, GRAFT, PRUNE, IDONTWANT (v1.2), Extensions (v1.3), PartialMessagesExtension{topicID, groupID, partialMessage, partsMetadata} [GS-PM] | preamble (num_data, num_parity, length, hashes, hash), session open/update (routing bitmaps), chunk [EP-002] | `TopicSubscription`, `ObjectPieces` [W732]; #12671/#12674: `ChunkMetadata{slot, have, request(, flags)}`, `PayloadChunk{index, chunk, proof}` [12671, 12674] | holdings bitmap, ask, chunk, promise; HAVE bitmaps can ride in IDONTWANT in the gossipsub binding [SC-L, SC-B] |
| Sizes | whole message; cells 2,048 B + 48 B proof (PeerDAS) [not re-opened] | default 16+16 shards; bench 16,384-B shards; preamble 256 × 32 B ≈ 8.7 KB at 2 MiB [EP] | EIP-8411: 64 chunks, 6 × 32-B proof; #12674: 16 KiB chunks, 11-level proof, max 2,048 chunks; WOOF: 64 × 3,125 B + 192-B path, 2,400-B root signature only while a peer may lack it [8411, 12674, LS] | `UNIT` 16 KiB, `MAX_CHUNKS` 256; RS GF(2^8) K=64, N=128 at 1 MiB; chunk ~11,661 B [SC-L, not re-opened values] |
| Streams / transports | one stream per peer per direction for all topics; TCP or QUIC (libp2p) [GS] | own QUIC stack `ethp2p_0`, unidirectional streams per session and chunk [EP] | per-topic libp2p streams; who writes `ObjectPieces` disputed (cskiraly 2026-11-30) [W732-c] | stream `/seacast/2.0.0`, Waggle, gossipsub (with/without PM), native QUIC draft [SC-B, HM] |

### 4.2 Rules, state, coding, validation

| Row | gossipsub | ethp2p | Waggle + bindings | SEACAST |
|---|---|---|---|---|
| Push / announce / request | push whole message to mesh (D=8) after validation; IHAVE to D_lazy=6 at heartbeat 0.7 s; IWANT pull; IDONTWANT cancels duplicates; PM: "SHOULD respond with only parts the peer" lacks; eager push optional [GS, GS-PM, CS] | origin sends all shards spread over peers; relay forwards each verified shard, at most `ForwardMultiplier` (4) successful sends per shard; bitmaps after `BitmapThreshold` (50 %, 0 in bench) [EP] | EIP-8411 master: forward every valid chunk immediately on gossipsub [8411]; #12671: push 2 peers during 250 ms, announce within 50 ms, request after 100 ms, 1 outstanding per peer, timeout 500 ms + 16 µs/B [12671]; #12674: same values, "a node MAY choose differently" [12674] | push to `R`=2 (fast 6 at ≥500 Mbps), IWANT window 200 ms, promise 400 ms, park 30 s, send window W = ceil(uplink × (112+20 ms)/CHUNK_BYTES), window timeout 500 ms, fan-in 2 [SC-L] |
| Per-peer / per-object state | mesh per topic, seen cache, mcache (6 windows), scores; PM: per-group parts metadata [GS, GS-PM] | session per object (TTL 5 min), per-peer havelists, in-flight handles [EP] | per payload: held chunks; per peer: chunks known held, whether it tracks [12674] | per group: holdings, asks, promises; per peer: window, parked state, card state [SC-L] |
| Coding, who encodes | none (PeerDAS cells coded by the block producer) [CS] | RS (klauspost v1.12.5, Leopard above 256 shards) or RLNC (Ristretto255, "patent-encumbered and not a candidate for deployment"); origin encodes [EP-004] | EIP-8411 and #12671: none; #12674: RS rate 1/2 (Leopard layout) chosen by builder per payload [12674] | RS rate 1/2 by the source; relays do not recode [SC-L] |
| Validation before forwarding | full app validation (ACCEPT/REJECT/IGNORE) [GS] | per chunk: SHA-256 against preamble; builder signature planned [EP] | per chunk: Merkle proof against bid root; #12674 adds descriptor and length checks, first-chunk-per-sender REJECT [8411, 12674] | per chunk against the object's commitment, given by the payload type [SC-L] |
| Attacks and counters | spam, eclipse, censorship -> scoring P1-P7, flood publish [GS] | invalid chunks: "The framework applies no penalty to a peer that sends an invalid chunk" (strategy's job) [EP, not re-opened] | garbage requests -> `MAX_REQUESTS_PER_PEER`; bad sets -> one reconstruction attempt, no penalty (#12674); "How to limit damage a single peer can do by sending too many garbage attestations?" open (go-waggle) [12674, GW] | guard card with `GUARD_GRACE` 200 ms; "The measured runs recorded demotions of honest peers at 200 ms" [SC-main] |
| Scoring | v1.1 scoring; partial columns: rate-limit the first-delivery reward [GS, CS-PC] | none in framework [EP] | none in Waggle; bindings say REJECT "SHOULD penalize" without a score function [W732, 12674] | n/s beyond guard and park [SC-L] |
| Thin uplink | whole message to D peers -> full transfer per hop | origin unlimited sends; relays bounded by multiplier [EP] | push budget 2 then pull, 1 outstanding per peer [12671] | window sized to the uplink [SC-L] |
| Origin privacy | n/s | n/s | n/s | addressed in SEACAST work (`hm_segmented-source-privacy.md` [earlier copy]) |

### 4.3 Evidence, maturity, cost

| Row | gossipsub | ethp2p | Waggle + bindings | SEACAST |
|---|---|---|---|---|
| Published measurements | leansim (whole proof, 3,713 hosts); cskiraly harness; ethp2p sim; ec-sim modes, no results [LS, HM, EC] | own sims (500 nodes, degree 10, 2 MiB × 2) [EP]; cskiraly harness (ECBroadcast 0.97 s, 3.7 MiB/node) [HM] | cskiraly harness on go-waggle (#12671 985 ms, #12674 938 ms) [12671-c]; leansim WOOF [LS] | cskiraly harness (556 ms tier 4); leansim SEACAST-on-Waggle (proofs) [12671-c, LS-S] |
| Same-harness comparisons | in all four sets below | cskiraly harness only | cskiraly harness; leansim | cskiraly harness; leansim (removed 2026-12-01) |
| Implementations | every client; PM in go/rust/nim libp2p; Gloas group-ID byte split (#5835) | Go reference only | go-waggle, sigp/waggle, dknopik/waggle, nim, js fork, ethlambda #940, kamilsa/lighthouse, dknopik/lighthouse | research Python spec sim, Prysm branch (non-public harness), seacast-go, pq-silver (Rust), seacast-rs, seacast-toy |
| Spec maturity (my count of lines / words / RFC 2119 keywords) | PM 284 / 1,815 / 24, merged; Fulu partial-columns 463 / 2,145 / 23 | `002` 723 / 4,556 / 30; `003` 243 / 1,604 / 0; `004` 233 / 1,577 / 0 | Waggle 105 / 1,396 / 23, open, 1A Working Draft; EIP-8411 203 / 1,727 / 22; #12671 352 / 4,424 / 52; #12674 651 / 9,637 / 69; EIP-8334 123 / 1,280 / 28 | Lite 2,003 / 22,938 / 26; main 3,115 / 39,801 / 35; bindings 852 / 10,085 / 21; release candidate |
| Open review comments | n/a | issues #7, #12, #19, #20 | #732: vladimir-ea, Nashatyrev, cskiraly (stream ends) unanswered | none on repo; four correctness points against #12671 (cskiraly) |
| Formal models | none found in this research | none found | none found | Quint/TLA+ model of Lite v0.5 ("found ten gaps ... Version 0.5 fixes eight") [HM]; dc-networking Lean properties for attestation/aggregation broadcast (not candidate-specific) [DC] |
| Build from today's gossipsub | nothing (whole); PM already being built | new QUIC stack, sessions, RS | Waggle protocol + per-object binding; no scoring | binding of choice + scheduler, windows, guard |
| Maintainers | libp2p specs maintainers | ethp2p team (raulk et al.) [not re-opened] | sukunrt (go-waggle, #732 author), dknopik (#12671), cskiraly (#12674), Kamil (EIP-8411 champion) | Csaba Kiraly (sole author) |

## 5. Positions

Exact words, with who, where and when. Machine summaries are marked and never quoted as anyone's words.

### 5.1 Written positions (GitHub, EIPs, posts, reports)

**Csaba Kiraly (SEACAST author)**

- EIPs #12671, 2026-11-19: "As agreed, Waggle fits EIP-8411 well as its low-level transport, but I don't think it
  fits as protocol logic." "I agree with Waggle as the transport, not with the dissemination logic this PR puts on
  it." He proposes "SEACAST Tier 3 with cards 7 to 11" as the recommended schedule and notes his own gap: "Tier 3
  pushes and announces within a mesh of about 8 peers, where this PR uses every connection; how nodes form such a
  set over Waggle is open."
- Same comment, on his evidence: a simulation table (100 nodes, all at home, 1 MiB, 10 seeds, go-waggle, 16
  connections): SEACAST tier 4 556 ms / 1.23 MiB; #12671 985 ms / 1.36 MiB; with #12674 938 ms / 1.49 MiB (99th
  percentile time, received bytes per node). "54 % of the chunks become valid at a node after its 250 ms push
  phase." Self-check: "If I've misread any of this PR's rules in our implementation, tell me and I'll rerun." The
  harness is not public.
- libp2p/specs #732, 2026-11-30 (stream ends; quoted in 2.1).
- Living post, Version 3 (26 November): "SEACAST is not bound to gossipsub." On Waggle: "Its draft leaves byte-level
  pacing unspecified, and it has no published results. SEACAST's Waggle binding carries SEACAST's message encoding in
  Waggle's frames and keeps SEACAST's own rules for what goes where." On specs: "Gossipsub's specification is prose
  ... ECBroadcast has prose specifications and Go code, and Waggle a draft specification and a prototype. In none of
  them does the text run as the protocol." Self-criticism in the same post: "**Most of SEACAST's mechanisms are not
  new on their own**"; "The simulator charges no time for coding"; the formal model "found ten gaps in delivery,
  promise handling and expiry ... Version 0.5 fixes eight of the ten."
- seacast-spec main (2026-11-30), on his own measurements: "The measured runs recorded demotions of honest peers at
  200 ms" (`GUARD_GRACE`). seacast-go README: "This is research code"; the Waggle binding is "experimental".
- ACDT #105 chat, 2026-11-30, on where rules live: "Versioning between networking spec and consensus spec should
  still be coupled. There are API reqs between the two." and "It is the way CL is using networking primitives which
  does not clearly belong here" (copy: `calls/acdt-2026-11-30_105-excerpts.md`).

**dknopik (author of #12671 and of the Lighthouse prototype)**

- Correction (2026-12-02): the next item quotes the text of EIPs #12674. Its author is Csaba Kiraly (`cskiraly`
  in `sources/raw/seacast/eips/pr12674.json`), who stacked it on dknopik's #12671; an earlier version of this note
  gave it to dknopik. Read these words as Kiraly's.
- EIPs #12674 text (head `c87a264`, author cskiraly): "**Why scheduling is left to nodes.** Whom a node pushes a chunk to, when it
  announces and whom it asks change neither what is valid nor what its peers must accept. Leaving them to nodes lets
  clients adopt better scheduling one release at a time, without a fork ..."; "There are no Waggle measurements for
  the schemes discussed here. The dissemination parameters were chosen for a fixed count of 64."
- EIPs #12671, 2026-11-27, replying on a constant: "Nothing specific, this was modified to match up with my
  prototype"; on transports: "Yes, waggle builds upon libp2p and does not care about the underlying transport".

**Aarsh (reviewer, EIPs #12671), 2026-11-19**: "I really think Waggle should get it's own EIP..."

**Kamil Salakhiev (EIP-8411 champion; leansim; WOOF)**

- leansim report, current (`8c91059d`, updated 1 December): "WOOF was fastest with one and two proofs per committee.
  With four, announce and pull took the lead (2.05 against 2.87 s) while sending 45% fewer bytes; WOOF kept the
  shorter tail in one of the two seeds and the only full coverage by 4 s in every run."
- leansim report with SEACAST (`1b172434`, last version before removal): "SEACAST trails WOOF in every case and
  seed"; self-limitation: "SEACAST was run with its reference constants; nothing was tuned for 200 kB proofs on this
  network. Several of them are sized for a 1 MiB payload (the window, the 200 ms ask window, the 400 ms promise)
  ... We have not run the sweep that would show which of these costs the time." Conclusion: "SEACAST as specified
  trails WOOF; it is the one to tune if erasure coding matters, for example against withholding producers, which
  none of these runs model." Simplifications: "the per-peer queue never refuses, card 16's guard, scoring and group
  expiry are left out".
- SEACAST was removed from the report on 2026-12-01 (commits `894fadf7`, `70632ad9`) with no reason in the commit
  messages or the report.

**vladimir-ea (Gattaca, pq-silver)**: kamilsa/leansim PR #3 "add seacast node", 2026-12-01: "the aggregate test has
all nodes forwarding 64 aggregates - ... in gossip aggregates get dropped ... if they do not add more votes"; "a/c
the migalabs presentation at Devon, 53% of node ips are in data centres" (an argument that leansim's home-heavy
network and forwarding rule disadvantage the protocols tested; my reading [inference]).

**Sukun (go-waggle, EIP-8334)**: ethereum/pm #2326, 2026-12-02T07:53Z: "PQ simulations with gossipsub, also including
seacast over gossipsub." "woff discussion. I'm confused about how announce and pull is working as good as
segmenting." go-waggle spec, open question added 2026-11-19: "How to limit damage a single peer can do by sending
too many garbage attestations?"

**Jihoon Song**: Ethereum Magicians t/30522, 2026-11-26: "we're rescoping Hegotá"; the PQ Gasper devnet "gives us a
place to prototype future p2p changes such as Waggle, SEACAST and fast proof broadcast". ACDC #192, 2026-11-26
(machine transcript): "PQGasper raises difficult questions, such as increasing hardware and bandwidth requirements,
whether to introduce an aggregate role, ... Which P2P changes to adopt, whether to remove sync committee."

**ethp2p authors**: integration draft (branch draft `005-integration-v2.md`, [earlier copy], not re-opened):
"Redundancy via routing needs duplicate tracking, control messages, and cancellation semantics. Redundancy via
coding needs none of them." RLNC spec `004` (main `63111f76`): "patent-encumbered and not a candidate for
deployment". No statement on Waggle or SEACAST found.

**ethereum/dc-networking** (`2736814`) [machine summary: agent-written, provenance "agent"]: blob propagation "It is
a use of SEACAST, not a rival"; "The block's proof ... SEACAST is the candidate there". `research/pq/README.md`
records "Also from ACDC #191: ... Csaba offered help on p2p and pointed to SEACAST" and a quote attributed to Potuz:
"We need POCs on the CL right now to see whether gossipsub is even viable" (not found in the ACDC #191 excerpts;
see 5.2).

### 5.2 Call records, 12 November to 2 December 2026

Source: forkcast artifacts (`495d23a`; P2P #12 at `12987333`), excerpts in `sources/raw/broadcast-choice/calls/`
(one file per call; P2P #12 artifacts in `calls/p2p-012/`). Transcripts are **machine transcripts**: words are often
mis-heard (my corrections in [brackets]); speaker labels on PQ-CL #1 are missing, so its speakers are inferred and
it is not quoted below. Times are cue start times. Quotes are verbatim from the transcript or chat; "tldr" and
"notes" lines are **[machine summary]**.

**P2P networking #12, 2026-12-02 (pm #2326; YouTube https://youtu.be/1glZeY1ocuE).** Published around 12:06 UTC
(forkcast `12987333` "sync: p2p 12"; Magicians t/30557 now has a machine summary and EIPsInsight notes).

- Kamil presented WOOF (00:41:39-00:50:15): "we can just split the proof message into 64 chunks, and then, yeah,
  [EIP-84]11 style, we just build the Merkle root on top"; "aggregator just signs this Merkle root, so no need to
  sign all the chunks"; push "to two random peers, and we're only pushing during first 250 milliseconds"; announce
  "every 50 milliseconds"; "Trying to request the rarest chunks first"; "if someone is not responding within 500
  milliseconds, then yeah, we [r]equest ... from someone else". On results: "surprisingly, actually, with announce and
  pull, results were not much worse"; "even announce and pull. Seems to be good enough, to be honest." On
  announce-and-pull without Waggle: a request-response protocol on raw libp2p streams means "additional multi-stream
  select And spend one RTT for that. Waggle doesn't have that".
- Kamil on WOOF vs SEACAST (00:52:49-00:53:57): "I think seacast has so many features, actually, I would say Woof is
  maybe ... a subset of features"; "I'm not doing [erasure coding] here, it's only segmentation"; "in seacast we have
  meshes ... Here ... we select ... two random peers ... peers with the shortest send buffer ... We don't have a
  thing called mesh." He used 50 connections per node (00:54:55).
- Csaba (00:54:07): "on the long line, I think we are converging ... on the selection of techniques that we want,
  there's convergence." On robustness (00:57:54): "by the time you add these things, you might get close to what['s
  in SEACAST] ... you will be adding complexity, I can guarantee that".
- Felix (Geth) (00:56:26): "One thing to compare in the simulations is maybe also the behavior in some kind of
  degraded network state".
- jxs (Waggle co-author, gossipsub maintainer) (01:03:38-01:10:47): "we're leaking a lot of unneeded details";
  "Waggle started after following the ... partial messages, learnings, and ... What we gathered from doing cell
  deltas ... acknowledging the fact that we needed segmentation"; "all these names now are just confusion X on top
  of Y. Y on top of Z"; (01:17:04) "seacast has contradictions in it, in the sense that you cannot say that it builds
  on top of gossip-sub, and also on top of Waggle ... You either want segmentation, or you don't want segmentation."
- Felix (01:12:15-01:19:04): "Waggle is not a full broadcasting protocol, it is more like a piece of infrastructure";
  "seacast is literally just a collection of techniques which can be applied on top of any kind of ... [transport]
  that supports streams"; "for the proofs ... it's gonna be, like, a different kind of protocol"; "I did a long review
  with Csaba last week about seacast ... When Csaba says you can put seacast on top of gossip Sub, he doesn't actually
  mean running Gossip Sub ... you can use the messages of gossi[psub]"; "Csaba is working right now on a more
  minimized spec ... And this optionality will, at some point, disappear." Csaba (01:19:14): "Yeah, yes."
- Csaba (01:20:41): "whether some technique can be applied or not depends on what API is exposed by the underlying
  layer ... until I have that kind of fixed point. I cannot [decide] ... I have to design around it".
- **Near-decision (01:23:28-01:23:47)**. Kamil: "I think we also had an agreement, at least in Mumbai, that, yeah, we
  want to build new protocols on top of Waggle. ... Anyone is against that?" No objection is recorded in the
  transcript. The tldr [machine summary] records: "No gossip-sub for PQ proof propagation; new protocols to be built
  on top of Waggle (reconfirming the Mumbai agreement)".
- Csaba (01:25:11): "Instead of trying to decide whether we're doing segmentation or not, we should really map out
  ... [fault] tolerance, withholding, similar attacks ... before deciding, because, we are just making calls too
  early". Kamil (01:25:36): "We need to start devnets this week, or maybe latest next week, with this proofs
  broadcast." (01:26:50): "We have to ... have decision by Friday."
- Felix (01:28:16-01:29:15): "for the proof aggregation, it will anyway become some kind of custom protocol ... let's
  just go with this ... WOOF thing, and then we can totally optimize it a bit later." Csaba (01:29:26): "it's a good
  approach to just say, this is the name, and we are figuring out the details of the protocol".
- Kev (01:33:01) checks the outcome: a protocol for proof propagation "that we're calling Woof ... whether it does
  seacast under the hood ... doesn't really matter. You're just gonna version it". Kamil (01:33:34): "we make a final
  decision about techniques that we have in this Woof protocol tomorrow"; (01:34:13) "It's not for mainnet,
  definitely"; Csaba (01:34:15): "Don't call it final." Kamil (01:34:24): "it's final for the devnet, for the upcoming
  devnet". Csaba (01:35:23): "WOOF is the name of the ... whatever the protocol we use for aggregating proofs".
- SEACAST's agenda item was not reached (01:36:29, Csaba: "I do want to present seacast").
- Chat: Mikhail Kalinin 00:54:25: "Announce and pull fits DC well where we really can trade latency for low bandwidth
  consumption"; 00:58:04 "it seems a good candidate for FG part, for AC part we need low latency"; Sukun 01:02:00 "22MB
  in 4s is pretty much full bw utilisation of that node which will interfere with other messages"; FLCL (Nethermind)
  01:09:12 "imho we need benchmarks and don't depend on the details of the specific stack"; vlad 01:25:26 "could we
  have a single spec for the different techniques? and then decide which to use when?"; Csaba 00:43:01 "We had a
  description of 8411 with Seacast even before we decided to include waggle as a lower layer."
- tldr action items [machine summary]: "Kamil to open PR in networking specs repo with WOOF spec description"; a
  follow-up call on 2026-12-03 "to compare simulation data (WOOF vs announce-and-pull vs segmented-announce-pull) and
  decide WOOF v1 techniques before Friday PQ CL call". Targets: "WOOF v1 technique decision — December 3, 2026";
  "WOOF v1 spec announced to PQ CL call — Friday, December 4, 2026". No such PR existed in ethereum/network-specs when
  checked (2026-12-02, after the call).

**PQ-CL breakout #2, 2026-11-18 (pm #2310).**
- Potuz 01:19:24: "It'd be nice to have the P2P crowd ... come up with a way of transporting that is just specially
  catered for aggregates and nothing else ... people are thinking of Waggle, or whatever it is, or probably [erasure]
  coding"; "I would want to have the fork as minimal as possible ... if we start piling too many changes, then I
  think DC would be already a better option."
- Kamil 01:20:19: "we have this 8411, we can introduce 8411 style propagation for blocks, for proofs. And we know
  already that we're introducing technical debt by doing that ... Are we okay with that, or not?" Potuz 01:20:51:
  "the payload is not an issue as of now ... if the payload becomes an issue, then we can talk about 8411. But it
  seems that aggregates are the problem that we need to solve".
- Potuz 01:22:14: "the minimal change would be ... without changing anything, with [gossipsub]. More invasive change
  would be ... do we go with Waggle?"; 01:32:53: "the aggregation broadcast algorithm is something that is a black box
  for us."
- Kamil (chat 01:24:02): "I agree we should do everything with gossipsub if possible as long as everyone is happy that
  we know already this will be deprecated in one of the future forks".
- Csaba 01:17:24: "You are not verifying the scaling properties in testnet". Kev 01:29:14 asked Csaba or Kamil to
  "write down this methodology"; Csaba 01:29:39: "I can lead on that."
- Mikhail 00:34:05: with gossipsub "the amplification factor is kind of 8 ... something more than 100 megabit per
  second."

**PQ-CL breakout #3, 2026-11-20 (pm #2313).**
- Kamil 00:27:06: gossipsub "Is a really bad fit here ... it's even slower than just naive announce and pull, at
  least in my simulations"; chat 00:21:18: "in my sims gossipsub is 15% slower and consumes 7 times more bandwidth than
  just naive announce and pull for proofs broacast".
- Csaba 00:30:46: "We just know that gossip sub is definitely slower in these large messages than anything else which
  we develop ... But I didn't learn whether it's enough or not." 00:34:53: "Waggle is giving a baseline ... and then
  on top of that, you have the protocols defined for each one of these. So when I'm speaking of seacast, I'm speaking
  of the protocol on top of Waggle". 00:39:15: "just implement Waggle, that just gives you a pipe."
- Barnabas (chat 00:36:03): "Can the networking team please make a decision here and just tell us whether or not we
  need to migrate to waggle?"
- Mikhail 00:43:16-00:49:47, presenting Anton Nashatyrev's simulation (16 subnets, ~800 thousand validators, 2
  aggregators per subnet, 200 kB aggregates, gossipsub with D=4): attesters receive the P99 aggregates "at 11. 70
  seconds into a slot"; "it's very likely that the PubSub protocol should be changed, and I don't know if it will
  give us much in this case." Csaba 00:58:10: "it has a factor of 2 to 3 bandwidth [reduction] in the new protocols."
- Anton (chat 01:15:40): "I've tried to vibecode SeaCast today ... simlation results with aggregates appeared to be
  worse than Gossip (D=4). I don't thinkl these are reliable results".

**PQ-CL breakout #4, 2026-11-24 (pm #2315).**
- Kamil 00:49:05-00:50:39: "this is not a seacast, it's just some parts of seacast ... how much of it we actually need
  to implement ... to get ... maybe 90% of the seacast performance"; "with Waggle and chunking approach, we receive 1.7
  duplicates per message. Comparing to gossip-sub, we receive approximately 7 ... around 4,000 peers and 32K
  validators." 00:57:39: "seacast doesn't specify how we, like, sign the messages ... We need a spec."
- Csaba 00:52:05: "seacast ... has four bindings ... I went with first implementing the gossip sub binding ... the
  underlying Waggle code is ... moving target"; "The implementation has its uglinesses, obviously, thanks to Claude".
- Chat: Potuz 00:58:29 "I like the spec that just doesn't make p2p changes unless absolutely necessary in the next
  fork"; Kamil 00:59:26 "We absolutely necessary need p2p changes"; Mikhail 01:01:27 "P2P changes as a prerequisite for
  PQ-Gasper sounds appealing to consider PQ-DC instead".

**PQ-CL breakout #5, 2026-11-27 (pm #2319).**
- Kamil 00:54:04: "I opened the seacast spec, it was just too huge ... At least for the proofs broadcast in my setup,
  it was not as efficient, and there are simpler approaches ... performance is either comparable or better."
- Kamil 00:56:30: "Honestly, I think everyone have a conclusion that gossip-sub is not good enough." Csaba 00:57:21:
  "I don't have the numbers to say that at the moment. I would expect it not to be good enough." Anton 00:58:44: "my
  current numbers are not that bad for gossip sub ... So, I wouldn't say it ... gossip-sub is, like, no way".
- jxs 00:59:52: "gossip sub baseline, it doesn't support chunking ... gossip-sub-partial messages, which we implemented
  cell deltas on, but then we moved into Waggle. So, I don't even think it makes sense to compare gossip-sub-baseline";
  chat 01:26:22: "if we are segmenting/chunking, it doesn't make sense to use Gossipsub, Gossipsub was created for full
  messages".
- Mikhail 01:02:57: "chunking the message for aggregates doesn't, look promising ... because ... we have this, seen
  superset rule ... the chunking actually makes this ... optimization useless".
- Kamil 01:07:44: "decisions should not only come from numbers ... we also should, like, consider implementation
  complexity". Csaba 01:07:00: different link modelling gives "30% of difference between two simulators."
- Kamil 01:18:15: "If you mean seacast on top of Waggle, there is no such thing"; Csaba 01:18:35: "That's only
  specified, but not yet implemented." vlad 01:18:56: "what is implemented is seacast over gossip. Which is implemented
  in Silver, and I believe in Prysm also".
- **Near-decision** (Kev 01:22:00, Barnabas 01:22:51): the next devnet adds segmented broadcast for aggregation proofs
  only: "Just the aggregation proofs are going to go into an alternative P2P stack, and everything else stays on
  gossip-sub." Which protocol was left open.
- Chat 01:24:23 raxhvl: "Woof - Waggle Proof"; Kamil 01:25:44: "love it. Lets call it woof".

**PQ-CL breakout #6, 2026-12-01 (pm #2321).**
- Mark (ethDreamer) 00:13:01: "the very first thing that we need to do on the next devnet is actually just get a
  baseline measurement with gossipsub. ... then say we add seacast ... we can tell if, like, the juice is worth the
  squeeze".
- Kamil 00:36:43: "with staggering approach, when we do simulations, even announce and pull works good enough ...
  from bandwidth consumption perspective, yeah, announce and pull was the best"; 00:38:39 (asked whether he has a
  SEACAST implementation): "Oh, I did seacast, it was slower, but yeah ... don't quote me on that". 00:49:01: "I think
  we had a consensus on the last call that we are not doing gossipsub". Potuz 00:49:15: "are we agreeing that it fits
  very poorly without having the simulations, with and without?"
- vlad 00:37:41: "big caveat is just local testing ... announce and pull the latency is ... a lot worse, and it gets
  worse the more hops you have ... it definitely reduces bandwidth use dramatically compared to gossip ... 50% to 80%
  less".
- Kev 00:41:54: "we're testing 3 different protocols, Announce and pull, a Woof, which is over Waggle for proofs, and
  then seacast over Waggle." Kamil 00:42:20: "Yeah, from my side, it's right."
- Potuz 00:51:41: "Teku took several years to change their networking stack ... if we're going to change the
  networking stack, it's going to be probably the ... worst part to test and to deploy ... it would be good to have the
  actual numbers"; chat 00:53:55: "whatever monster gossipsub is, it is what we have right now, if we can ship with
  gossipsub PQ we should".
- Csaba 00:53:08: "In my simulations, it's not really handling it ... home nodes ... gossipsub as it is defined today,
  in my simulations, is not making it ... it is overflowing into the next slot"; 00:50:45: "The gossipsub binding has
  compromises".
- Mark 00:55:09: "That's the whole point of pq-devnet-2 ... we need to get measurements well before we just start
  changing everything"; Justin Traglia 00:55:27: "only change ... drastic changes to networking, if they're necessary.
  Yeah, let's do pq-devnet-2 as soon as possible"; 01:12:26: "I think our deadline should be end of January" (PQ Gasper
  vs PQ-DC).
- Kamil 01:13:47: "for Woof, in theory, we can make it in a way that, just by simple configuration change, we turn it
  from segmented broadcast into announce and pull".
- Francesco Risitano (chat 00:49:48): "I don't think we should rush to decide on the protocol as it will likely evolve
  over time." Kev (chat 01:16:28): "for execution payload perhaps 8411 will be needed".
- Barnabas 01:18:21: "Could you still get, like, a follow-up on the networking decision, tomorrow?"; Kamil 01:18:37:
  "we'll discuss this extensively tomorrow on [P2P] call".

**ACDC #191 (2026-11-12), ACDC #192 (2026-11-26), ACDE #249 (2026-11-19), ACDT #105 (2026-11-30).** No discussion
of EIP-8411, EIP-8334, Waggle or SEACAST on any of them. Relevant lines: ACDC #191 chat, kingy: "I think p2p should be
better designed for erasure coded chunks of large objects (i.e. waggle) as part of PQ regardless"; Kamil: "we can
introduce some more 8411 (fast payload broadcast) style EIPs for other objects"; Csaba: "I often hear P2P is a big
unknown ... We do have a quite good understanding of what can be done on the performance side if we zoom out a little
bit from our limited (gossipsub) usage." The Potuz quote recorded in dc-networking ("We need POCs on the CL right now
to see whether gossipsub is even viable") was not found in the ACDC #191 excerpts; PQ-CL #1 chat has Potuz: "We want
to check if gossipsub and gasper will do it or not". ACDC #192: Ben Edgington 01:35:11: "We will come back to that in
two weeks' time, and try to make decisions about the whole, Heze Hegota scope"; Mikhail (chat): "We know very little
(almost nothing) about PQ-CL at the mainnet scale yet". ACDT #105: Felix: semantic networking changes "should go
through some kind of proposal process by opening an issue"; Csaba (chat): "Versioning between networking spec and
consensus spec should still be coupled."

**P2P networking #11, 2026-11-18 (pm #2302).** Kamil 01:35:17: "whether we want to switch to Waggle or not. I mean,
we kind of agreed on that. in Mumbai already. But then we had these PQ discussions, and now it seems like we need ...
to reconsider that ... the current status is the EIP is CFI, but ... we will reconsider the scope of the Hegota".
Felix 00:25:55: network-specs gets a "broadcast primitives" directory "tracking things like Waggle and [SEACAST]";
00:46:02: "we will still be using Gossip Sub for, you know, a while". jxs 00:47:01: "To build a new version, you have
to build a new transport multiplexer stack, which currently doesn't exist. That's why we're built on top of
multistream-select." Mikel Cortes (ProbeLab) 01:28:21: reducing duplicates to almost zero is "gonna backfire if you go
away from the happy path". jxs (chat): CL gossipsub changes such as IDONTWANT/Partial Messages were done "by being
retrocompatible".

### 5.3 What the calls settled, and who owns what

- **Proofs (PQ aggregates)**: near-decision on P2P #12 to build the proof protocol on Waggle, not on gossipsub, under
  the name WOOF, with the technique set (segmentation, announce-and-pull, push window, coding) still open; a
  follow-up call on 2026-12-03 and PQ-CL #7 on 2026-12-04 are the next forums. This is a devnet decision ("not for
  mainnet, definitely").
- **Execution payload**: no decision; EIP-8411 stays CFI'd for Hegotá, whose whole scope is to be revisited at ACDC
  #193 (2026-12-10). Potuz: "the payload is not an issue as of now".
- **Gossipsub baseline**: Mark, Justin and Potuz want a gossipsub baseline on pq-devnet-2 before "drastic changes";
  Kamil reads an earlier consensus "that we are not doing gossipsub" for proofs. These positions conflict.
- **Gasper vs DC**: Justin's "end of January" deadline (PQ-CL #6).
- **Where rules live**: ethereum/network-specs with an issue-based proposal process (Felix, ACDT #105); WOOF spec PR
  promised there (P2P #12 tldr [machine summary]).

## 6. Missing evidence and proposed experiments

| Missing | Why it matters | Proposed by (where) |
|---|---|---|
| Adversarial runs: withholding producers, non-forwarding or slow peers, churn | push-free announce-and-pull and WOOF are tuned on the happy path; coding matters only under withholding | Csaba (P2P #12 01:25:11); Felix (P2P #12 00:56:26); Mikel Cortes (P2P #11); Kamil's report ("which none of these runs model") |
| SEACAST tuned for 200 kB proofs in leansim | leansim ran reference constants sized for 1 MiB; removed without a sweep | Kamil's report ("We have not run the sweep"); vladimir-ea's leansim PR #3 |
| Announce-and-pull with segmentation (WOOF with a 0 ms push window) | the open technique question of P2P #12 | Sukun and Csaba (P2P #12 01:24:25-01:24:41); follow-up call 2026-12-03 |
| A gossipsub baseline on a real devnet | all comparisons so far are simulations | Mark, Justin, Potuz (PQ-CL #6); pq-devnet-2 |
| Same-network relaunch with each stack (gossipsub, WOOF, SEACAST) | A/B on identical nodes | Barnabas (PQ-CL #3, #6) |
| Cross-checked simulations between harnesses (Kamil's leansim, Csaba's Prysm harness, Anton's JVM sim, Sukun's gossipsub sims) | harnesses disagree by up to 30 % (Csaba, PQ-CL #5) and in ordering | Csaba, Kev (PQ-CL #3, #5, #6) |
| Csaba's methodology document | promised on PQ-CL #2, then for "next call" (PQ-CL #6) | Kev, Csaba |
| Results of Csaba's harness made public | his 1 MiB comparisons cannot be checked | Csaba ("I just don't like publishing partial results", PQ-CL #6) |
| Results from kamilsa/ec-sim (nine modes, one harness) | the only harness with ethp2p-style RLNC, partial messages and Waggle side by side | not proposed by anyone; no results published |
| PQ votes (~2.5 kB, ~30k per slot) on Waggle or with announce-and-pull | all candidate runs concern large objects | Mikhail (P2P #12 chat 00:54:25) |
| Other slot traffic during proof dissemination | "22MB in 4s is pretty much full bw utilisation" | Sukun (P2P #12 chat 01:02:00) |
| ECBroadcast tuned or run by its authors against SEACAST | the one comparison has no reply from ethp2p | no one |
| Coding cost in time | SEACAST's simulator "charges no time for coding" | Csaba (living post) |
| Formal models of WOOF, #12671 or gossipsub's Partial Messages | only SEACAST Lite v0.5 has one | no one |

## 7. Inputs for a like-for-like model

The model: a payload of about 1 MiB cut into pieces, a home node, the book's reference network. For each candidate,
the rules and constants with their source and commit, and where the source leaves a rule open.

### 7.1 gossipsub, whole message (consensus-specs dev `a0d94fd`, phase0 p2p-interface; libp2p/specs `6c9c2dcc`)

- Protocol `/meshsub/1.1.0`; D=8, D_low=6, D_high=12, D_lazy=6, heartbeat 0.7 s, fanout_ttl 60 s, mcache_len 6,
  mcache_gossip 3; message ID 20 bytes of SHA-256 over domain + data.
- Forward only after full validation of the whole message; flood publish by the origin (libp2p #753: at the score
  threshold); do not forward back to the source or sender (#755); `MaxIHaveMessages` 10, `MaxIHaveLength` 5000,
  `GossipRetransmission` 3 (#756).
- IDONTWANT (v1.2) is not in consensus-specs; clients may run it [inference from absence].
- Open in the specs: validation time, queue sizes, per-peer send order (implementation-defined).

### 7.2 EIP-8411 base on gossipsub (EIPs master `41ba25c`)

- 64 chunks of ceil(len/64) bytes, no padding; leaf = SHA-256(chunk); depth-6 Merkle branch to `payload_chunks_root`
  in the signed bid; `PayloadChunk{slot, beacon_block_root, payload_chunks_root?, index, chunk, chunk_inclusion_proof}`.
- Validation before forwarding: [IGNORE] current slot; [REJECT] index < 64; [IGNORE] root known from a bid; [REJECT]
  valid proof; [REJECT] block root matches if the block is known; [IGNORE] first seen per (root, index).
- "A chunk that passes these validations MUST be forwarded immediately, without waiting for the remaining chunks or
  for the beacon block". Mesh parameters as 7.1.
- Open: queueing of chunks for an unknown root ("MAY queue ... for a short period"); "The value [64] is not derived
  from measurement".

### 7.3 EIP-8411 over Waggle (EIPs #12671 `cb6bac6`; Waggle libp2p/specs #732 `9328b68`)

- Waggle: `/waggle/1.0`, one stream per topic and peer; messages carry `objectID`, optional `piecesMetadata`,
  optional `pieces`; no mesh, no scoring.
- Messages: `ChunkMetadata{slot, have, request}` (one bit per chunk) and `PayloadChunk` (index, chunk, proof; the
  object ID replaces commitment, slot and root).
- PUSH_PEERS 2; PUSH_PHASE 250 ms "after the first chunk of a payload arrives"; ANNOUNCE_INTERVAL 50 ms;
  MAX_REQUESTS_PER_PEER 1; REQUEST_DELAY 100 ms; REQUEST_TIMEOUT 500 ms + REQUEST_TIMEOUT_PER_BYTE 16 µs;
  MAX_UNANSWERED_REQUESTS 1.
- Push: "When a chunk becomes valid, the node SHOULD send it right away to `PUSH_PEERS` peers that are known to track
  the payload and not known to hold the chunk, preferring those with the fewest pending messages." Announce to each
  peer when `have` changes. Request lacking chunks from announcers, at most 1 outstanding per peer.
- Open: request order across peers and chunks (#12671 does not say rarest first; WOOF does), what "fewest pending
  messages" counts, the stream end that writes `ObjectPieces` (#732 comment, 2026-11-30).

### 7.4 EIP-8411 with descriptor and Reed-Solomon (EIPs #12674 `c87a264`)

- Same dissemination constants as 7.3, as recommendations: "nodes MAY use different values, except for
  `MAX_REQUESTS_PER_PEER`". PUSH_PHASE runs from when the first chunk "becomes valid".
- Plain scheme: 16,384-B chunks; RS scheme: 16,384-B chunks, 8-byte length prefix, K data + K parity (Leopard
  layout, GF(2^8) up to `RS_MAX_GF8_DATA_CHUNKS`, else GF(2^16)); proof depth 11; max 2,048 chunks. A 1 MiB envelope
  gives 64 plain chunks, or 65 data + 65 parity under RS (8-byte prefix pushes it past 64) [inference from the
  chunking rule].
- Reconstruct from any K chunks; check the regenerated set against the descriptor; one reconstruction attempt;
  failure means `ExecutionPayloadEnvelopesByRoot`, no penalty.
- "There are no Waggle measurements for the schemes discussed here."

### 7.5 WOOF, the "Fast leanVM Proof Broadcast" draft (notes.ethereum.org/@kamilsa/rk_I4TMJme, created 2026-11-23, fetched 2026-12-02)

- Front matter: "title: Fast leanVM Proof Broadcast", status Draft, category Networking, "requires: 8450";
  "Reference Implementation: TBD". 339 lines, 4,995 words (my count). This is the draft EIP named in ethlambda #940.
- `TOTAL_PROOF_CHUNKS` 64; depth 6; `MAX_PROOF_CHUNK_SIZE` = `MAX_STARK_PROOF_SIZE // 64` (16,384 B);
  `MAX_SIGNED_AGGREGATE_HEADER_SIZE` 6,683; the aggregator signs an `AggregateHeader` holding `proof_chunks_root`.
- Removes the `beacon_aggregate_and_proof` gossipsub topic; aggregates go on a Waggle topic.
- "A node MUST include the header in every `AggregatePiece` it sends to a peer that is not known to hold it, and
  SHOULD NOT include it otherwise."
- Same constants as #12671 (PUSH_PEERS 2, PUSH_PHASE 250 ms, ANNOUNCE_INTERVAL 50 ms, MAX_REQUESTS_PER_PEER 1,
  REQUEST_DELAY 100 ms, REQUEST_TIMEOUT 500 ms + 16 µs/B); push to peers "not known to hold the chunk" whether or not
  they announced; request "first ... the chunks that the fewest of its peers announced".
- Its own open questions: "The dissemination parameters are those proposed for execution payloads over Waggle, and
  were not tuned for proofs"; "The networking scheme could be extended by erasure coding the chunks".
- leansim's WOOF (report `8c91059d`): 64 pieces of 3,125 B (200,000-B proof), 192-B path, 2,400-B signature, fanout
  2, push window 250 ms, announce 50 ms, request after 100 ms, timeout 550 ms.

### 7.6 SEACAST Lite (seacast-spec `v0.13.0-rc.1`; main `cda2a27` for later changes)

- Constants (values from `sources/notes/seacast-informed-diffusion.md` §3.10 [not re-opened]; main checked today for
  changes): R=2 (R_FAST 6 at ≥500 Mbps uplink), IWANT_WINDOW 200 ms, PROMISE 400 ms, PARK_TTL 30 s, send window
  W = ceil(uplink × (112 + 20 ms) / CHUNK_BYTES), WINDOW_TIMEOUT 500 ms, GUARD_GRACE 200 ms, FAN_IN 2, UNIT 16 KiB,
  MAX_CHUNKS 256, RS GF(2^8) K=64 N=128 at 1 MiB (~11,661-B chunks), gossipsub-binding heartbeat 700 ms, D 8/6/12.
- Main after rc.1: "Each node sets `R` within its bound ... reference value, 2 ... This document gives no degree by
  size and no key for one"; connection close may count as a window timeout; the first writer is woken after a
  discard; `MAX_SEGMENT_SIZE` = payload type's `MAX_CHUNK_SIZE`; a lower bound on `MAX_PENDING_GROUPS`.
- Open: how a Tier 3 mesh of about 8 peers is formed over Waggle (cskiraly, #12671); the commitment and signature for
  proofs (only the `pq-block-type` branch draft); degree by size.

### 7.7 ethp2p ECBroadcast (ethp2p main `63111f76`)

- RS (`broadcast/rs`, klauspost/reedsolomon v1.12.5): `DataShards` 16, `ParityShards` 16 by default; with
  `ChunkLen` > 0, k = ceil(len/ChunkLen), n − k = k; benchmark `500n-2mb-rs`: ChunkLen 16,384, BitmapThreshold 0,
  500 nodes, degree 10, 5 % supernodes, 2 MiB × 2. For 1 MiB at ChunkLen 16,384: k = 64, n = 128 [inference].
  `ForwardMultiplier` 4 (max successful sends per shard per relay; origin unlimited); `BitmapThreshold` 50 % by
  default; preamble = num_data, num_parity, length, SHA-256 per shard, hash; session TTL 5 min.
- RLNC (`004`): `NumChunks` 8, `NumChunksPerGeneration` 8, `TargetChunkSize` 16,384, `OriginRedundancy` 16,
  `ForwardMultiplier` 4; "patent-encumbered and not a candidate for deployment".
- Open: the Leopard layout for other languages (issue #7); builder signature on chunks ("planned"); admission.

### 7.8 Same-harness results: kamilsa/leansim

The only public harness that ran several candidates together (and the only one with an independent SEACAST
implementation).

- **Repository and commits.** kamilsa/leansim master `8c91059d` (2026-12-02T05:03Z, "Merge WOOF push counters and
  push-policy switches"). The report (`leansim-html/reports/proof-propagation-report.html`, published on GitHub Pages,
  first at `6c5f3e49` on 2026-11-24) says "leansim experiments at commit 80b5dbb and on branches
  feature/staggered-proofs and feature/waggle-announce-pull · updated 1 December 2026". SEACAST was added in `84e5dbac`
  (2026-11-24), implementing "cskiraly/seacast-spec v0.12.0 in its tier 4 setting on its Waggle binding"; the report
  with SEACAST at `d716d348` (2026-11-27); WOOF named 2026-11-30; SEACAST removed in `894fadf7` and `70632ad9`
  (2026-12-01), with no reason given; pieces-on-GossipSub removed from the report in `95078222` (2026-12-02); later
  WOOF commits `6d6991fa`, `e76d52e9`, `0c77be3c`, `486315fb` (2026-12-01: push fanout and relay push window as
  settings; request and push one proof of a committee at a time). Copies:
  `leansim-proof-propagation-report-8c91059d.txt` (current), `leansim-proof-propagation-report-1b172434-with-seacast.txt`
  (last version with SEACAST).
- **Setup.** Shadow 3.3.0; 3,713 hosts: 671 supernodes at 1,000/1,000 Mbps and 3,042 regular hosts at 50/100 Mbps
  (up/down); 32,768 validators; 16 committees; per-country latency, no jitter or loss; about 33 connections per host
  (Kamil on P2P #12: "I did 50 connections"); 200,000-B proofs; 1, 2 or 4 producers per committee; seeds 42 and 43;
  two rounds a slot apart, results for round 2. Metrics: time until a host holds one proof of every committee (median,
  95th percentile, last host), MB sent per host (QUIC stream writes), bytes relative to one copy of each proof.
  Proofs only: no signature checks, no proving, no other traffic.
- **Results (round 2; seed 42 / seed 43; median / 95th percentile / last host in s; MB per host; × one copy).**

| Proofs per committee | Strategy | Median | 95th pct | Last | MB/host | × copy |
|---|---|---|---|---|---|---|
| 1 (16 proofs, 3.20 MB one copy) | announce and pull | 2.16/2.00 | 3.05/2.83 | 3.96/3.67 | 3.3/3.3 | 1.02/1.02 |
| 1 | whole proof on gossipsub, mesh 4/8/12 | 1.07/1.18 | 1.80/1.84 | 3.73/2.91 | 20.3/20.2 | 6.36/6.32 |
| 1 | WOOF | 1.24/1.23 | 1.44/1.43 | 1.90/2.06 | 5.8/5.8 | 1.82/1.82 |
| 1 | SEACAST (removed version) | n/c | 1.86/1.82 | n/c | 7.6 | 2.38/2.41 |
| 2 (32 proofs, 6.40 MB) | announce and pull | 1.70/1.74 | 2.33/2.33 | 3.35/3.60 | 6.6/6.6 | 1.02/1.02 |
| 2 | gossipsub, mesh 4/8/12 | 1.28/1.34 | 2.24/2.35 | 4.50/5.76 | 43.7/43.5 | 6.83/6.79 |
| 2 | WOOF | 1.65/1.64 | 1.86/1.84 | 2.26/2.17 | 11.3/11.2 | 1.77/1.76 |
| 2 | SEACAST (removed version) | n/c | 2.60/2.65 | n/c | 16.0 | n/c |
| 4 (64 proofs, 12.80 MB) | announce and pull | 1.43/1.48 | 2.03/2.07 | 4.44/2.94 | 13.1/13.1 | 1.02/1.02 |
| 4 | gossipsub, mesh 4/8/12 | 1.67/1.72 | 3.17/3.14 | 6.93/6.39 | 85.9/85.4 | 6.71/6.67 |
| 4 | gossipsub, mesh 3/4/6 | 1.77/1.75 | 3.14/3.27 | 9.95/7.06 | 70.9/70.7 | 5.54/5.53 |
| 4 | WOOF | 2.43/2.44 | 2.87/2.88 | 3.38/3.45 | 23.7/23.7 | 1.86/1.85 |
| 4 | SEACAST (removed version) | n/c | 3.80/3.81 | n/c | 35.7 | 2.79 |
| 4 | pieces on gossipsub (removed version) | n/c | 12.46/12.53 | 19.5/18.7 | 112.7 | 8.81 |

  "n/c" = not copied into this note (in the saved report). The SEACAST and pieces-on-gossipsub rows come from the
  version at `1b172434`; the others from `8c91059d`.
- **Further sections of the current report.** Staggering a committee's four aggregators 0.6 s apart (as the `pq` spec
  does) "got the first proof of every committee to 95% of hosts on average 0.85 s sooner for the whole proof, no
  sooner for WOOF and 0.41 s later for announce and pull; all four proofs took 0.50 to 0.73 s longer". Announce and
  pull on Waggle instead of a request-response stream per message: first proof to 95 % of hosts "0.53 s sooner and all
  four 0.68 s sooner, with 2.1% fewer bytes".
- **Author's caveats on SEACAST** (report `1b172434`): reference constants, "nothing was tuned for 200 kB proofs";
  "59 to 77% of its chunk messages were answers to asks rather than pushes"; "a host parked an unresponsive peer 11 to
  103 times per delivered proof"; "0.91 to 1.26 duplicate chunks for every chunk a delivered proof needs"; "Its push
  relation settled at about 6 peers, the low mark, not the target of 8"; simplifications: "the per-peer queue never
  refuses, card 16's guard, scoring and group expiry are left out".
- **Challenge.** kamilsa/leansim PR #3 "add seacast node" (vladimir-ea; opened 2026-12-01T23:43Z; head `9af31ec8`,
  updated 2026-12-02T09:55Z; open; based on seacast-rs): "the aggregate test has all nodes forwarding 64 aggregates -
  ... in gossip aggregates get dropped ... if they do not add more votes"; "also a/c the migalabs presentation at
  Devon, 53% of node ips are in data centres". No reply from Kamil found.
- **Other harnesses** (not public or no results): cskiraly's Prysm harness (SEACAST, #12671, #12674, ECBroadcast,
  gossipsub; results in posts and the #12671 comment); Anton Nashatyrev's JVM simulation (presented by Mikhail on
  PQ-CL #3; not found as a publication); kamilsa/ec-sim `79688a28` (nine modes; no results); Yann Vonlanthen's
  `pq-gasper-on-gossipsub.md` in yannvon/dc-networking (linked on PQ-CL #5 chat; not opened).

## 8. Decision records

Format of the research guide: question, options, arguments (quoted), consequences, status.

### D1. One transport for all objects, or one per object type?

- **Options.** (a) gossipsub for everything; (b) Waggle as one carrier with a protocol per object (WOOF for proofs,
  EIP-8411 binding for payloads, EIP-8334 binding for attestations); (c) ethp2p's own QUIC stack for large objects,
  gossipsub for the rest; (d) a hybrid during migration ("Just the aggregation proofs are going to go into an
  alternative P2P stack, and everything else stays on gossip-sub", Barnabas, PQ-CL #5).
- **Arguments.** For (b): Felix: "for each of the domains that we're doing broadcasting on ... We have to make these
  technique choices, and then this combination of techniques will also have some kind of, application protocol name"
  (P2P #12). For (a): Potuz: "whatever monster gossipsub is, it is what we have right now, if we can ship with
  gossipsub PQ we should" (PQ-CL #6). Against new stacks: Potuz: "Teku took several years to change their networking
  stack" (PQ-CL #6); jxs: a new version needs "a new transport multiplexer stack, which currently doesn't exist"
  (P2P #11).
- **Consequences.** (b) adds one libp2p protocol and per-object bindings, no scoring; (c) adds a second network stack.
- **Status.** Near-decision for proofs on P2P #12 (Waggle, "reconfirming the Mumbai agreement" [machine summary]);
  payloads and votes open.

### D2. Push first or announce first?

- **Options.** (a) push-only (gossipsub mesh); (b) push for a short phase, then announce and pull (#12671, WOOF:
  2 peers, 250 ms); (c) announce and pull only (Kamil's leansim; WOOF with a 0 ms window); (d) SEACAST's push budget
  with ask windows and promises.
- **Arguments.** Kamil: "from bandwidth consumption perspective, yeah, announce and pull was the best" (PQ-CL #6);
  vlad: with announce and pull "the latency is ... a lot worse, and it gets worse the more hops you have" (PQ-CL #6);
  Potuz: "if each message just travels for 3 hops max without repetitions then we don't really care about rtt" (chat,
  PQ-CL #6); Felix: redundancy "may lead to, slight ... Over-pushing in ... Ideal conditions, but when it's in a
  degraded state, it might actually save you" (P2P #12); Csaba: "Pulling is the most bandwidth efficient ... you can
  push without, risking a lot ... the base example is the source" (P2P #12); Mikhail: announce and pull "seems a good
  candidate for FG part, for AC part we need low latency" (P2P #12 chat).
- **Consequences.** Push saves hops at the cost of duplicates (leansim: 1.8× vs 1.02× one copy); pull adds a round
  trip per hop and depends on the server answering.
- **Status.** Open; to be decided for WOOF v1 on the follow-up call of 2026-12-03 [machine summary target].

### D3. Coded or uncoded pieces?

- **Options.** (a) whole messages; (b) plain chunks with Merkle proofs (EIP-8411, WOOF); (c) RS rate 1/2 (#12674,
  SEACAST, ethp2p RS); (d) RLNC (ethp2p; patent-encumbered).
- **Arguments.** ethp2p: "Redundancy via routing needs duplicate tracking, control messages, and cancellation
  semantics. Redundancy via coding needs none of them" [earlier copy]. Kamil: SEACAST "is the one to tune if erasure
  coding matters, for example against withholding producers, which none of these runs model" (leansim report). Mikhail:
  chunking aggregates "makes this ... [superset] optimization useless" (PQ-CL #5). jxs: "You either want segmentation,
  or you don't want segmentation" (P2P #12). #12674: "Builders choose the scheme per payload", "Parity often compresses
  poorly".
- **Consequences.** Coding adds parity bytes (×2 at the source), a decode, and a consistency check; it removes the last
  missing chunk problem and helps under withholding. EIP-8411 picked 64 "for forward compatibility in case we decide to
  extend protocol erasure coding".
- **Status.** Open. Proofs: WOOF plain chunks for the devnet; coding listed as future work. Payload: #12674 draft.

### D4. A framework with bindings, or one protocol with fixed policy?

- **Options.** (a) carrier + recommended schedule that nodes may change (#12674: "Leaving them to nodes lets clients
  adopt better scheduling one release at a time"); (b) a full protocol with fixed rules (SEACAST's executable spec;
  WOOF as a versioned application protocol); (c) SEACAST as a technique set across bindings.
- **Arguments.** Csaba: "Waggle fits EIP-8411 well as its low-level transport, but I don't think it fits as protocol
  logic" (#12671); jxs: SEACAST "has contradictions in it ... you cannot say that it builds on top of gossip-sub, and
  also on top of Waggle" (P2P #12); Felix: "this optionality will, at some point, disappear" (P2P #12); Kamil: "I
  opened the seacast spec, it was just too huge" (PQ-CL #5); Csaba: "Specification is detailed, so that also
  contributes to its size, but it also contributes to ... being compatible" (PQ-CL #4); vlad: "could we have a single
  spec for the different techniques? and then decide which to use when?" (P2P #12 chat).
- **Consequences.** (a) interop needs only validity rules; performance varies by client. (b) predictable behaviour,
  larger spec, harder to change without coordination.
- **Status.** Open; SEACAST is being cut to a "more minimized spec" (Felix, P2P #12); WOOF is to be versioned.

### D5. Where do the rules live: libp2p spec, EIP, consensus-specs, or network-specs?

- **Options.** (a) libp2p/specs (Waggle #732, gossipsub extensions); (b) EIPs (EIP-8411, #12671, #12674, EIP-8334,
  the WOOF draft); (c) consensus-specs p2p-interface (partial columns, `pq` branch); (d) ethereum/network-specs (fjl),
  with a "broadcast primitives" directory.
- **Arguments.** Felix: networking specs versioned sequentially, "CL gossip/response validation functions remain in
  consensus-specs" [machine summary, ACDT #105]; semantic changes "should go through some kind of proposal process by
  opening an issue" (ACDT #105). Csaba: "Versioning between networking spec and consensus spec should still be
  coupled" (ACDT #105 chat). Aarsh: "Waggle should get it's own EIP" (#12671). Mikhail: "some of the CL networking is
  application specific, it's gonna be difficult to maintain it outside of the CL" (ACDT #105 chat).
- **Consequences.** Split ownership today: Waggle text in libp2p (unchanged since August), bindings in EIPs, partial
  columns in consensus-specs, nothing yet in network-specs.
- **Status.** Moving: WOOF to be proposed as a PR to network-specs (P2P #12 [machine summary]); none found yet.

## 9. Terms

- **Announce and pull**: a node tells peers what it has; peers request what they lack. No push.
- **Binding**: the mapping of a schedule's messages onto a carrier (SEACAST: stream, Waggle, gossipsub, QUIC).
- **Carrier / transport**: the layer that moves messages between peers (gossipsub's RPC stream, Waggle streams,
  ethp2p's QUIC streams).
- **ECBroadcast**: ethp2p's erasure-coded broadcast engine.
- **Partial Messages**: gossipsub extension in which application-defined parts and metadata replace whole messages
  and IHAVE/IWANT for peers that ask for it.
- **Push phase / push window**: the time after a node's first chunk of an object during which it pushes chunks.
- **Schedule / dissemination logic**: rules for whom to push to, when to announce, whom to ask.
- **SEACAST**: Kiraly's push-then-pull coded schedule with tiers and "cards" (named mechanisms).
- **Waggle**: libp2p pubsub for objects rebuilt from pieces; per-topic streams, opaque metadata.
- **WOOF** ("Waggle Proofs"): Kamil's proof broadcast on Waggle; name adopted on PQ-CL #5 and P2P #12.

## 10. Source keys

| Key | Source (commit or date) | Copy |
|---|---|---|
| GS | libp2p/specs gossipsub, master `6c9c2dcc` | — |
| GS-PM | gossipsub Partial Messages, `6c9c2dcc` | `broadcast-choice/libp2p-gossipsub-partial-messages-6c9c2dcc.md` |
| CS, CS-PC | consensus-specs dev `a0d94fd` (phase0 p2p, fulu/gloas partial-columns) | — |
| EP, EP-002, EP-004 | ethp2p main `63111f76` | `ethp2p/` (earlier) and `sources/notes/ethp2p.md` |
| W732, W732-c | libp2p/specs #732 head `9328b68`; comments | `waggle/waggle-spec-9328b68.md`; `broadcast-choice/libp2p-specs-pr732-comments-after-2026-11-24.md` |
| GW | sukunrt/go-waggle `070f0112` | `broadcast-choice/go-waggle-*.md` |
| 8411 | EIP-8411 master `41ba25c` | `waggle/eip-8411-master-2026-11-27.md` |
| 12671, 12671-c | EIPs #12671 `cb6bac6`; thread | `waggle/eip-8411-pr12671-cb6bac6.md`; `broadcast-choice/eips-pr12671-comments-2026-12-02.md` |
| 12674 | EIPs #12674 `c87a264` | `waggle/eip-8411-pr12674-c87a264.md` |
| WOOF | Fast leanVM Proof Broadcast draft, HackMD | `broadcast-choice/hm-kamilsa-woof-spec.md` |
| SC-L, SC-B, SC-main | seacast-spec v0.13.0-rc.1 (Lite, bindings); main `cda2a27` | `seacast/spec/` (earlier) |
| HM | SEACAST living post, Version 3 | `broadcast-choice/hm-seacast-living-v3.md` |
| LS, LS-S | kamilsa/leansim report `8c91059d`; with SEACAST `1b172434` | `broadcast-choice/leansim-proof-propagation-report-*.txt` |
| EC | kamilsa/ec-sim `79688a28` | `broadcast-choice/ec-sim-README-79688a28.md` |
| DC | ethereum/dc-networking `2736814` | `broadcast-choice/dc-networking-2736814-*.md` |
| Calls | forkcast `495d23a`, P2P #12 at `12987333` | `broadcast-choice/calls/` |

## 11. Not verified

- Why SEACAST was removed from the leansim report on 2026-12-01 (`894fadf7`, `70632ad9`): no reason in the commits
  or the report.
- ethp2p's `pushed_at` of 2026-11-30 with no visible branch change.
- Csaba Kiraly's harness results (not public); kamilsa/ec-sim has published no results; Anton Nashatyrev's simulation
  and Yann Vonlanthen's `pq-gasper-on-gossipsub.md` were not opened.
- The "agreement in Mumbai": still no written record; on P2P #12 Kamil restated it and nobody objected (transcript),
  which records a reconfirmation, not the original agreement.
- P2P #12 "decisions" and "targets" come from the forkcast machine summary; the transcript shows a call for objections
  with none recorded, and Kamil's own words "final for the devnet".
- The Potuz quote in dc-networking ("We need POCs on the CL right now to see whether gossipsub is even viable") was
  not found in the ACDC #191 excerpts.
- The WOOF spec PR to ethereum/network-specs promised on P2P #12: none found on 2026-12-02.
- Values marked [not re-opened] or [earlier copy], and the PQ-CL #1 speaker attributions (no labels in the
  transcript).
- Ethereum R&D Discord threads cited on the calls (Waggle working group, PQ networking): not reachable by rule.

## 12. Disagreements with the book (file, line, old -> new)

- 34-waggle.md:136: "30 reviews and 47 review comments" -> 31 reviews, 48 review comments (cskiraly 2026-11-30).
- 34-waggle.md:602: go-waggle "28 October 2026 ... no README" -> last commit `070f0112` 2026-12-01, spec in `spec/`.
- 34-waggle.md:601-603: implementations table lacks js-libp2p fork, pq-silver seacast-waggle, seacast-go Waggle
  binding, ethlambda #940, kamilsa/lighthouse leanvm-proof-broadcast.
- 34-waggle.md:1060-1064, 1354, 1516, 1595: "the only/one same-carrier comparison" -> leansim also ran SEACAST and WOOF
  on the same vendored Waggle (200 kB proofs), with the opposite order (SEACAST behind).
- 34-waggle.md:1345: leansim row "a fixed 4 peers | 6 peers every 300 ms | after 200 ms; timeout 1,000 ms" -> WOOF:
  push 2 for 250 ms, announce 50 ms, request after 100 ms, timeout 550 ms.
- 34-waggle.md:1491: "no specification defines such a commitment for proofs as of 27 November" -> still no merged
  spec, but drafts exist: SEACAST `pq-block-type` (2026-11-30), ethlambda #940 `proof_chunks_root`.
- 35-informed-diffusion-and-seacast.md:23: main `de083e75` "change no rule" -> main `cda2a27` has unreleased rule
  changes (Section 2.3).
- 35:617 and 35:1672: "should be keyed on K" -> removed (`3ec1ecd`, 2026-11-26): "no degree by size and no key for one".
- 35:1648-1656: Rust library / no results -> seacast-go released (v0.1.0-v0.5.0), pq-silver seacast-waggle; still no
  devnet results.
- 35:102, 35:1746, 35:1830, 42-open-problems.md:286: "nobody ... has reproduced" -> an independent implementation
  (leansim) ran SEACAST on proofs and found it trailing WOOF; not a reproduction of the 1 MiB results.
- 36-pq-votes-on-the-wire.md:60, 1269-1270, 1532: PQ-DC only in `pq-dc` -> EIP-8453 on `pq` since `241e84f19`
  (2026-11-29); `pq` head now `66f143ec8`.
- 36:217, 36:1522: dc-networking `5254f1af` -> `2736814` (2026-11-30).
- 36:1137: Kamil's duplicate numbers "no write-up was found" -> leansim report on Pages since 2026-11-24 (WOOF
  1.76-1.86 × one copy, gossipsub whole 6.3-6.8 ×).
- 42:281: Waggle "text unchanged since 6 August" -> still true (head `9328b68`); no change.
- 34-waggle.md:105-108 and 34:1460 ("No written record of such an agreement was found"): still no written record,
  but on P2P #12 (2026-12-02, 01:23:28) Kamil restated "we want to build new protocols on top of Waggle" and asked
  "Anyone is against that?" with no objection recorded; the forkcast summary calls it a decision for PQ proofs.
- 34-waggle.md:1420 (Kamil "sees bandwidth savings ... may need reconsidering"): on P2P #12 he proposes WOOF on Waggle
  and reports announce-and-pull "Seems to be good enough".
- 36-pq-votes-on-the-wire.md:1268 and 1386 (aggregation topics unspecified): still "*TODO*" on `pq`, but the WOOF
  draft (HackMD, 2026-11-23) proposes to remove `beacon_aggregate_and_proof` and carry aggregates on a Waggle topic.
- 42-open-problems.md:288-292 (what would settle the carrier question): the PQ track now has a devnet path (pq-devnet-2
  gossipsub baseline, then WOOF), with a Gasper-vs-DC deadline of "end of January" (Justin Traglia, PQ-CL #6).
- 33:1059 (Hegotá placement): watch item, Hegotá being rescoped; decision expected ~ACDC #193 (2026-12-10).

## 13 Corrections after the chapter was written (2026-12-02)

- **Author of EIPs #12674.** Csaba Kiraly (`cskiraly`), not dknopik: `sources/raw/seacast/eips/pr12674.json`
  (`author.login`). Sections 2.2, 4 and 5.1 are corrected above.
- **The Potuz quotation.** "We need POCs on the CL right now to see whether gossipsub is even viable" is listed
  above as not found, because it was searched for in the ACDC #191 excerpts. It is in Potuz's own post, "My
  Thoughts on the PQ Roadmap", section "Bandwidth" (`sources/raw/consensus-evolution/potuz_pq.md`, line 99); the
  dc-networking README cites that post. It is verified, as a quotation from the post and not from a call.
- **Magicians topic 30557.** It holds only the automatic agenda post of P2P call #12. No summary was published
  there on 2026-12-02.
- **"Two stacks" (Section 3.2).** ethp2p shares one QUIC connection with libp2p by ALPN (Chapter 32, Section 32.5).
  "Two stacks" in this note means two protocol stacks in the client's code, not two connections per peer.

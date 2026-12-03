# SEACAST, Informed Diffusion and segmented payload diffusion (Csaba Kiraly)

## 1. Scope

Csaba Kiraly's line of work on segmented broadcast of large objects in Ethereum, Sept-Nov 2026: the EIP-8411
"tiers" posts (ethresear.ch 26025, 26070), Informed Diffusion (26151, "tier 4" and its 17 "cards"), and SEACAST
(26167), with its executable specification (repo `cskiraly/seacast-spec`, formerly `informed-diffusion-spec`),
its Quint/TLA+ model, Veil/Lean proofs and Python "toy" simulator; the measurement data in
`cskiraly/eth-networking-studies`; and the EIP-8411 pull requests that carry parts of it. Research date
2026-11-27. Spec read at `main` = `de083e75` (2026-11-26, after tag v0.13.0-rc.1); the latest non-rc release is
v0.12.0 (2026-11-22). All protocol details below are SEACAST Lite (`seacast-lite.md`) unless marked "SEACAST
(main protocol)". Status throughout: **research proposal / specification; nothing is shipped or accepted into a
fork; research devnet images exist since 2026-11-25 (see Timeline), with no published results.**

Raw copies: `sources/raw/seacast/` (forum topics `er_*.md` + `.json`, HackMD notes `hm_*.md`, spec excerpts,
EIP PR material). Clone: `sources/_clones/informed-diffusion-spec` (full history and tags; the remote is now
`github.com/cskiraly/seacast-spec`; GitHub redirects the old name).

Names. *Informed Diffusion* was the name of the protocol (and of `protocol.md`'s title up to spec v0.10.3); since
26167 the protocol is **SEACAST** ("Segmented, Encoded, Availability-sampled broadCAST"; "the E could as well read
*Elastic*"), and "*Informed Diffusion* remains the name of how SEACAST diffuses" (26167 §1). Since spec v0.11.0/v0.12.0
there are **two protocols**: **SEACAST Lite** (`seacast-lite.md`, the payload over gossipsub; "the protocol that was
measured and proved") and **SEACAST** (`seacast.md`, the general protocol on its own messages with object types,
interest/duty and bindings; it "contains SEACAST Lite as one of its settings, tier 4"). The post and the living text
"call SEACAST Lite simply SEACAST wherever [they] report a measurement" (hm_seacast.md header). A book chapter must
keep these three things apart: (a) the *measured* research implementation (Prysm + go-libp2p-pubsub fork), (b) the
*specified* SEACAST Lite, (c) the *specified but unmeasured* SEACAST main protocol.

## 2. Timeline

| date (UTC) | event | source |
|---|---|---|
| 2024-05-11 | FullDAS post (Kiraly, Bautista-Gomez, Ryajov): cell-level messaging, structured ids, holding bitmaps for gossipsub, sampled diffusion - SEACAST's "earlier design" | ethresear.ch/t/19529 |
| 2025-02-10 | Batch publishing for DAS (later upstream as go-libp2p-pubsub PR #607) | ethresear.ch/t/21713 |
| 2025-04-09 | PPPT (push-pull phase transition): origin of cards 3 and 4 | ethresear.ch/t/22118 |
| 2026-09-04 | "Wen fast payload broadcast? Segment, code, push, pull, and everything in between" (design space; recommends variant A) | ethresear.ch/t/25913 (`sources/raw/ethp2p/external/er_25913_wen-fast-payload-broadcast.md`) |
| 2026-09-05 | EIP-8411 "Fast Execution Payload Broadcast" created (Salakhiev, Kiraly, Potuz, Kripalani, Das) | EIP header |
| 2026-09-07 | EIP-8411 discussion thread opened on ethereum-magicians (Kiraly links his posts on 09-17) | ethereum-magicians.org/t/29613 |
| 2026-09-17 03:41 | "EIP-8411: what segmented payload diffusion is made of" (tiers 1-3); last edited 08:10 (version 3) | ethresear.ch/t/26025; `raw/seacast/er_26025.json` |
| 2026-09-17 | EIP-8411 *Proposed* for Hegota (ACDC #187) | forkcast `src/data/eips/8411.json` |
| 2026-09-23 | "EIP-8411 payload segmentation under the Shadow simulator" (cross-check) | ethresear.ch/t/26070 |
| 2026-09-30 | EIP-8411 merged as Draft, commit `41ba25cc` (still the only commit on master on 2026-11-27) | `gh api repos/ethereum/EIPs/commits?path=EIPS/eip-8411.md` |
| 2026-10-05 | Spec repo created (`cskiraly/informed-diffusion-spec`), first release v0.3 | repo metadata; CHANGELOG |
| 2026-10-07 | P2P call #9: EIP-8411 discussed (Lodestar: "insufficient mainnet data", prefer deferral; Lighthouse will implement regardless). Kiraly: "I would strongly argue for doing at least the minimum, the segmentation and the batch publishing" | forkcast `public/artifacts/p2p/2026-10-07_009/` |
| 2026-10-13 06:36 | "Informed Diffusion: making home builders publish fast" (tier 4, 17 cards); edited 12:55; spec v0.4 | ethresear.ch/t/26151 |
| 2026-10-13 | Companion HackMD notes: card reference, "Informed Diffusion, measured"; "Hiding the source..." early draft dated 2026-10-13 | notes.ethereum.org/@cskiraly/... |
| 2026-10-17 | EIPs PR #12535 "Update EIP-8411: separate bal" (nerolation) opened | `raw/seacast/eips/pr12535.json` |
| 2026-10-21 | P2P call #10: Kiraly presents the protocol (the machine transcript writes "zcast", the Zoom summary "CCAST") | forkcast `2026-10-21_010`; magicians t/29970 |
| 2026-10-21 08:35 / 14:00 | Spec v0.5 (six fixes from a model check of v0.4) and v0.6 (named SEACAST; Quint model; draft of next version) | CHANGELOG; tag dates |
| 2026-10-21 15:48 | **SEACAST post first published** (ethresear.ch 26167, post #1). It was edited later (7 revisions, last edit 2026-11-02 12:55 UTC); the raw export prints the *last-edit* time in the header, which is why the copy reads "2026-11-02" while the text says "Update, 29 October 2026" | `raw/seacast/er_26167.json` (`created_at` vs `updated_at`) |
| 2026-10-23 | Spec v0.6.1: Veil proof of A1 | CHANGELOG |
| 2026-10-25 | Spec v0.7: groups expire with the live window; group key; Veil proofs at any size | CHANGELOG |
| 2026-10-28 | Spec v0.8: closes F6 (equivocation stall), F9 (new connection) and F13 | CHANGELOG |
| 2026-10-29 00:46 | Reply #2 on 26167: living version 1 (tag `seacast-u1`): Figures 4/5 on fixed code, FullDAS, Shadow, 1000/2000 nodes | ethresear.ch 26167 #2; eth-networking-studies `seacast-u1` |
| 2026-10-29 | EIP-8411 *Considered for Inclusion* in Hegota (ACDC #190) | forkcast `src/data/eips/8411.json` |
| 2026-11-10 | Spec v0.9: source announces at acknowledgement; transport rule §7.3 | CHANGELOG |
| 2026-11-13 | Six SEACAST (main) decisions taken ([D1] bindings, [D4], [D6], [D9], [D10], [D11]) | `seacast-decisions.md` |
| 2026-11-15/16 | Spec v0.10, v0.10.1, v0.10.2 (`f08a90b1`, 2026-11-16) | tags |
| 2026-11-17 | Living version 2 (tag `seacast-u2`, measured 2026-11-16): payload-size sweep (Figure 6) | hm_seacast.md "Versions" |
| 2026-11-17 | EIPs PR #12671 "Update EIP-8411: Disseminate payload chunks over Waggle" (dknopik) | `raw/seacast/eips/pr12671.json` |
| 2026-11-18 | P2P call #11: EIP-8411 "is CFI for Hegota; scope may be reconsidered"; Kiraly "preparing PR ... chunking descriptor and Reed-Solomon scheme"; Gattaca (vlad) "trying to produce a Rust seacast library that's kind of production-ready" | forkcast `2026-11-18_011` |
| 2026-11-18 | Spec v0.10.4: repository renamed `seacast-spec` | CHANGELOG |
| 2026-11-19 06:00 | **EIPs PR #12674** (cskiraly) opened, stacked on #12671; Kiraly's long comment on #12671 with first Waggle simulations | `raw/seacast/eips/pr_discussions.md` |
| 2026-11-22 | Spec v0.11.0, v0.11.1, v0.12.0 (files renamed `seacast-lite.md`, `seacast.md`) | CHANGELOG |
| 2026-11-23 | EIPs PR #12706 "Add EIP: Pre-seeded Encrypted Execution Payloads" (cskiraly), builds on #12671 and #12674 | `gh pr view 12706 -R ethereum/EIPs` |
| 2026-11-25 | gattaca-com/pq-silver PR #35 "seacast: the spec's chunk frame, from the local seacast-rs" (merged); ethpandaops image builder PRs #460/#461 publish `cskiraly/prysm@seacast-devnet-clean` and `gattaca-com/pq-silver@seacast-gossip` as `pq-devnet-0-seacast` ("run SEACAST over gossipsub, not Waggle") | GitHub |
| 2026-11-26 04:32 | Spec v0.13.0-rc.1 tagged (CHANGELOG heading says 2026-11-25; commit `ea34e0ea`, 2026-11-26 05:19 +0100) | tag |
| 2026-11-26 05:47 | Reply #3 on 26167: living version 3 (tag `seacast-u3`): SEACAST tuned by payload size; spec v0.12.0 names | ethresear.ch 26167 #3 |
| 2026-11-26 | `main` = `de083e75`: rules and reasons split into `*-rationale.md`; "No rule changed" | CHANGELOG top entry |

Status of everything below: **proposal**. SEACAST/Informed Diffusion is not in any EIP text that is merged; EIP-8411
(master = `41ba25cc`) is CFI for Hegota and specifies only "a smaller protocol, close to SEACAST's first tier".
A devnet image tag `pq-devnet-0-seacast` exists (2026-11-25) for a PQ p2p research devnet; no report of its results
was found.


## 3. How it works

### 3.1 The tiers and the 17 cards (the design as a ladder)

The design is presented as a ladder of "cards" (mechanisms), grouped in nested "tiers" ("A tier is the set of cards it
enables", `seacast-lite.md` §0). 26025 defined tiers 1-3; 26151 added tier 4 and named tier 0 (stock gossipsub) and
tier 0+ (whole message with two tier-4 local rules).

| tier | cards | what it adds (from 26151 §2 / `seacast-lite.md` §0) | consensus/wire change? |
|---|---|---|---|
| 0 | 0 whole message | stock gossipsub v1.2: one message, IDONTWANT, heartbeat IHAVE/IWANT | - |
| 0+ | 15 + whole-message window | paced gossip and "the window counting whole messages, acknowledged by the receiver's ... IDONTWANT ... returned to the sender", a cap of 3 copies in flight | no fork; peers must return IDONTWANT to the sender |
| 1 | 1 segmentation, 2 batch publishing | forward a chunk as soon as its proof checks; the source queues a first copy of every chunk before a second copy of any | bid commitment + chunk message format |
| 2 | +3 announce instead of push, 4 the phase, 5 disciplined pulls | push to a few, announce to the rest; push budget shrinks with known holders; one ask per chunk at a time, move on, park | none beyond tier 1 ("All of it is local to the gossipsub library", 26025 §7) |
| 3 | +6 erasure code over the compressed payload, stop-pull | Snappy first, rate-1/2 RS, any K of 2K; stop asking at K | the commitment also states count and length and covers parity |
| 4 | +7 HAVE bitmaps, 8 cancel at dispatch, 9 rarest at pop, 10 decode claim (+repair), 11 push budget of two, 12 projection, 13 striped publishing, 14 static window, 15 paced gossip, 16 furthest behind first, 17 push degree by uplink | "lets every node act on what it knows about its neighbours, and keeps the source's uplink for what only the source can send" | only the HAVE bitmap and the ask by index, both inside existing gossipsub control fields |

"Only cards 1, 6, 7, 10 and 14 put anything new on the wire or in the consensus objects ... Everything else is a
decision a node makes on its own" (card reference, "The cards at a glance"). One extra rule, tagged [P4], exists for
source privacy, not speed: the source's HAVE names only chunks already acknowledged (or written).

Card dependencies (card reference table): 1 consensus+wire; 2 local (source), needs 1; 3 local, needs 1; 4 needs 3;
5 needs 3; 6 consensus+local, needs 1; 7 wire, needs 1; 8 and 9 need 7; 10 wire (card 7's encoding) + local repair,
needs 6, 7; 11 needs 4, 6; 12 needs 6, 7; 13 local (source), needs 2, 3 (and 16 to spread stripes evenly); 14 local
with acks on the wire, needs 7, 8; 15 needs nothing; 16 needs 3, 7; 17 needs 4.

"What a node does without a card" (`seacast-lite.md` §0) is the most compact definition of each card. Without 3:
"every mesh peer is pushed every chunk (the budget is D); nothing is announced on forwarding". Without 4: "the budget
is R, whatever the holders". Without 5: "stock IWANT handling: every announcer is asked, with no window, offer table or
park". Without 6: "N = K, completion needs every chunk, and there is no stop-pull". Without 7: "per-id IDONTWANT and
IHAVE, asks by full id". Without 8: "the writer sends a queued chunk even if the peer has since said it holds it".
Without 9: "the writer sends its queue in order". Without 10: "a decoded node claims only the chunks it received ...
and pushes none of the chunks it rebuilt". Without 11: "R = 3 at 1 MiB". Without 12: "no push is skipped by
projection". Without 13: "the source's push candidates are its mesh peers". Without 14: "no window ... and sends no
acknowledgements". Without 15: "heartbeat gossip goes out at once to every sampled peer". Without 16: "push targets in
the order of the tie-break alone". Without 17: "R_NODE = R for every node".

### 3.2 Tiers 1-3 as first measured (26025, Sept 2026, harness on gossipsub, about 70 connections)

The "rungs" of 26025 §2 (the measured mechanisms differ in detail from the later spec):

- **Segmentation.** Fixed-size pieces, Merkle root in the bid, each piece published "with its proof as an ordinary
  gossip message". It needs **structured message ids** "that carr[y] the group's Merkle root and the piece's index,
  followed by the usual content hash, 56 bytes against gossipsub's 20", so that a receiver can check the piece against
  the commitment and relay it, and match an IHAVE to the bid before granting a request. "A piece that arrives before
  its bid waits in a bounded cache and is not relayed until the bid installs." Price: "a full-mesh push of 32 pieces
  delivers more duplicate copies than one push of the whole, and 32 ids mean 32 times the announcements".
- **Batch publishing.** "the publisher sends the first copy of every piece, each to a different mesh peer, before the
  second copy of any", so "the whole payload leaves the source once within one payload-time". Already upstream
  (go-libp2p-pubsub PR #607); no protocol change.
- **Announce instead of push** (from PPPT): push whole to at most **r** mesh peers not known to hold it, announce the id
  to the rest immediately; r = 2 in this rung. Result: "a third of the bytes off the full-mesh push, and no slower".
- **The phase shift**: "every IDONTWANT lowers the node's remaining push budget for that piece": another ~20 % of
  bytes off; costs latency only while uplinks are idle (below about 640 KiB in that scenario).
- **Disciplined pulls**: an offer table; "at most k (1 by default) requests per id"; "after a timeout (200 ms), move
  on"; "a second, larger timeout (400 ms): if the node still delivers, we take it; if not, we treat it as a broken
  promise and park that peer for 30 s". At 1 MiB "the 200 ms discipline alone takes received bytes from 3.3 payload
  copies to 1.5 at an unchanged p99". The resulting policy is called **A-tuned**.
- **Erasure coding + stop-pull** (tier 3): rate-1/2 RS; "once a node holds K segments, decline further
  announcements". **Compress first**, because parity is incompressible: "Compress the payload first and code the
  compressed bytes, and every segment has the same wire size". Code consistency: "segment-level code consistency proofs
  are not needed", because every node needs K anyway and so can check the builder and refuse an inconsistent set
  (26025 §4.1).
- **Segment size**: "The A family reaches its floor at 16 KiB"; 16 vs 32 KiB cuts both latency statistics "by about a
  tenth"; 8 KiB "adds no speed and doubles control bytes again"; 64 KiB segments "cost 15-40 % over 32 KiB". "Fixed
  segment size behaves better than fixed segment count."

26025's three recommended stopping points (§7, all at 16 KiB): **tier 1** "cuts the 1 MiB median from 5 s to under a
second and the tail from 6 s to just over 1 s", "a node receives a third more than today", control traffic grows "from
a few kilobytes per payload to over a hundred at 1 MiB", inside the budget up to 2 MiB "with little room, a tail at
2.2 s"; **tier 2** "receives less than half the bytes" of tier 1, push width follows payload size ("two above 1 MiB"),
"well inside the budget through 2 MiB"; **tier 3** "the fastest of the three at every size ... the lowest tail ...
shrugs off withholding", but "parity doubles what leaves the source".

26025's three mappings onto gossipsub: **A** one topic with segmented messages; **B** the partial-messages extension;
**C** one topic per segment (DAS-like). "Every segmented protocol variant beats whole-message gossip by a large margin";
A was recommended ("simpler to introduce than B and C, yet it provides most if not all of the possible performance
gains"). Coded B "is slower than B alone in every scenario" when parts are bundled per peer.

### 3.3 SEACAST Lite: object model (`seacast-lite.md` §1; unchanged in substance since v0.4)

What is segmented: the SSZ container `ExecutionPayloadSegmentBody{payload, execution_requests}` (what the builder holds
at bid time). "The envelope's signature cannot be rebuilt: it travels on its own" (option A of the note "Who decides
that a payload is revealed?").

```python
UNIT = 16 * 1024                # target segment size, uncompressed  (a default: "the builder's")
MAX_CHUNKS = 256                # codec limit on data + parity chunks
MAX_PLAIN_CHUNKS = 8192         # every group fits one HAVE bitmap
MAX_SEGMENT_SIZE = 32 * 1024    # above snappy's worst case at the default UNIT (written 2 * UNIT up to v0.10.2)

class SegmentDescriptor(Container):     # committed in the bid
    version: uint8          # 2 = coded (compress first, then Reed-Solomon); 1 = plain
    hash_id: uint8          # 0 = SHA-256
    encoding: uint8         # 1 = snappy block compression applied before coding
    count: uint32           # N: chunks in the group (data + parity)
    segment_size: uint32    # bytes per chunk (the last data chunk may be shorter)
    total_length: uint64    # length of the segmented byte string
    root: Bytes32           # Merkle root over the N chunks

group_id(d)          = sha256(b"\x02" + serialize(d))
group_key(gid, slot) = sha256(b"\x03" + gid + uint64_le(slot))   # since v0.7: the group's name in diffusion
K(d) = ceil(d.total_length / d.segment_size);   N(d) = d.count
valid_descriptor: hash_id == 0; 0 < segment_size <= MAX_SEGMENT_SIZE; total_length > 0;
    version 2: encoding == 1 and count == 2*K <= MAX_CHUNKS;  version 1: encoding == 0 and count == K <= MAX_PLAIN_CHUNKS
```

`build_group(body)` at bid time: `K = ceil(len(body)/UNIT)`; `coded = 2*K <= MAX_CHUNKS`; if coded `data =
snappy_block_encode(body)`; `size = ceil(len(data)/K)`; K data segments (the last may be short) plus K parity chunks
`rs_parity(pad_each(segs, size), K)`; descriptor with `root = merkle_root(data + parity)`; each chunk content is a
`Shard{index: uint32, proof: List[Bytes32, 14], data}`.

- **The code**: "systematic Reed-Solomon over GF(2^8) (polynomial 0x11d), with evaluation points 0..N-1. Chunks 0..K-1
  are the compressed bytes themselves and K..N-1 are parity, so any K distinct chunks rebuild the payload. At 1 MiB and
  the default `UNIT` this gives K = 64 and N = 128, chunks of about 12 KB." Concrete example: the 1 MiB test payload
  compresses to 746,262 B, giving the descriptor `[version 2, hash 0, encoding 1, count 128, segment_size 11661,
  total_length 746262, root]`: chunks of 11,661 B, the last data chunk 11,619 B (`raw/seacast/data/u1/payload-sizes.tsv`;
  spec clone `formal/twin/record/matrix/mutants-cells.txt` line 282).
- **The tree**: leaves `sha256(0x00 || chunk data)`, nodes `sha256(0x01 || left || right)`, padded to a power of two
  with zero digests; "A proof is log2 of that width: 7 digests at N = 128."
- **The bid**: one new field in Gloas's `ExecutionPayloadBid`: either `execution_payload_segment_group_id` (design A:
  every chunk carries the descriptor; what the implementation measured) or `execution_payload_segment_descriptor`
  (design B). "Open: getting the descriptor": not decided. Authentication chain: "installed block -> bid -> descriptor
  -> Merkle proof -> chunk". Two blocks of one slot committing the same descriptor share the group key ("their chunks
  are one group").
- **Coding threshold**: with the default UNIT, bodies above 2 MiB of SSZ (K > 128) are sent as a *plain* (uncoded)
  group. The living text v3 measured the work-around: 32 KiB chunks so that 4 MiB fits as 128 + 128 (hm_seacast §5).
- **Open: the compressed bytes** (since v0.10.6): the root commits whatever bytes the builder's compressor produced;
  decoding needs no compressor. A canonical compressor would let a node that got the body elsewhere rebuild and serve
  chunks, but "every client would have to reproduce that compressor's output byte for byte".
- The wire arithmetic was checked for every K and every compressed length (`formal/wire/check_wire.py`): the largest
  chunk is 19,146 B, so `MAX_SEGMENT_SIZE` holds; at the default UNIT no invalid group arises "to a body of up to
  128 MiB".

### 3.4 SEACAST Lite: the wire (§2): nothing new in protobuf

"Nothing here adds a protobuf field or a control type. Chunks travel as gossipsub messages on one topic, and the
bitmaps as message-id strings inside existing control fields." A *frame* is one gossipsub `RPC`.

```python
class Chunk(Container):                 # gossipsub Message.data, snappy-compressed SSZ
    slot: Slot
    beacon_block_root: Root             # the block whose bid commits this group
    group: Bytes32                      # the group's key
    descriptor: SegmentDescriptor       # design A only
    index: uint32
    proof: List[Bytes32, 14]
    data: ByteList[MAX_SEGMENT_SIZE]
message_id(f) = f.group + uint32_le(f.index) + content_id(f)     # 32 + 4 + 20 = 56 bytes
class HaveBitmap(Container):  # MAGIC b"HAVE", VERSION 1
    group: Bytes32; bits: ByteList[MAX_HAVE_BYTES]                 # MAX_HAVE_BYTES = 1024: 8192 indices
class WantIndex(Container):   # MAGIC b"WANT", VERSION 1
    group: Bytes32; index: uint32                                  # index little-endian (stated since v0.10.9)
```

The content id is the 20-byte Altair message id over the topic and the decompressed chunk. Bitmap layout: "index i is
bit i % 8 of byte i // 8, least significant bit first; trailing zero bytes dropped" (bindings §1.2).

| carried in | means | sent when |
|---|---|---|
| IDONTWANT | "I hold these chunks": always the whole current bitmap for the group, so the receiver ORs it in and order does not matter | on every new chunk that passes level 1, to the mesh and to the chunk's sender (the acknowledgement); by the source as its HAVE grows; on decode all N bits |
| IHAVE | "I can send you these": exactly the chunks named, minus what the sender pushed you and what you said you hold; never empty | announce instead of push; mesh join; heartbeat gossip |
| IWANT as `WantIndex` | "send me chunk `index`" | asks (§6.1) |

A bitmap naming an index at or beyond N (descriptor known) is a protocol violation. A 20-byte stock id is never read
as a bitmap (v0.10.4). Sizes (bindings §1.4-§1.5): payload chunk SSZ "135 under design A (the descriptor's 51 bytes in
it), 84 under design B, + 32 a proof step + data"; body bound 33,351 B (design A), 33,300 B (design B). On the gossipsub
binding a version-4 WANT string is 43 bytes ("WANT" || 0x04 || group 32 || index 4 || flags 1 || hops 1).

### 3.5 SEACAST Lite: three validation levels (§3)

- **Level 1, per chunk** (`validate_chunk`): block installed (else DEFER); `f.slot == block.slot` (since v0.10); the
  committed descriptor gives this group key and is valid; `index < count`; exact length; Merkle proof. "Level 1 gates
  everything a node does with a chunk: holding it, claiming it, forwarding it, serving it, counting it toward K." A
  failure "counts against that peer".
- **Level 2, per group, after any K chunks**: decode, re-encode the parity, rebuild the tree, require the root. "Only
  the builder can fail it, and then it fails at every node." It gates delivery and every rebuilt chunk; the decode claim
  goes out at K, before it.
- **Level 3**: the application's checks on the reassembled payload and envelope (builder signature, payload vs bid,
  execution). It "gates nothing in diffusion: forwarding never waits for it". When level 2 or 3 fails the node drops the
  group (stops forwarding, answering, pushing; HAVEs stay; promises close and "nobody is parked").
- **Gated forwarding**: do not forward a chunk whose block is not installed; do not ask for what cannot yet be
  authenticated; "Push only with evidence the peer holds the block. Mesh membership is not such evidence." But: "Open:
  the evidence for a push ... The push selectors of section 5 do not apply this rule: they are the measured policy."

### 3.6 SEACAST Lite: receiving (§4)

- **Order inside a frame** (`on_frame`): chunks, IHAVEs, IWANTs, GRAFT/PRUNE, then the IDONTWANT entries; one response
  in which asks and prunes ride on the first answer. This ordering makes "the claim wins" safe (an honest ask always
  arrives before the claim it would contradict). An answer a full queue refuses is **owed** and queued later, "so the
  queue cannot turn an honest answer into the asker's broken promise".
- **A chunk arrives** (`on_chunk`, `on_validated`): a duplicate of a stored chunk is acknowledged; expired or
  out-of-window chunks are ignored; level 1; DEFER goes to `defer` (bounded store with per-peer reservations);
  otherwise mark seen, open the group (`drop_beyond`), store, `close_promises`, claim (`mine`), send the HAVE to the
  mesh (if newly claimed) **and to the sender** (the window's acknowledgement), `forward` (§3.7), and at the K-th
  distinct chunk `claim_group` and start decoding. "A node claims a chunk once its proof checks", not on arrival as
  stock IDONTWANT does.
- **Ties** (since v0.8; closes F6): "A copy that waits ties its sender" to the root it names; the sender's promise
  closes and it is not asked for that index until that root installs; installation turns the ties into offers; a tie
  whose root's bid commits another group is a forgery and is dropped (`drop_tie`).
- **A HAVE arrives** (`on_have`): expired: ignored; malformed: penalised; beyond `MAX_PENDING_GROUPS`: ignored; else OR
  into `peer_has[p][g]` (lifetime `HAVE_TTL`); for each new index: add the peer to `holders` (card 9),
  `window_release` (card 14), and at the source `origin_acked`. "`peer_has` is the one view of what each peer holds."
- **An IHAVE arrives** (`on_ihave`): each entry is a bitmap (held to a HAVE's limits; an out-of-range index penalised
  since v0.10) or a valid 56-byte id; each unheld chunk named is recorded as an offer (`add_offer`) and asked of the
  sender unless the group's pull stopped, no installed block commits the group, the sender's copy waits (tie), the
  sender is parked (then the last resort may be armed), or an ask of it to the sender is outstanding; asks go in random
  order through `may_ask`. "An IHAVE bitmap tells the node who can serve, not who holds": it never feeds `peer_has`,
  cancel or the window. Gossipsub's two IHAVE limits (`MAX_IHAVE_MESSAGES` IHAVE-bearing frames and `MAX_IHAVE_LENGTH`
  ids asked, per peer and heartbeat) only **delay** asks to the next heartbeat (`held_back`) and "lose no offer" (v0.7,
  closes F11).
- **An IWANT arrives** (`on_iwant`): expired: ignored; "**An ask for a chunk the asker claimed is dropped: the claim
  wins**", and it counts against the asker; else answer with the chunk at that index, received or rebuilt, unless a
  stock IDONTWANT names it or `serve_count > GOSSIP_RETRANSMISSION` (3); one answer per id per frame.
- **Decode, claim, repair** (§4.6): `claim_group` at K sets stop-pull, claims all N chunks, sends the mesh a HAVE with
  all N bits, and closes the group's promises. `decode_group` (level 2, off the chunk path) stores the rebuilt chunks
  (not marked seen, so later copies still get forwarded), then `push_rebuilt`: to each mesh peer short of K, at most its
  shortfall, picked at random among rebuilt chunks it lacks (**repair**). Rebuilt chunks are byte-identical to the
  source's (same id and proof). Measured runs did not repair (§3.12).
- **Open: relabelled copies** (F12): if a proposer signs two blocks whose bids commit the same group, any node can
  relabel a chunk with the other block's root; a neighbour that installed only the builder's block "stalls once more
  than N - K of the sender's copies name the other block". Options listed, none chosen: level 1 by group; a group per
  block root; root-aware asks.

### 3.7 SEACAST Lite: publishing and forwarding (§5)

**The source** (`publish`, once the block carrying its bid is known): store and mark every chunk, put it in the message
cache; claim everything and stop pulling; `origin[g]` starts empty ([P4]). Plan the pushes for each chunk in index order
with `choose_push(..., budget=R, at_source=True)` over `candidates_for_source` (= `connected_topic_peers()` if `UPLINK >=
STRIPE_UPLINK`, else `mesh`, minus known holders). Then send "the first copy of every chunk before any second copy"
(card 2). A peer's first chunk from the source follows a HAVE naming that chunk ([P4]). The mesh peers not chosen for a
chunk are announced it **at the chunk's acknowledgement** (`SOURCE_OFFERS = ACK`, the default since v0.9: the first HAVE
naming it from any peer, or the first window timeout of a copy), or at publish (`SOURCE_OFFERS = PUBLISH`: the pre-v0.9
rule, and what the research implementation does). "The source pushes each chunk to R = 2 peers. It never uses the
fast-class degree of card 17." With striping "each connection receives about 2N/C chunks". **Open**: at `ACK` a chunk
that is never acknowledged has no bounded wait before its offers go out.

**A forwarding node** (`forward`, for every index newly stored):

```python
holding = [p for p in mesh if peer_has[p][g].has(i)]          # [c4] the sender, normally
cands   = [p for p in mesh if p not in holding and p != from_peer]
budget  = max(0, R_NODE - len(holding))                       # [c3, c4, c11, c17]
targets = choose_push(f, cands, budget, at_source=False)      # 3.7 below
# push to targets (a push a full queue refuses is owed, i.e. offered instead); IHAVE bitmap to the other cands
# R_NODE = R_FAST (6) if the configured uplink >= FAST_UPLINK (500 Mbps), else R (2)
```

"At R = 2 a received chunk therefore goes on to one more peer early in its life, and to none late." Since v0.5 "A push
that does not happen is offered instead" (`unpush`, `owe`; closes F1).

**Whom to push to** (`choose_push`, card 16): if the budget covers every candidate, push all. Otherwise rank: peers the
guard demotes last; the rest by `popcount(peer_has | pushed)` (chunks the peer claimed plus chunks we chose to push it),
fewest first; ties by `tiebreak` (a finalised hash of (message id, peer id), larger first, then larger peer id). A
**forwarding node** then "draw[s] its targets at random among the peers the guard does not demote whose count is at or
below their median" (the "safer form" against under-reporters); "The source takes the ranking as it is." The **guard**
(`guard_fails`) demotes a peer that we have chosen to push at least `R_NODE` chunks of the group, the first more than
`GUARD_GRACE` (200 ms) ago, and that has sent no HAVE at all for the group.

**A peer joins the mesh** (`on_mesh_join`, since v0.8; closes F9): it is announced what the node can serve, one bitmap
per group.

### 3.8 SEACAST Lite: asking (§6): one ask per chunk at a time, move on, park

The spec's own summary: "A node asks for a chunk it lacks from one announcer at a time. Each ask has a window,
`IWANT_WINDOW`: if the chunk has not arrived when the window closes, the node asks an announcer it has not asked yet, or
else the one it asked longest ago (*the retry*). An ask written to a peer opens a *promise*. If nothing closes the
promise within `PROMISE`, the peer is *parked* for the chunk's group for `PARK_TTL`: the node stops asking it for that
group's chunks. When every announcer of a chunk is parked, the node asks each of them once more, after waits that double
(*the last resort*)."

- `may_ask`: refuses while an ask of the chunk is within `IWANT_WINDOW` (200 ms); arms `retry_offer` at `IWANT_WINDOW +
  RETRY_SLACK` (205 ms). **The promise starts at the write**, not at the decision (v0.5, closes F5).
- `retry_offer`: does nothing if the chunk is held, the pull stopped, the group expired, or another ask is in its
  window; candidates are announcers neither parked nor tied (none left: the last resort); announcers with an ask
  outstanding are passed over ("No second ask of a peer while one is outstanding", v0.8); pick the first untried in
  announcement order, else the least recently tried.
- **Offers**: `offered[p][g]` keeps every offer as a bitmap per connection and group (v0.5); `offers[a]` lists the
  first 16 announcers of a chunk in order; an announcer is in at most 256 such lists; announcers beyond the list are
  tried in the node's **own order** (HMAC-SHA-256 under a secret drawn at start, v0.10), "which no peer can predict or
  arrange". An offer lives 30 s after the announcer's last offer of the group.
- **A promise closes without parking** when an authentic copy arrives from anyone, the group decodes, the peer's own
  copy waits for its block (a tie), its offers are dropped, or its connection closes (v0.5, F8).
- `promise_due`: `park[p][group] = now + PARK_TTL` (30 s); "k = 1: one broken promise parks p for this group only".
  "Parking affects only asks": pushes and answers continue; parks survive reconnection "as scores are".
- **The last resort** (v0.5, closes F2): armed when every untied announcer is parked; asks each parked announcer once
  more after `PROMISE * 2**n` (0.4, 0.8, 1.6 s, ...): "at most six such asks for a chunk within the 30 s an offer
  lives".
- **Open (F14)**: "an announcer that is never parked holds the last resort off": one whose connection closes before its
  promise falls due, or that never reads so the ask is never written.
- **Stop-pull** (§6.2): from the decode claim on, no asks for the group; pushes in flight still land.
- **Heartbeat gossip and pacing** (§6.4): at each heartbeat reset the IHAVE-limit counters, retry `held_back`,
  `drop_stale_waits`; send heartbeat gossip (the last 3 heartbeats' chunks) as IHAVE bitmaps to `max(D_LAZY,
  GOSSIP_FACTOR * n)` score-eligible non-mesh peers. **Paced gossip** (card 15): `on_pace_tick` every `HEARTBEAT/16`
  sends one peer's job per tick; a job older than one heartbeat is dropped.

### 3.9 SEACAST Lite: sending: the per-peer queue and the window (§7)

```python
W = ceil(uplink_bytes_per_s * (RTT_REF + TARGET) / CHUNK_BYTES)   # one window per node, card 14
```

With `RTT_REF` = 112 ms, `TARGET` = 20 ms and `CHUNK_BYTES` about 12 KB this is "69 chunks at 50 Mbps with 12 KB
chunks" (card reference, card 14): 6.25 MB/s x 0.132 s / 12 kB = 68.75. The window counts *chunks a peer is not yet
known to hold*, over all peers together:
- a slot is taken by a normal-lane chunk (push or answer); "The slot is taken before the chunk is chosen, so the window
  never decides which chunk";
- it is returned by a HAVE from that peer newly covering the index (from anyone's copy), by `WINDOW_TIMEOUT` (500 ms)
  after sending, or by the queue closing; a second copy to the same peer returns its slot at once;
- urgent control (HAVEs, acknowledgements, decode claims) never waits for a slot. **Open**: whether normal-lane control
  (IHAVE, IWANT, GRAFT, PRUNE) should bypass it.
- **The line**: writers waiting for a slot form one first-come-first-served line; a writer whose write has not
  completed keeps its place and others may take free slots before it (v0.10.7: earlier "a peer that stops reading could
  hold up a node's chunks to all its other peers"); `write_waits` wakes the next writer when a write starts to wait
  (v0.10.9).

`next_to_send(p)`: queue any owed answer if there is room; urgent entries first; if the normal lane holds a chunk,
acquire a slot (or WAIT in line); pop the **rarest** entry (card 9: the chunk the fewest `holders` hold; it never
overtakes a control-only entry; the earliest wins ties); `filter_entry`: **cancel** (card 8: drop if `peer_has` covers
it); **projection** (card 12: for an unsolicited push, drop if `popcount(has) + FAN_IN * popcount(sent & ~has) >= K`,
`FAN_IN` = 2, "one other pusher assumed as fast as us"; the skipped push is offered instead); drop asks for chunks held,
stopped, expired or tied; start promises; owed offers ride along as one IHAVE per group.

§7.3 (since v0.9): "A writer should hand a chunk to the transport only while the connection has less than one chunk
unsent." quic-go satisfies it (a stream write blocks until all but one packet is packed); over TCP it needs
`TCP_NOTSENT_LOWAT` about `CHUNK_BYTES` plus a multiplexer whose write waits (go-libp2p's yamux buffers 64 frames). Note
for operators: a deep FIFO at the access link holds "hundreds of milliseconds to a second of a slow uplink"; an AQM
(fq_codel, cake, PIE) keeps the standing queue at a few milliseconds and moves the backlog up to the queue, where cancel
and expiry can drop it.

### 3.10 SEACAST Lite: constants by version (§8.3)

Since v0.10.3 the constants come in three kinds: **limits** (same at every node; "Changing a limit changes the
protocol"), **bounds** (each node's own value within a bound another node needs) and **defaults** (each node's own;
"Nodes with other values work together"). The values are identical in the protocol text 0.5 (release v0.6), in v0.10.2
(`f08a90b1`) and in v0.12.0 / `main`, except where the last column says otherwise.

| constant | value | card | kind, note |
|---|---|---|---|
| `UNIT` | 16 KiB | 1 | default, the builder's |
| `MAX_CHUNKS` | 256 | 6 | limit; above 2 MiB of SSZ at the default UNIT the group is plain |
| `MAX_PLAIN_CHUNKS` | 8192 | 1 | limit |
| `MAX_SEGMENT_SIZE` | 32 KiB | 1 | limit (`2 * UNIT` in the code up to v0.10.2) |
| `MAX_HAVE_BYTES` | 1024 (8192 indices) | 7 | limit |
| `R` | 2 (3 without the code at 1 MiB) | 3, 11 | bound "at least 1" since v0.10.3 |
| `R_FAST` / `FAST_UPLINK` | 6 / 500 Mbps | 17 | "6: the knee, beyond which receivers' downlinks bind" |
| `STRIPE_UPLINK` | 1 Gbps configured uplink | 13 | "the first hop suggests it starts near eight times the peers' uplink, 400 Mbps in the all-home network" |
| `SOURCE_OFFERS` | `ACK` | 3 | exists since v0.10.3; v0.9-v0.10.2 announce at the acknowledgement only; v0.8 and earlier at publish only |
| `IWANT_WINDOW` | 200 ms | 5 | default (SEACAST main scales it below 50 Mbps, §3.13) |
| `RETRY_SLACK` | 5 ms | 5 | default |
| `PROMISE` | 400 ms | 5 | default |
| `PARK_TTL` | 30 s, per (peer, group), one broken promise (`PARK_K` = 1 in v0.5-v0.10.2's table) | 5 | default |
| offers | 16 announcers per id in order, an announcer in at most 256 lists, 30 s after its last offer of the group | 5 | default |
| last resort | each parked announcer once more per chunk, after `PROMISE * 2^n` | 5 | rule |
| `GUARD_GRACE` | 200 ms | 16 | bound since v0.10.3 ("about the round trip to the peer") |
| `FAN_IN` | 2 | 12 | default |
| `RTT_REF`, `TARGET` | 112 ms, 20 ms | 14 | default: the window is the uplink's bytes in 132 ms |
| `CHUNK_BYTES` | about 12 KB | 14 | default ("the encoded chunk at 1 MiB and the default UNIT") |
| `WINDOW_TIMEOUT` | 500 ms | 14 | default |
| pace tick | heartbeat / 16 = 43.75 ms | 15 | default |
| `MAX_IHAVE_MESSAGES`, `MAX_IHAVE_LENGTH` | v0.5: 4096 frames, 5000 ids (stock); v0.10.2: "the client's"; v0.10.3 and later: reference values 4096 frames and 5000 ids per peer and heartbeat | 3, 7 | stock gossipsub's 10 frames "would hold back most of a group's announcements, which come one per chunk" |
| `D_LAZY`, `GOSSIP_FACTOR` | 6, 0.25 | - | stock gossipsub |
| `GOSSIP_RETRANSMISSION` | 3 | - | stock; a bound "at least 3" since v0.10.3 |
| `HAVE_TTL` | 3 heartbeats after the peer's last HAVE for the group | 7 | "stock IDONTWANT expiry" |
| `PUSH_TTL` | 6 heartbeats after the last push | 16 | "the message cache's length" |
| `GROUP_TTL` | at least 7 heartbeats and the seen cache's lifetime | - | bound, "not fixed" |
| `LIVE_WINDOW` | not fixed (since v0.7) | - | bound: longer than a group needs to reach every honest node |
| `TOMBSTONE_TTL` | only for groups without a slot | - | bound |
| heartbeat, mesh, message cache | 700 ms; D = 8, Dlo = 6, Dhi = 12; 6 heartbeats, gossip from the newest 3 | - | "Prysm's gossipsub settings" |

"**Open: the push degree against payload size.** R is 2 at 1 MiB. The rule should be keyed on K rather than on the
uncompressed size, and is not yet fixed." The measurements used R = 4 at 256 KiB and below, 3 at 512 KiB, 2 from 1 MiB,
6 for 1 Gbps nodes (u2 README settings table; card reference, card 11). Living text v3's tuned schedule: push budget 6
with 4 KiB chunks from 32 to 128 KiB; the earlier settings from 256 KiB to 2 MiB; 32 KiB chunks, coded, at 4 MiB.

State and lifetimes (§8.1): a group lives `GROUP_TTL` after its last chunk or completion, ended sooner when its slot
leaves the live window; then only a **tombstone** (key and slot) remains until the slot leaves the window: "an expired
group never comes back" (v0.7). "Per-connection state is reset when the connection closes. A restarted peer usually
keeps its peer id, so this state MUST NOT be keyed by peer id alone." `park` is kept per (peer id, group) across
reconnections. Limits before state (§8.2): `MAX_PENDING_GROUPS` per peer for groups not yet bound to an installed block;
bounded deferred store with per-peer reservations; per-peer queue size is the client's ("urgency orders dispatch, not
admission. A dropped HAVE costs its window slot a timeout").

### 3.11 What changed after the version the post describes (CHANGELOG)

26167 §5 cites "release v0.6 of the repository, whose protocol text is version 0.5". Rule changes in the payload
protocol (`protocol.md`, now `seacast-lite.md`) since then:
- **v0.7** (2026-10-25): a group is named by `group_key = hash(group id, slot)`; a group whose slot leaves the live
  window is expired for good, with a tombstone; an IHAVE over gossipsub's IHAVE limits is recorded and its asks wait for
  the next heartbeat, where it had been ignored (F11); the source announces only to mesh peers it did not choose for a
  push.
- **v0.8** (2026-10-28): a peer that joins the mesh is announced what the node holds (F9); a waiting copy ties its
  sender to the root it names; no peer is asked again while an earlier ask to it is outstanding (both F6); a peer's
  dropped offers take its queued ask with them (F13); a rebuilt chunk names the block its sources name.
- **v0.9** (2026-11-10): the source announces a chunk at its acknowledgement; §7.3's transport rule.
- **v0.10** (2026-11-15): what waits for a block written as code with four new rules; level 1 checks the slot; IHAVE
  entries validated, an out-of-range bitmap penalised; announcers beyond the ordered list tried in the node's own secret
  order. v0.10.1: rewritten for readers. v0.10.2: no rule change.
- **v0.10.3**: constants in three kinds; IHAVE reference values; `SOURCE_OFFERS` choice. **v0.10.4**: an IDONTWANT
  entry that is not a HAVE bitmap is kept as a stock id; repository renamed `seacast-spec`. **v0.10.7, v0.10.9**: the
  window's line; `WantIndex` index little-endian.
- **v0.10.10 to v0.12.0**: proofs extended; in Lite only a fix (`on_have` and `on_ihave` check the unknown-groups
  limit, v0.10.12); v0.12.0 renames files only. **v0.13.0-rc.1** and `main` (2026-11-26): "No rule changed".

### 3.12 Where the measured implementation differs from the text (`seacast-lite-rationale.md` §9)

Figures 4 and 5 of 26167 "were rerun on an implementation with v0.5's rules and the source's paced HAVE"; the other
figures of that post and the earlier posts come from the implementation before them. Harness shortcuts that matter when
quoting numbers:
- "*No validation.* Chunks were accepted, claimed and forwarded on arrival, with no proof check and no block gate
  (section 3); the simulated slot has no blocks." Block propagation, gated forwarding and proof checks are not in the
  numbers. (26025: "with no blocks in the simulated slot, a node admits the first segment group it sees as that slot's
  commitment".)
- Wire: a 101-byte structured id (slot, synthetic block root, group, index, content id) instead of 56 bytes, a custom
  segment encoding, generated payload bytes, descriptor without `encoding`; WANT index big-endian.
- "*K was fixed at 64*"; the codec allowed up to 16,384 chunks.
- "*No decode.* Completion was counted at K distinct received chunks"; no decode, decompression or application checks
  ran, "so delivery's latency is not in the numbers"; no chunk was rebuilt, so measured tier 4 did **not repair**
  (repair measured separately with chunks handed over 5 ms after the K-th).
- Stop-pull as a harness gate; the fast class read from the link settings; striping set per cell (not by
  `STRIPE_UPLINK`); every heartbeat at the same phase; random draws from the global Go generator; the guard needed the
  window (so runs without card 14 also lacked card 16's guard).
- Behaviours that shaped the numbers: claims on arrival; after its decode claim a node still announced each new chunk
  to its mesh (about a fifth of honest HAVEs at ~70 connections); the source sent N cumulative HAVEs before the data
  (fixed 2026-10-07; rerun paces it); the source announced at publish; quic-go below the writer; R = 2 at 1 MiB and
  4/3/2 by size; control waits behind the window; slots freed by a HAVE from anyone; holder counts only increased; an
  ask for a claimed chunk was answered (0.1 % duplicates at home, 2-3 % with a datacenter builder; fixed 2026-10-07);
  promises not closed on decode; retries in peer-id order and stopped when all announcers were parked; asks dropped at a
  full queue still fell due; skipped pushes not offered.
- Living text v3 adds: §5's tuning used "Leopard Reed-Solomon codecs ... in place of the specification's code" (same
  group shape, different parity) and let a node "remember more announcements from a peer for the groups of which it
  holds a validated chunk"; "The simulator charges no time for coding".
- Two implementation bugs were found by comparing it with the text and fixed to match the text: "a stale ask erased a
  newer holding, and the source sent each mesh peer a holding per chunk, 128 of them, where the text had one" (26167
  §5); Figures 4 and 5 were rerun on the fixed code in living version 1.

### 3.13 SEACAST (main protocol, `seacast.md`): unbundling gossipsub

Status: "This document defines SEACAST, and its decisions are taken (§8). The toy runs its code ... It is not
model-checked, except that §4.1's JOIN and answered GRAFT ... were checked exhaustively for one link and one relation in
small bounds." The 26167 post called this "the draft of the next version"; it became `protocol-v2.md` at v0.6 and
`seacast.md` at v0.12.0.

**The idea.** "Gossipsub bundles its notions: a topic is the namespace, the unit of subscription, the unit of the mesh,
the scope of scoring and the rendezvous ... This document unbundles them. What a node receives (*interest*), what it
does for others (*duty*), whom it pushes to and for which indices (the *push relation*, per family and colour), whom it
tells what it holds (the *announce relation*), and where it finds peers (*rendezvous*) are five separate things, each
with its own parameter. Variant C of the posts, one topic per index with everyone subscribed, and `seacast-lite.md`, one
topic with one mesh, are two settings of the same protocol" (§0). The post 26167 §2 summarised it as interest, duty and
relations ("A subscription bundles all four into one").

**Six parts** (§0): joins and relations; Informed Diffusion (push into interest, holdings and offers, asks); completion
and repair; informed scheduling (local: byte window, projection, next entry, pacing, ask window); source distribution
(local: batch order, striping, paced holding; "any node holding chunks first is a source"); wire bindings.

**Object type** (§1.1), "a protocol parameter" that the consensus side supplies:

```python
class ObjectType:
    name: str
    index_count: Callable[[Header], int]             # N
    threshold: Callable[[Header], int]               # K
    verify: Callable[[Chunk, Optional[Header]], Result]   # level 1: ACCEPT | REJECT | DEFER
    decode: Callable[[Dict[int, Chunk], Header], Optional[Dict[int, Chunk]]]   # level 2
    header_of: Callable[[Chunk], Optional[Header]]   # None: gate closed
    project: Callable[[Chunk], List[Tuple[GroupId, int]]]   # every (group, index) a chunk fills
    cross: Callable[[GroupId, int], List[Tuple[GroupId, int]]]
    family: Callable[[GroupId], FamilyId]            # the relation key
    derived_interest: Callable[[GroupId, Optional[Header], NodeId, Join], Bitmap]
    params: TypeParams                               # M, F_LO, F_HI, D_OUT, D_OUT_FAST, D_OUT_MAX, SYMMETRIC, PRUNE_BACKOFF,
                                                     # MAX_RELATIONS, MAX_INDICES, ANNOUNCE_EXTRA, EAGER, DECODE_AT_K, DECODE_LATER,
                                                     # REPAIR_TO, REPAIR_BUDGET, DEFER_WINDOW, REPAIR_SAMPLE, SAMPLE_WAIT, REPAIR_REASK,
                                                     # START_DELAY, SERVE_LIMIT, SAMPLE_RETRY, SAMPLE_RETRY2, SAMPLE_COVER, COVER_HIGH,
                                                     # ROUTE_HOPS, FORWARD_LIMIT, EVIDENCE
```

The three object types written out (§1.1 table):

| | payload (`seacast-lite.md`) | column (PeerDAS) | row (RowDAS, EIP-8371) |
|---|---|---|---|
| a group | one descriptor's chunks at one slot | one column of one block | one row of one block |
| group id | `group_key(group_id(descriptor), slot)` | `(block_root, column)` | `(block_root, row)` |
| N | `descriptor.count` | the blob count | `NUMBER_OF_COLUMNS` = 128 |
| K | `ceil(total_length / segment_size)` | N ("no code across blobs") | 64 |
| verify | Lite's `validate_chunk` | `verify_cell_kzg_proof_batch` (one cell index, many commitments) + slot check; DEFER before the header | same, one commitment, many cell indices |
| decode | any K -> all N, or None | cells present if all are; nothing rebuilt inside a column | `recover_cells_and_kzg_proofs` from 64 |
| header_of | the descriptor (design A in chunk, or B in bid) | `PartialDataColumnHeader`, validated once per block | same header |
| project | `[(g, i)]` | `[((root, c), b), ((root, row b), c)]`: a cell fills its column and its row | the same two |
| family | one family | the column index | the row's subnet (`ROW_SUBNET_COUNT` subnets) |
| derived_interest | all | the whole column if `c in get_custody_groups(node_id, cgc)` | the whole row if it is the node's row subnet |

"Blobs travel as columns and rows" (26167 §2).

**Interest and duty** (§1.2), declared per link and object type in the JOIN:
- interest `ALL` (the whole object; complete at K and a decode, or every index without a code); `DERIVED` (computed by
  both ends from node id and the JOIN's `custody_count`, "so a custodian never has to say what it wants"); `DECLARED`
  (told per group and peer in a WANT; "a sample is declared this way"; a standing request, so "a sampler needs no offer
  and no promise timer, and the peer learns nothing about the sampler's other samples");
- duty `FORWARD` (holds push and announce relations and forwards into others' interest) or `NONE` (receives only).
  "Serving is independent of duty: any node answers asks for what it holds, within the serving limit."
- Roles: "A sampler joins as `(DECLARED, NONE)`; a custodian joins as `(DERIVED, FORWARD)`; every node on the payload
  joins as `(ALL, FORWARD)`." Interest and duty are per link.

**Relations** (§1.3-§1.4): per link, object type and family, a directed **push relation** (`push_out`, `push_in`: sets
of colours, negotiated by GRAFT/PRUNE with direction OUT/IN/BOTH, not necessarily symmetric: "a node's uplink sizes its
out-relations (card 17), and its need sizes its in-relations") and an **announce relation** (always every peer that may
push to it plus every peer it pushes to; beyond that `ANNOUNCE_EXTRA` = `ALL_JOINED` / `SAMPLE` / `NONE`). The
**suppression scope** of a group is the set of peers that may push it to us (Lite: the mesh). **Colours**:
`colour_of(g, i) = i % M`; "With `M = 1` every link carries every index: this is `seacast-lite.md`'s mesh. With `M = N`
each index has its own pusher set: these are variant C's independent meshes, on one neighbourhood." A node keeps
between `F_LO` and `F_HI` in-pushers per family and colour (the floor). **Sampling links and the coverage floor**
([D12]): a node that samples keeps at least `SAMPLE_COVER` (2) links that serve each family; a high-custody peer counts
for at most `COVER_HIGH` (1) families; shortfalls closed with sampling-only links joined `(DECLARED, NONE)`.

**Holdings vs offers, two claims** (§1.5): a *holding* ("I hold these, verified") suppresses pushes, acknowledges, and
counts the sender as a holder; an *offer* ("you may ask me for these") only feeds the offer table. A holding carries
`claim_all` (the decode claim, at K) and `complete` (my interest is satisfied); both unverified: "a claim not followed by
the chunks it implies counts against the claimant (R5)". Completion is per interest (a row member is complete at K = 64
cells). **Evidence** (fraud proof) is a hook; "No object type defines one in this version" ([D6]).

**Messages** (§2):

```python
class Join(Container):   object_type: TypeId; interest: InterestKind; custody_count: uint64; duty: Duty; colours: uint16
class Graft(Container):  object_type; family: FamilyId; colour: uint16; direction: Direction; answer: boolean
class Prune(Container):  object_type; family; colour; direction
class Have(Container):   group: GroupId; bits: Bitmap; offer: boolean; claim_all: boolean; complete: boolean
class Want(Container):   group: GroupId; bits: Bitmap; standing: boolean; hops: uint8; probe: boolean
class ChunkMsg(Container): group: GroupId; index: uint32; data: bytes; proof: Proof; header: Optional[Header]
class Evidence(Container): group: GroupId; body: bytes
```

"WANT is per recipient ... what the sender asks *this* peer for, not what it lacks"; there is no third "need" bitmap
([D2]). `standing` = also answered when the chunks arrive; `hops` = forwarding steps left for a routed sample request;
`probe` = "the one ask that verifies a peer's claim", answered "whatever the asker's holdings say, once per asker and
group".

**Sampling** (§4.10, LiteDAS-style two phases): at block arrival every sample is asked at once, one peer each, as a
standing WANT (no promise timer): a link that serves it directly, else a routed request through a forwarding link
(`ROUTE_HOPS` = 1, i.e. "FullDAS's two hops"); after `SAMPLE_RETRY` (2 s in every measurement; "LiteDAS suggests 4 s")
the second phase asks another peer with wait `SAMPLE_RETRY2` (0.5 s), at most `SAMPLE_OUTSTANDING` (4, a node setting
since v0.11.1) second-phase asks in flight per block; a peer whose wait ran out is parked for the group.

**Repair for DAS types** (§4.6, [D4]): EIP-8371's phases: row reconstructors (64+ columns) decode their subnet's row at
K; supernodes rebuild rows still short at the second phase's delay (1 s); any member at the third's (2 s), each with up
to 0.2 s jitter; rebuilt cells pushed to the custodians lacking them; `DEFER_WINDOW` 1 s (a peer's claim defers our
decode while one probe verifies it); `REPAIR_FLOOR` ≥ 1 link to a custodian of each column a rebuilder does not
custody; rows are not pushed (`EAGER` off) and rows' `START_DELAY` is 1 s ([D8]); rows' `SERVE_LIMIT` 64.

**Scheduling differences vs Lite**: one window per node over all object types **in bytes** (`W_BYTES = W *
CHUNK_BYTES`; "an empty window always takes one chunk"); **the ask window follows the uplink** (§4.13):
`IWANT_WINDOW = 200 ms * max(1, ASK_UPLINK / UPLINK)` with `ASK_UPLINK` = 50 Mbps, "200 ms at 50 Mbps and above, 1 s at
10 Mbps"; the promise stays 400 ms ("A slow honest peer can now be parked before the asker has moved on from it"; a
per-peer promise `max(PROMISE, srtt + 4*rttvar)` is permitted as local policy, decided 2026-11-13). This is the "next
version's draft scales that wait with the uplink" of 26167 §4.

**The five designs as settings** (§6.2): tier 4 (payload, M = 1, ALL/FORWARD, SAMPLE gossip; the regression); variant
C (M = N); PeerDAS custody (columns, DERIVED by `cgc`, ALL_JOINED, supernodes keep rows); RowDAS (columns and rows, rows
not pushed, row pull delay 1 s); FullDAS sampling (DECLARED/NONE, standing WANT per sample). "All five run in the toy."
Lite as a setting (§6.1): interest ALL, duty FORWARD, M = 1, push relation = the mesh (`SYMMETRIC`, F_LO 6, F_HI 12,
D_OUT 8), announce = mesh + heartbeat gossip; five rule differences "which no recorded cell exercises" and one that a
recorded cell shows (a repeated holding bit frees window room: `without-a` cell p50 432 -> 429 ms).

**Decisions** (`seacast-decisions.md`): [D1] identity and bindings (a protocol of its own, carried by bindings; decided
2026-11-13; "The extension alone was not taken: it gives up interest without subscription and the floor and direction
of the push relation"); [D2] two bitmaps, WANT per recipient, no need bitmap; [D3] two claims; [D4] repair parameters
(EIP-8371 phases, rebuilt cells to custodians lacking them, `DEFER_WINDOW` 1 s, `REPAIR_BUDGET` off, repair floor ≥ 1);
[D5] announce width (`ALL_JOINED` for columns and rows; `NONE` permitted for columns, never rows); [D6] payload
consistency route: none (fraud proof, payload-in-blobs and a 2D layout "not taken here"); [D7] groups per column and
per row with cross-fill; [D8] row pull delay 1 s; [D9] a sibling document, not one document; [D10] colours `M` a
parameter with no default (measured at 1 and N only; 1 < M < N open); [D11] JOIN = (interest, duty), rendezvous =
gossipsub topics per family with the ENR beside them ("The ENR alone was not taken"); [D12] a sampler's reach (coverage
floor 2, LiteDAS's second phase, routed requests of one step).

Measured on the main protocol so far: only a **column proxy** in the research harness, "with checking a cell taken as
free, not PeerDAS": "a block of 32 blobs as 128 columns of 32 cells, each node taking the eight columns its custody
assigns", 500 nodes, 1 Gbps source, others at home: 99 % hold their columns about 0.7 s after publish; median node
receives about 1.3 copies of its columns' data (26167 Figure 2). "No client or full simulation runs it yet."

### 3.14 Bindings (`seacast-bindings.md`; the post 26167 announced three, the spec now has four plus a draft)

26167 §2 (Oct 21): "The next version's draft writes out three: SEACAST as a libp2p protocol of its own; SEACAST onto
gossipsub, through gossipsub's Partial Messages extension ...; and the wire of the research implementation, a modified
gossipsub." Since 2026-11-21 they are named by carrier:

1. **libp2p stream binding** (§2): protocol id **`/seacast/2.0.0`**; one outbound stream per peer; frame :=
   `uvarint(len(kind || body)) || kind || body` (length ≤ 3 bytes). Encoded message kinds (§1.1): `0x01` JOIN, `0x02`
   GRAFT, `0x03` PRUNE, `0x04` HAVE (holding or offer), `0x05` WANT, `0x06` CHUNK of the payload (Lite's `Chunk`,
   snappy), `0x07` CHUNK of a cell (`CellChunk`, snappy), `0x08` EVIDENCE (reserved). Types: `TypeId` uint8 (payload 0,
   columns 1, rows 2); `FamilyId` uint16; `GroupId{type: uint8, key: Bytes32, index: uint16}` (35 bytes);
   `JoinMsg{object_type, fork_digest, interest, custody_count, duty, colours}`; `HaveMsg{group, flags (bit 0 offer, bit 1
   claim_all, bit 2 complete), bits}`; `WantMsg{group, flags (bit 0 standing, bit 1 probe), hops, bits}`;
   `CellChunk{group, index, cell: ByteVector[2048], proof: KZGProof, header: List[PartialDataColumnHeader, 1]}`. Sizes on
   the stream: JOIN 19, GRAFT 9, PRUNE 8, HAVE 42 + b bytes, a cell chunk 2,142 (4,790 with a 48-blob header). Unknown
   kinds skipped without penalty; a link carries a type only if both JOINs name the same `fork_digest`.
2. **Waggle binding** (§3): Waggle (`/waggle/1.0`, libp2p/specs#732, "one stream per topic ... one message type,
   `ObjectPieces{objectID, piecesMetadata, pieces}` ... no mesh and no scoring") carries the same encoding: `objectID` =
   the 35-byte `GroupId` (or `0x00` for JOIN/GRAFT/PRUNE); `piecesMetadata` = the encoded message (for a chunk, its kind
   byte); `pieces` = a chunk's compressed body. "Topics are per object type, never per family" (a per-family topic
   would disclose a sampler's samples). "SEACAST's rules take the place of the draft's dissemination prose."
3. **Gossipsub binding** (§4): Lite's wire (chunks as gossipsub messages; holdings in IDONTWANT, offers in IHAVE, asks in
   IWANT as magic strings); extra fields in **version 4** of the strings (holding: "HAVE" || 0x04 || group || flags ||
   bitmap; WANT: 43 bytes); offers by bitmap only. Open: strings for cell groups.
4. **Partial-messages binding** (§5): gossipsub with libp2p's Partial Messages Extension (libp2p/specs PR 685) and
   consensus-specs partial columns; "uses only gossipsub's existing topics, so a network can adopt it without new
   subscriptions". Gives up interest without subscription (except a sampler's), the push relation's floor and direction,
   the answered GRAFT, and scoring on SEACAST's own messages; extension fields needed for duty, M, colour, standing,
   hops, probe.
5. **Native QUIC binding** (§7, draft, not normative): a control stream and one stream per chunk; cancel of a written
   chunk by stream reset; lost bytes delay only their own chunk; open items in §7.9.

The capability table (`seacast.md` §7) lists what each binding gives up. "A node MAY speak more than one binding, and
negotiates per link which one a peer takes." On gossipsub wires a sampler subscribes to nothing; "a node accepts a chunk
on a topic it has not subscribed to only as the answer to a WANT it sent" (bindings §6).

### 3.15 The formal side (`formal/`)

Four layers (formal/README.md):
1. **Quint model** `formal/diffusion.qnt`: §4-§7 of the payload protocol for **one group**, written by hand at v0.4's
   rules with v0.5's fixes as switches; "stays at v0.5's rules and is not ported further". Instances: "Three or four
   nodes, one group of K = 1 or 2 data chunks out of at most N = 4." Time is free ("Links are FIFO and deliver at any
   time; a timer fires at any time after it is armed"); random choices are nondeterministic; adversaries: a node that
   answers, forwards and acknowledges nothing and sends up to three announcements/HAVEs of its choice, forged chunks,
   an inconsistent code, equivocation (other block committing the same group). Not modelled: heartbeat gossip and
   pacing, card 17, offer-table limits, timed lifetimes such as `PARK_TTL`, several groups, restarts.
   - **TLC, K = 1** (triangle, N = 2, R = 1, one window slot, eager writers, v0.5 rules, `x3k1e_pick`): complete, no
     violation, "3,283,843 distinct states, depth 36; under ten minutes on six workers"; eventual completion `<>[]Quiet`
     under weak fairness. Caveat: "**Nobody asks on this instance**", so ask/promise/park properties hold trivially
     there.
   - **TLC, K = 2** (N = 3, `x3k2n3e_rev`): every state within depth 29 (168 M distinct states), stopped at the
     deadline after eight hours on six workers.
   - **Simulation**: Quint's random simulator on 30 rows, up to 5,000 traces per row (20,000 where marked), 600-1,200
     steps.
   - **Toy monitors**: five properties checked on 12 toy cells (seeds 7-9, "about 47 million events").
   - Properties (all "holds" for v0.5): A1 no honest node penalises an honest one ("the claim wins"); S1 no ask for a
     held chunk or after stop-pull; W1/W2 window accounting and no lost wake-up; P4 the source's HAVE names only chunks
     written plus the receiver's first; O1 an honest announcement names only servable chunks; D1-D5 (nothing but HAVEs
     after drop; no park for an answered or never-written ask; no ask past lifetime; no park from a closed connection;
     nothing stored past lifetime); L4/L5 forged chunks count only against the forger and discharge no promise; Q1/Q3
     completion and quiescence.
   - **Findings F1-F10** (on v0.4): F1 a push skipped by projection still counted as pushed, so its target was never
     offered the chunk ("a triangle, a ring or a node with one peer never completes"; TLC's shortest stall 20 steps);
     F2 one slow answer parks a node's only provider; F3 an answer waiting for its block parks the sender; F4
     `retry_offer` lacks an expiry check; F5 a peer parked for an ask that never left; F6 equivocation stall (open in
     v0.5-v0.7, closed in v0.8 by ties and no second ask); F7 a push refused by the deferred store is lost; F8 a
     promise outlives its connection; F9 nothing re-offers a new connection what the old one lost (open in v0.5-v0.7,
     closed in v0.8 by the mesh-join announcement); F10 a decode returning after expiry stores the group again. "Version
     0.5 fixes eight of the ten." Later: F11 (IHAVE over limit ignored; found by the no-stall proof, closed v0.7), F12
     (relabelled copies; **open**), F13 (dropped offers leave their ask; closed v0.8), F14 (an announcer never parked
     holds the last resort off; **open**).
   - Wire arithmetic (`formal/wire/check_wire.py`) for every K a coded group can have and every compressed length.
2. **Veil / Lean proofs** (`formal/veil/`): state machines written by hand; properties "for any number of nodes, groups
   and chunk indices and every interleaving"; Lean's kernel checks every obligation ("the SMT solver is not trusted").
   Results: `ClaimWins.lean` + `SenderFault.lean`: **A1 at all four places the text penalises** (an ask for a claimed
   chunk; a chunk failing level 1, slot included; a malformed HAVE; a malformed IHAVE bitmap); `NoStallTransport`,
   `NoStallAsk`, `NoStallCount`: **no stall (Q1)** for one object, mesh changing and connections closing allowed;
   `NoStallEquiv`: Q1 under equivocation for nodes the source reaches through nodes that installed the builder's block,
   given no relabelling; `*Adv.lean`: Q1 with malicious peers for honest nodes reachable through honest nodes;
   `QuietRanking` + `quiet` theorems: Q3 (runs go quiet with finitely many nodes and weak fairness once the environment
   stops); `Agreement.lean`: level 2 all-or-none and "two honest nodes never deliver different payloads", "under the
   codec's assumptions ... an MDS code and a binding hash among them". The models "are of v0.8's rules, with four later
   changes" (the source's announcement at the acknowledgement, level 1's slot check, the IHAVE bitmap penalty, dropping
   an adversary's tie whose slot left the window). Assumptions of no-stall: honest builder code, one block every node
   installs, a single object within the pending-group limits, "no traffic outside the mesh (heartbeat gossip and the
   source's stripes are left out)", "lifetimes that outlast diffusion", "a sending window that lets every queue drain,
   which is checked on small instances only", and at `SOURCE_OFFERS = ACK` the chunks acknowledged on the source's links.
   - The **one-rule-at-any-size result the post 26167 described** (v0.6.1): "this rule never penalises an honest node"
     (A1 for asks), under the assumption "that a node keeps an expired object's id until none of that node's claims for
     the object remain ... Version 0.5 does not ensure this assumption" - since v0.7 the live window and slot-fixing
     group key make that assumption unnecessary for groups with a slot (living text §7: "The proof then needs no bound
     on queues, the transport or clocks, only that each node's window moves forward and that an object's key fixes its
     slot"). Rules shown necessary: the writer's filter on queued asks, IWANT before IDONTWANT in a frame, in-order
     RPCs, and at least one of v0.5's two expiry rules (counterexamples found by the solver).
3. **Lean twin** (`formal/twin/`, since v0.10.7/v0.10.8): a function-by-function executable Lean transcription of both
   documents' Python, checked against the toy by **trace replay** (`check.sh`); "it checks the copying, not the rules".
   Its published record is v0.11.1's run.
4. **Refinement, a first piece** (`formal/refine/`): relates the twin's asking path (`retry_offer`, `promise_due`) at
   one node and one chunk to the Veil model `NoStallEquiv`; "The piece is not a proof that the twin satisfies the
   model's properties."

Honest summary in the repo: "none of them yet proves that `seacast-lite.md`'s code has the properties proved of the
models. Even with a whole refinement, the last link, from the twin to the code, stays replay."

### 3.16 The toy simulator (`toy/`): what it is and how a reader can try it

"`extract.py` takes every `python` block of the document, in order, and the toy executes that code once per simulated
node, with each node's state in its own namespace. The document stays the source of truth: change it, and the next run
executes the change." Pure Python, standard library only (tested with 3.12). "It is not a measurement." Files:
`extract.py`, `node.py` (a node: the document's code + the helpers §8.1 lists), `bits.py`, `wire.py` (stand-ins and the
bytes each message is charged), `sim.py` (event loop, links, source, heartbeat, measurements), `scenario.py` (latency,
connections, mesh, bandwidth classes), `run.py` (CLI), `check.py` + `golden.txt` (regression), `xcheck.py` (load the
harness's network), `graft_check.py`, `invariants.py`, about 50 `*_known.py` known-answer scripts.

Network model: the harness's geographic latency model ("five regions ... Seed 7 prints the harness's own line, one-way
mean 56 ms, p10 8, p50 61, p90 99"); a random 70-regular graph and a gossipsub mesh kept between 6 and 12 around D = 8;
per-node uplink shared equally among connections with something to send (processor sharing, "the fluid limit of the
harness's FQ-CoDel"), FIFO downlink; one entry at a time per connection in the transport (`--send-buffer 1`, default
since 2026-11-15). Not modelled: QUIC congestion control, CoDel drops, processing time; chunks carry no bytes; proofs
always check; a decode takes 5 ms (`--check-ms`); every block installs at publish (except `--late-block`); no expiry; no
closes (except `--churn`).

Commands (toy README; run from `toy/`):

```
python3 run.py --net home --seed 7                 # tier 4 in the all-home network, 500 nodes, 6 payloads
python3 run.py --net dcb20 --seed 7 --without 17   # datacenter builder, card 17 off
python3 run.py --net home --stripe on              # every source stripes, as the harness's tier-4 cells did
python3 run.py --net home --rebuilt none           # nothing rebuilt, as in the harness's tier-4 cells
python3 run.py --latency-only --seed 7
python3 run.py --nodes 100 --msgs 4                # the README's quick run
python3 check.py                                   # 15 cells, 60 nodes, 3 payloads: event digests vs golden.txt
python3 run.py --doc seacast --setting t4|c|custody|rows   # the main protocol's settings
```

Main options of `run.py` (from its argparse): `--net {home, dc20, dcb20, bld}` (home: all 50/100 Mbps; dc20: 20 % at
1 Gbps, home builder; dcb20: same with a 1 Gbps builder; bld: the 1 Gbps builder alone), `--seed` (7), `--nodes` (500),
`--msgs` (6), `--payload BYTES`, `--degree` (70), `--without` (comma-separated card numbers), `--stripe {rule,on}`,
`--uplink {ps,rr}`, `--wire {v03,standalone}`, `--send-buffer`, `--rebuilt {push,hold,announce,none}`, `--fault
wh<pct>|sil<pct>` (withholders / silent nodes), `--loss-data <pct>`, `--up`, `--down` (Mbps), `--topology <harness
dump>`, `--xcheck`, `--dc-mbps`, `--builder-mbps`, `--latency-only`, `--digest`, `--doc {lite,seacast}`, `--setting
{t4,c,custody,rows}`, `--source-offers {on,off,late,publish}`, `--promise`, `--promise-mode {fixed,uplink,peer}`,
`--ask-uplink`, `--ihave-limits`, `--late-block`, `--churn`, `--upkeep`, plus many custody/rows/sampler options
(`--blobs` 32, `--cgc` 8, `--supernodes`, `--withhold`, `--samplers`, `--samples` 8, `--sample-retry` 2.0,
`--sample-cover`, `--route`, `--row-delay` 1.0, `--phase2` 1.0, `--phase3` 2.0, ...).

Output: "A cell ... prints what the harness prints for each payload: the receivers' p50 and p99 completion time (the
K-th distinct chunk, from the publish instant, nearest rank) and the bytes each node received, in copies of the
compressed payload, chunks and control apart. Payloads 2 to 6 are the warm ones." A 500-node cell takes "about five
minutes on one core and about 250 MB". With `--topology`/`--xcheck` it also prints the harness's `xcheck` invariant
line (budget, window, overlap, late, fault: counts that must be zero apart from lawful cases). `check.py` "compares a
hash of every event each node processes with a recorded one, so an edit meant to change nothing is seen to change
nothing". Recorded example: the `push` cell's warm median is 427 ms; with stock IHAVE limits (`ihave-limits` cell)
26,799 asks are held back and the median goes to 512 ms; with 18 of 60 nodes installing blocks 400 ms late
(`late-block`) the median goes to 635 ms because "A chunk pushed to a late node holds its slot until that node's HAVE
covers it" (toy README "Checking a change").

Known differences from the harness: "Without congestion control, a sender is never held back by a slow receiver, so the
toy's byte counts run above the harness's"; "The toy's repair costs more extra bytes than the harness's ... and why is
not known yet".

### 3.17 How SEACAST relates to EIP-8411 (and the PRs)

**EIP-8411 on master (`41ba25cc`, 2026-09-30; only commit)**, Draft, Networking, requires 7732, created 2026-09-05,
authors Kamil Salakhiev, Csaba Kiraly, Potuz, Raul Kripalani, Satyajit Das; discussions-to
ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613. Content: topic `execution_payload_chunks`
replaces `execution_payload`; `TOTAL_EXECUTION_PAYLOAD_CHUNKS` = 64; `CHUNK_INCLUSION_PROOF_DEPTH` = 6;
`MAX_PAYLOAD_CHUNK_SIZE` = `MAX_PAYLOAD_SIZE // 64` = 163,840 bytes; `ExecutionPayloadBid.payload_chunks_root` =
`hash_tree_root(Vector[Bytes32, 64])` of SHA-256 chunk hashes; envelope loses `beacon_block_root` ("not known at the
time of envelope construction"); `PayloadChunk{payload_chunks_root, index, chunk, chunk_inclusion_proof, slot,
beacon_block_root}` (slot and root are "unauthenticated hints"); chunks = `ceil(len/64)`-byte slices of the serialized
envelope, no padding, trailing chunks may be empty; seen-cache additions `payload_chunks_roots`, `payload_chunk_tuples`;
gossip validation ([IGNORE] slot, [REJECT] index < 64, [IGNORE] root seen from a valid bid, [REJECT] proof, [REJECT]
block root mismatch once the block is known, [IGNORE] first-seen per (root, index)); "A chunk that passes these
validations MUST be forwarded immediately, without waiting for the remaining chunks or for the beacon block". Erasure
coding and a `bal_chunks` topic are "Open questions". Rationale for 64: "not derived from measurement ... for forward
compatibility in case we decide to extend protocol erasure coding via `c-kzg`, which segments data into 64 chunks and
extends them to 128".

**Relation.** 26167: "Nor is SEACAST EIP-8411 at `41ba25cc`, which specifies a smaller protocol, close to SEACAST's
first tier." 26151: tier 1 "is the tier EIP-8411 advocates for: at revision `41ba25cc` it specifies the chunks, 64 of
them with their root in the bid, in its own encoding, and leaves batch publishing to the publisher." Differences between
EIP-8411 master and SEACAST Lite's tier-1 card: fixed count 64 (SEACAST: fixed size 16 KiB, count follows size; "Fixed
segment size behaves better than fixed segment count"); no compression before chunking, no code; commitment = SSZ
`hash_tree_root` of chunk hashes (SEACAST: its own Merkle tree with domain-separated leaves, over the descriptor's N
chunks); the EIP verifies chunks against a *bid* seen on the bid topic, before the block (SEACAST Lite: only against an
installed block, "Do not forward a chunk whose block is not installed"); 56-byte structured ids and HAVE bitmaps absent
from the EIP. In call #10 Kiraly said local-policy cards can be used "without changes to 8411 ... just by using 8411 as
it is" (transcript 01:10:25).

**PR #12671 (dknopik, opened 2026-11-17, open)**: moves the chunks onto a **Waggle** topic; `ChunkMetadata{slot, have,
request}` bitmaps; dissemination parameters (as quoted in #12674's table): `PUSH_PEERS` 2, `PUSH_PHASE` 250 ms,
`ANNOUNCE_INTERVAL` 50 ms, `MAX_REQUESTS_PER_PEER` 1, `REQUEST_DELAY` 100 ms, `REQUEST_TIMEOUT` 500 ms +
`REQUEST_TIMEOUT_PER_BYTE` 16 us, `MAX_UNANSWERED_REQUESTS` 1. Kiraly's card mapping of #12671 (comment 2026-11-19):
card 1 same; 2 not there; 3 same (`PUSH_PEERS`, announce to the rest); 4 "another form: pushing stops 250 ms after the
first chunk"; 5 "in part"; 6 not there (#12674 adds it); 7 same (`have`); 11 same value; 16 "another rule: the peers
with the fewest pending messages"; 8-10, 12-15, 17 absent. He proposes "SEACAST Tier 3 with cards 7 to 11" as the
recommended schedule, and notes "Tier 3 pushes and announces within a mesh of about 8 peers, where this PR uses every
connection; how nodes form such a set over Waggle is open."

**PR #12674 (cskiraly, opened 2026-11-19, draft, stacked on #12671, 6 commits up to 2026-11-22)**, "adapted from
SEACAST": (1) a **chunking descriptor** in the bid, `PayloadChunksDescriptor{scheme: ChunkingScheme(uint8),
chunk_count: uint64, chunk_size: uint64, chunks_root: Root}` plus **`envelope_root`** (`hash_tree_root(envelope)`,
checked by consensus; "Consensus fixes only the descriptor's fields and their types", so new schemes can ship by client
upgrade; "The bid grows by 49 bytes over #12671 (81 over Gloas)"; `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE` 197,013);
`MAX_EXECUTION_PAYLOAD_CHUNKS` = 2^11 = 2048, `CHUNK_INCLUSION_PROOF_DEPTH` = 11 ("Proofs grow from 6 to 11 hashes"),
`MAX_PAYLOAD_CHUNK_SIZE` = 2^18; `CHUNKING_SCHEME_PLAIN` = 0 with `PLAIN_CHUNK_SIZE` 16,384 (640 chunks at the 10 MiB
`MAX_PAYLOAD_SIZE`); `CHUNKING_SCHEME_RS` = 1 with `RS_CHUNK_SIZE` 16,384 and `RS_MAX_GF8_DATA_CHUNKS` 128 (GF(2^8) up to
128 data chunks, GF(2^16) above), Leopard-RS layout, 8-byte length prefix and zero padding, receivers "regenerate parity
and check the descriptor"; `assets/eip-8411/rs_scheme.py` "reproduces klauspost/reedsolomon v1.12.5 vectors"; (2) the
Rationale proposes coding the *compressed* envelope "as SEACAST does", with two checks (a canonical compressor, or
"checking the set before the envelope, as SEACAST does") - left open; (3) "leave dissemination scheduling to nodes":
#12671's rules become the *recommended* schedule; "Announcing a changed `have` and serving a request stay required";
`MAX_REQUESTS_PER_PEER` becomes a floor every node serves; a reserved flags byte in `ChunkMetadata` and a kind byte in
`piecesMetadata` "so that later mechanisms both ends must support need no new version of the topic"; later commits:
disseminate when the builder reveals, and let a requiring EIP assign schemes and kinds. Codec benchmark in the PR body:
"1.8 ms for 64 + 64 chunks of about 11.6 KB over GF(2^8) and 8.6 ms for 256 + 256 chunks of the same size over
GF(2^16)" (one AMD EPYC 9254 core, decode from half data/half parity, regenerate parity, hash the tree). Question to
co-authors: "should the bid carry both commitments?" No reviews or comments by other people on #12674 as of 2026-11-27.

**PR #12535 (nerolation, opened 2026-10-17, open; approved by one reviewer 2026-11-16)**: "Separate the EIP-7928 block
access list from the rest of the EIP-8411 payload envelope before serialization and place its bytes first in the
authenticated chunk stream, allowing earlier BAL reconstruction without another gossip topic or Merkle commitment." Adds
`block_access_list_size: uint64` to the bid and to `PayloadChunk`; builder "SHOULD publish chunks intersecting the BAL
prefix before the remaining chunks"; bid bound +40 bytes. Kiraly (2026-10-25): "I would hold back on merging anything
like this in the spec before we arrive to the CFI decision, also because it conflicts (in text, not in essence) with
other updates in preparation"; his simulations suggest "the best compromize for now is simply releasing the BAL segments
first, without any further priority enforcement". nerolation agrees not to merge without broad consensus.

**Hegota status**: forkcast `src/data/eips/8411.json`: Proposed (ACDC #187, 2026-09-17), **Considered** (ACDC #190,
2026-10-29); champion Kamil Salakhiev. P2P call #11 (2026-11-18): "EIP-8411 is CFI for Hegota; scope may be
reconsidered pending upcoming ACDC discussions".

### 3.18 How the ECBroadcast comparison was run

- **Adapter**: "ECBroadcast runs on its own engine, unmodified, behind an adapter to libp2p's streams; only the adapter
  is ours, and all three run over the same QUIC stack, libp2p's, inside the simulator" (26167 §3). Code: prysm snapshot
  `fe605ca7e3`, `beacon-chain/p2p/segmentintegrationtest/ecrs_test.go` (copy:
  `raw/seacast/code/ecrs_test.go.txt`): "ethp2p's erasure-coded broadcast (ECBroadcast) with its Reed-Solomon strategy,
  run unmodified (vendored in ./ethp2p) on the harness's own network through the ecbridge adapter ... every node runs
  ethp2p's engine on every one of its connections, and no gossipsub topic is joined."
- **Settings**: "those of ethp2p's benchmarks (sim/configs/500n-2mb-rs.yaml at 78452f02c9): RS-ChunkLen with 16 KiB
  chunks and as many parity as data chunks, ForwardMultiplier 4, routing bitmaps on from the first chunk (threshold 0)";
  code: `rs.NewScheme(rs.Config{ChunkLen: 16384, ForwardMultiplier: 4, BitmapThreshold: 0})`. Payload: the compressed
  message (SSZ then snappy), the same bytes the segmented arms code. Bytes counted above the libp2p stream (chunk
  payload + selectors, preambles, bitmaps, chunk headers, multistream lines). Under synctest decoding takes no virtual
  time.
- **Connections**: "Its own benchmarks connect each node to 8 peers; our simulator runs no fewer than 16 connections per
  node. Sessions that span every connection matter more as a node's connections grow." Figure 4/5/6 use **16**
  connections per node; the earlier posts used **about 70** (degree 70, as in Prysm), where "ECBroadcast takes 2.2 times
  SEACAST's time and four times its bytes on the all-home network". FullDAS's own configuration would need "about 32
  connections per node, so at our 16 we keep one of each" row/column.
- **The author's explanation and caveats**: "the difference is in what enters flight. ECBroadcast's sessions span every
  connection. A node sends each chunk to up to four peers whose bitmaps lack it; the source has no such limit and sends
  to all its peers ... In these runs, most of ECBroadcast's bytes are duplicates that arrive before a cancellation takes
  effect. As we read it, the useful chunks wait behind those duplicates." "A sender-side window or sessions on fewer
  connections would move it toward SEACAST." Living text v3: "ECBroadcast was not tuned; tuning it could narrow the
  gap"; "the simulator charges no time for coding"; ECBroadcast "has not run under Shadow". With Shadow's FIFO queue in
  the harness, ECBroadcast got slower and heavier ("As we read it, CoDel's drops had been discarding duplicates in flight
  that ECBroadcast's receivers had already cancelled").

### 3.19 Lineage, as the post cites it (26167 §1; card reference "Lineage" lines)

26167: "Most of SEACAST's mechanisms are not new on their own; they come from decades of work on distributing content
over peer-to-peer networks." One line each on what SEACAST takes:
- **SplitStream** (Castro et al., SOSP 2003): splitting content into stripes so every node forwards a share; cited for
  chunk forwarding/scheduling and as the lineage of **striped publishing** (card 13).
- **CoolStreaming/DONet** (Zhang et al., INFOCOM 2005): P2P live streaming of chunks forwarded before the whole, and its
  **buffer map** ("a per-partner bitmap of the chunks held, exchanged to drive scheduling"), the lineage of HAVE bitmaps
  (card 7).
- **PULSE** (Pianese et al., 2007): P2P live streaming chunk scheduling; with Bonald et al. (SIGMETRICS 2008) also cited
  for source-coded epidemic streaming (card 6) and the "most-deprived-peer rule" (card 16).
- **Plumtree** (Leitao, Pereira, Rodrigues, SRDS 2007): "pushing data eagerly on some links and announcing it lazily on
  the others is Plumtree's split ..., which gossipsub's mesh and gossip follow" (card 3). Epidemic roots: Demers et al.
  PODC 1987; Karp et al. FOCS 2000 ("push while few nodes hold the message, pull once most do", the basis of card 4).
- **BitTorrent bitfield** (Cohen, 2003): "Telling peers what one holds is BitTorrent's bitfield" (card 7); also
  hash-verified pieces and BEP 30/52 16 KiB leaves (card 1), rarest-first (card 9), endgame cancel (card 8).
- **Digital fountains / erasure codes for networking** (Rizzo, CCR 1997; Byers et al., SIGCOMM 1998): "Coding the
  content so that no piece is the last" (card 6).
- **Rate control for P2P streaming** (Birke, Kiraly et al., P2P 2011, hose rate control): "sizing what is in flight to
  the uplink" (card 14).
- **P2P streaming theory** (Abeni, Kiraly, Lo Cigno, NETWORKING 2009): push-pull scheduling (card 3), source push
  (card 13), the Earliest-Latest peer rule (card 16).
- **FullDAS** (Kiraly et al., ethresear.ch 19529, 2024): "Delivering each node its samples rather than the whole object,
  sampled diffusion, comes from our FullDAS design ..., which built on data-availability sampling (Al-Bassam, Sonnino
  and Buterin, 2018) and also proposed holding bitmaps for gossipsub"; also structured ids (card 1), batch publishing
  simulators (card 2), in-network repair (card 10). "broadcast is just a special case of the sampled diffusion we
  designed in our FullDAS posts" (26151 §6).
- Ethereum-side: PPPT (2025, cards 3-4; IDONTWANT counting is "Marco Munizaga's suggestion"); go-libp2p-pubsub issue #606
  and PR #625 (one IWANT at a time, card 5); Vac/nim-libp2p staggering and PREAMBLE/IMRECEIVING; ethp2p; Potuz's RLNC
  post (21370).
- Claimed as new ("We have found no earlier source"): "a push budget of two; projection; paced gossip; and a push budget
  set by the node's uplink" (cards 11, 12, 15, 17). "What is new above all is the combination, fitted to Ethereum's
  constraints: one source, often at home; a deadline within the slot; nodes that may lie or withhold; a proof on every
  chunk; and sampling."
- Name clash: an unrelated earlier SEACAST, "a peer-to-peer video streaming protocol with multiple description coding
  (Zezza, Magli, Olmo and Grangetto, IEEE ICME 2009)".

### 3.20 Where it was presented and how others reacted

- **P2P networking call #10, 2026-10-21** (agenda "Informed diffusion (Csaba)", magicians t/29970; forkcast
  `2026-10-21_010`). Kiraly presented the protocol under its new name ("the name is zcast" in the machine transcript =
  SEACAST): "what I call as fast and lean broadcast for ethereum"; TL;DR "sub-700 ms payload propagation with <2x
  bandwidth overhead even with 50 Mbps home builder uplink"; "not designed for attestation aggregation (many-to-one /
  in-network compute)". Questions: Kamil Salakhiev asked how to iterate from EIP-8411 ("8411 is super simple for now")
  and "what actually the zcast is? Is it, like, a bunch of techniques? Is it, like, concrete protocol? Or it's, like,
  some kind of framework"; Daniel Knopik (Lighthouse, Waggle co-author) asked whether it is "a single solution for ...
  all possible objects" or "easily pluggable for different ... topics"; Anton Nashatyrev asked about Byzantine
  properties. Kiraly's answers (transcript 01:11-01:22): "zcast as it is today, is a combination of techniques. It's a
  protocol, it's ... we can embed it on top of libp2p, we can put it on top of Native Quick"; peer scoring "already has
  weaknesses ... it's not a part that I was focusing on first"; adversary testing "is how I imagine an attacker ... I
  run it, I don't know, 10 times, 20 times, and I didn't bump into a failure. But that's very far from knowing that
  there's no such attack ... And that's what I'm expecting from the formal verification branch of work." (Machine
  transcript; wording approximate.)
- **P2P call #11, 2026-11-18** (forkcast `2026-11-18_011`, magicians t/30433): Felix (Geth) plans a unified networking
  spec repo with "Waggle and seacast under new 'broadcast' directory"; vlad (Gattaca, client "Silver"): "I've been
  looking into seacast as well. I'm trying to produce a Rust seacast library that's kind of production-ready, so I know
  that the specs are still in flight"; Kiraly "preparing PR to clarify EIP-8411 chunking descriptor and Reed-Solomon
  scheme"; ProbeLab (Mikel Cortes), on Kamil's attestation simulations and Waggle, not on SEACAST specifically: "all
  the simulations are only the positive things" (call for adversarial/churn scenarios).
- **EIP-8411 PR discussions** (`raw/seacast/eips/pr_discussions.md`): the most substantive exchange is Kiraly vs the
  Waggle PR #12671: "I agree with Waggle as the transport, not with the dissemination logic this PR puts on it" and
  "there are two 'Waggles': 1. ... the low-level abstraction layer ...; 2. the application logic 'Waggle', which it new
  here and which Waggle is not supposed to define. I think we can use the first one ... I do not support the second one,
  which is inefficient and feels out-of-scope for Waggle". Aarsh Shah (Prysm): "I really think Waggle should get it's
  own EIP". dknopik replied only to review nits (2026-11-27: "this was modified to match up with my prototype"; "waggle
  builds upon libp2p and does not care about the underlying transport"). No reply by the Waggle authors to the SEACAST
  card mapping or the simulations was found as of 2026-11-27.
- **ethp2p authors**: no published reply to SEACAST's ECBroadcast comparison was found (searched GitHub issues/PRs for
  "seacast"; libp2p/specs#732 comments contain no SEACAST mention; ethresear.ch 26167 has no replies by others; the
  spec repo has no issues or PRs). Raul Kripalani (ethp2p lead) is an EIP-8411 co-author; on call #9 he said "several
  payloads are going to require ratio [erasure] coding, so ... that will go on top of chunking" (machine transcript).
- **Lodestar's scepticism of EIP-8411** (call #9; book ch. 33 lines 972-974 quotes "a premature optimization", "we have
  0 data so far that shows that payload propagation will be the bottleneck") is criticism of the payload-chunking
  premise in general, not of SEACAST.
- **Uptake**: gattaca-com/pq-silver PR #35 implements "the spec's chunk frame" (Lite §2 `Chunk`, `PAYLOAD_SEGMENT_MIN
  and _MAX ... 135 and 33,351`); ethpandaops builds `pq-devnet-0-seacast` images (cskiraly/prysm@seacast-devnet-clean,
  gattaca-com/pq-silver@seacast-gossip) that "run SEACAST over gossipsub, not Waggle" and "cannot interop" with the
  Waggle builds (kamilsa/lighthouse@leanvm-proof-broadcast). Kiraly's later posts build on SEACAST: "Reveal a key, not
  a payload" (ethresear.ch 26264, 2026-11-18) and EIPs PR #12706 (pre-seeded encrypted payloads), "EIP-8288: the
  networking side of recursive aggregation" (26263), "Elastic Ethereum" (26236).

## 4. Decision records

**D-1. Segment the payload, commit in the bid, forward before the whole.**
- *Options*: whole message (today); segmentation mapped as A (one topic), B (partial messages), C (topic per segment);
  coded broadcast on a new stack (ethp2p).
- *Why*: removes store-and-forward per hop; "This is pipelining, and it is most of the latency gain in the whole post"
  (26025 §2.1). A chosen over B and C: "simpler to introduce than B and C, yet it provides most if not all of the
  possible performance gains"; B was "about a fifth slower than variant A" in all three scenarios (26151 §1).
- *Consequences*: more duplicates and control messages (32 ids = 32x announcements), which tiers 2-4 buy back; a bid
  field (consensus change).
- *Status*: tier 1 is what EIP-8411 master specifies (64 chunks, root in bid); CFI for Hegota.

**D-2. Fixed chunk size (16 KiB uncompressed) rather than fixed count (64).**
- *Options*: fixed count (EIP-8411: 64; 26025's ladder: 32), fixed size 8/16/32/64 KiB.
- *Why*: "The A family reaches its floor at 16 KiB"; "Fixed segment size behaves better than fixed segment count" (26025
  §5). EIP-8411 chose 64 for c-kzg compatibility, "not derived from measurement".
- *Consequences*: count follows size, so the bid must state count/size (descriptor); above 2 MiB SSZ the coded group
  would exceed `MAX_CHUNKS` = 256 and falls back to plain; v3 tuning prefers 4 KiB chunks for 32-128 KiB and 32 KiB coded
  at 4 MiB.
- *Status*: SEACAST Lite default `UNIT` (builder's choice); proposed for EIP-8411 in PR #12674 (`PLAIN_CHUNK_SIZE` and
  `RS_CHUNK_SIZE` 16,384).

**D-3. Compress first, then code at rate 1/2 (systematic RS over GF(2^8)); receivers check consistency by
re-encoding.**
- *Options*: no code (EIP-8411 master); code the uncompressed envelope (PR #12674's scheme 1); code the compressed bytes
  (SEACAST); RLNC; lower rates; per-chunk consistency proofs (KZG).
- *Why*: "Payload data is compressible, while erasure coding parity is high entropy ... Compress the payload first and
  code the compressed bytes, and every segment has the same wire size" (26025 §4.2); "segment-level code consistency
  proofs are not needed" because every node needs K and can verify the builder (26025 §4.1). Merkle over KZG: "KZG place
  proof generation on the builder's critical path" (EIP-8411 Rationale).
- *Consequences*: "parity doubles what leaves the source"; receivers take more bytes (26151: +25-45 %); tail shortens
  and withholding is absorbed. A lower-rate code "bought a few percent of the tail for about a fifth more bytes" only
  with a wide-striping source ("What did not work"). Open: whether the compressed bytes are canonical.
- *Status*: SEACAST Lite spec; PR #12674 proposes an uncompressed RS scheme and leaves "Coding the compressed envelope"
  open.

**D-4. Announce instead of push, with a push budget shrinking with known holders (the phase) and R = 2 with the code.**
- *Options*: full-mesh push (gossipsub); pure pull; PPPT's probabilistic push; fixed budget; ethp2p's "send to up to 4
  peers whose bitmaps lack it" across all connections; #12671's 250 ms push phase.
- *Why*: "a push can be seen as a pull with the round trip removed and a duplicate risk added. Thus, a better approach
  is to push where a duplicate is unlikely and announce where it is likely" (26151 §2). Removing the phase from tier 4:
  +8 % p99, +59 % bytes (all-home). R = 2 vs 3: the third push "was not only duplicates: with it the tail is slightly
  shorter, for a quarter more bytes" (card 11).
- *Status*: Lite spec (default), not in EIP-8411 master; #12671 uses `PUSH_PEERS` = 2 and a time-based phase.

**D-5. Disciplined pulls: one ask per chunk at a time, 200 ms move-on, 400 ms promise, park per (peer, group) 30 s, last
resort.**
- *Options*: ask every announcer (stock go-libp2p, issue #606); ask only the first; k parallel asks; per-peer adaptive
  timers.
- *Why*: undisciplined pulls bring back the duplicates removed by not pushing; "in networking nothing works without a
  timeout"; one ask is "an ideal surface for a capture attack", bounded by the two timeouts and the park (26025 §2.2).
  Per-group park: "a slow peer on one payload is not parked for the next". Last resort added in v0.5 because "One slow
  answer parks a node's only provider" (F2).
- *Consequences*: withholders lengthen the tail ("with half the network withholding the tail is about 1 s"); on thin
  links the fixed 200 ms window double-fetches; F14 (never-parked announcer) open. SEACAST main scales the window with
  the uplink (`ASK_UPLINK` 50 Mbps); per-peer promise permitted as local policy (decided 2026-11-13, not default:
  "making the per-peer promise the default would first call for runs in the research harness at ten seeds").
- *Status*: Lite spec; #12671 has "one outstanding per peer" requests with `REQUEST_TIMEOUT` 500 ms + 16 us/B.

**D-6. Per-group HAVE bitmaps carried inside existing gossipsub control (IDONTWANT = holding, IHAVE = offer, IWANT
`WantIndex`).**
- *Options*: per-id IDONTWANT/IHAVE; the partial-messages extension (variant B); new control types.
- *Why*: replaces "one message id per chunk" with "a peer's whole holding in a few bytes"; control traffic falls "by
  more than half" (measured note §2). Unlike B, "Tier 4 has a fast path with pushes, which wait for no exchange, and uses
  the bitmaps to prune, order and aim them" (26151 §3).
- *Consequences*: "A stock peer would misread the bitmaps", so all peers on the topic must run it (Lite §0 "Scope"); a
  19-byte-bitmap HAVE string is as long as a 56-byte id, told apart only by MAGIC/VERSION.
- *Status*: Lite spec (gossipsub binding); in SEACAST main a first-class `Have` message with an `offer` flag.

**D-7. A static, configured sending window (uplink x 132 ms, in chunks; in bytes in SEACAST main) acknowledged by
HAVEs.**
- *Options*: no window (hand everything to the transport); adaptive, ack-driven windows; capacity estimation.
- *Why*: without it "a wide first hop shares one uplink among seventy transport streams and the chunks that matter wait
  in the transport, out of the protocol's reach" (26151 §3). Adaptive: "The controllers we tried ... could not converge
  within a single message: a whole payload is shorter than one bandwidth-delay product on a fast link"; five capacity
  estimators failed (measured note §3, §7). "A window sized for twice the real uplink costs about a tenth in the tail."
- *Consequences*: thin-link tail: without the window (and guard) +12 % at 50 Mbps, "nearly half again as long at 10";
  late-installing peers hold the source's slots (toy `late-block` cell: median 427 -> 635 ms); open whether control
  should bypass it.
- *Status*: Lite spec (card 14); SEACAST main byte window.

**D-8. Furthest-behind-first in its "safer form" (random among the lower half + guard).**
- *Options*: tie-break order only; strict furthest behind; lower-half draw; #12671's "fewest pending messages".
- *Why*: shortens the tail at both builders (removing it: +6 % / +8 % p99), but the strict rule "trusts what each peer
  says about itself ... Against it the plain rule does worse than having no rule"; the safer form makes the tailored
  under-reporter cost "about what an ordinary withholder does" at "a few percent on a clean network" (measured §4).
- *Status*: Lite spec; the source keeps the strict ranking (the guard "cannot fire" there).

**D-9. Striping only for fast sources (configured uplink ≥ 1 Gbps).**
- *Why*: pays "when the source can send faster than its eight mesh peers can pass the chunks on"; in the all-home network
  it "never gained", and costs "about 5 % of the tail at 768 KiB, about 16 % at 128 KiB" (card 13). Threshold is
  configured because "The criterion cannot be computed at the source". Privacy cost: "the source touches every
  connection at once".
- *Status*: Lite default `STRIPE_UPLINK`; "where the gain starts ... is untested" (open).

**D-10. Source announces at the chunk's acknowledgement (v0.9) and paces its own HAVE ([P4]).**
- *Options*: announce at publish (the implementation; pre-v0.9); at acknowledgement; announce to nobody (capped source
  mode).
- *Why*: "Over a transport that takes the whole batch at once, offers made at publish drew asks for chunks whose pushes
  were still queued, an order of magnitude more asks at the source"; P4 "removes one certain sign of which node is the
  source". Since v0.10.3 `PUBLISH` is a permitted choice.
- *Consequences*: open item "a chunk that is never acknowledged"; the no-stall proof needs the condition that each chunk
  is acknowledged on the source's links.
- *Status*: Lite default `ACK`.

**D-11. One protocol for broadcast and sampled diffusion, unbundling interest, duty, relations, rendezvous ([D1],
[D11]).**
- *Options*: one gossipsub topic per object (today); topic per column (PeerDAS); partial messages; a new protocol of
  its own with bindings.
- *Why*: "broadcast is just the special case of sampled diffusion in which each node's sample is the whole object"
  (26167); a subscription per column topic discloses samples to every peer (I6). [D1]: "The extension alone was not
  taken: it gives up interest without subscription and the floor and direction of the push relation." [D11]: gossipsub
  topics stay as rendezvous "This keeps the stock path".
- *Consequences*: needs bindings; the main protocol is unmeasured outside the toy and a column proxy; "A mixed network
  needs a bridge between a binding and the stock path; that bridge is a deployment question ... outside this version".
- *Status*: specified (SEACAST main, decisions taken 2026-11-13/21); not implemented in a client.

**D-12. Waggle as transport vs Waggle as dissemination policy (EIP-8411 PR #12671 vs #12674).**
- *Options*: #12671: Waggle topic with fixed push/announce/request rules on every connection; Kiraly: Waggle as
  "low-level abstraction layer", SEACAST rules on top, recommended schedule "SEACAST Tier 3 with cards 7 to 11"; #12674:
  rules become a recommendation, scheduling left to nodes, reserved flags/kind bytes.
- *Why (Kiraly)*: preliminary Waggle runs (research code, 100 nodes, 10 seeds): tier 4 556 ms / 1.23 MiB vs #12671's
  rules 985 ms / 1.36 MiB all-home; 413 ms / 1.55 MiB vs 775 ms / 1.65 MiB mixed; "In the research code, tier 3 alone
  has a 35 to 41 % lower p99 than this PR, for 18 to 29 % more bytes". Diagnosis: "54 % of the chunks become valid at a
  node after its 250 ms push phase ... 47 % of the chunks sent are answers to requests, one at a time per peer; and 44 %
  of the chunks sent arrive as duplicates."
- *Status*: both PRs open (2026-11-27); no response by #12671's author on substance.

**D-13. Executable spec + formal model as a deliverable.**
- *Why*: "In none of them does the text run as the protocol" (gossipsub prose, ECBroadcast prose + Go, Waggle draft +
  prototype); the toy runs the document; comparing it with the implementation found two implementation bugs; the model
  found F1-F10 (eight fixed in v0.5, two in v0.8).
- *Status*: in the repo; the Quint model frozen at v0.5; Veil proofs at v0.8 + four later rules.

## 5. Numbers worth quoting

All from the research harness (real Prysm + go-libp2p-pubsub, simulated network, virtual clock) unless marked; "p99"
= time by which 99 % of nodes hold K distinct chunks (whole payload for gossipsub), median over 10 simulated networks of
the median over warm payloads 2-6; proof checks, block wait and decoding excluded; 1 MiB payload ≈ 746 KB compressed.

**26151 Table 1** (500 nodes, ~70 connections, mesh 8; bytes in copies of the compressed payload incl. control):

| | all-home p99 / copies | home builder, mixed p99 / copies | DC builder, mixed p99 / copies |
|---|---|---|---|
| tier 0 stock gossipsub | 6.3 s / 4.4 | 4.2 s / 3.4 | 1.8 s / 3.4 |
| tier 0+ paced gossip + 3 copies in flight | 2.7 s / 3.6 | 2.3 s / 3.2 | 1.8 s / 3.4 |
| tier 1 chunks, batch publishing | 1.26 s / 6.5 | 1.03 s / 6.2 | 0.87 s / 5.7 |
| tier 2 announce, phase, disciplined pulls | 0.87 s / 2.0 | 0.83 s / 2.0 | 0.73 s / 2.0 |
| tier 3 erasure code | 0.71 s / 2.5 | 0.66 s / 2.6 | 0.55 s / 2.8 |
| tier 4 | 0.63 s / 1.7 | 0.58 s / 2.1 | 0.41 s / 2.1 |

All-home = every node 50 up / 100 down Mbps (EIP-7870's local builder); mixed = a fifth of nodes at 1 Gbps. "The tier-4
rows ran with every source striping." Paced gossip alone: all-home whole message 6.3 -> 4.6 s; home builder mixed 4.2 ->
2.7 s. "The source answers its own gossip: in whole-message diffusion it uploads about thirty copies of the payload as
answers." Ablation of tier 4 (card reference): remove 2: +8 % p99 all-home; 4: +8 % / +59 % bytes; 11 (back to 3): -4 %
/ +26 %; 13: +13 % p99 with DC builder; 14 (+guard): +12 % all-home; 16: +6 % / +8 %; 17: +7 % p99, -8 % bytes (DC);
park's group scope: +12 % p99 DC.

**26025 (Sept)**: whole message baseline "half the nodes in 5 s and the last of them in 6"; A-tuned 0.75 s / 1 s, "1.5
copies of the payload instead of 4.6"; thin links at 15 Mbps median: whole 28 s, segmentation 12, batch 4.3, announce
3.4, phase 3.2, A-tuned 2.6; per doubling of network size: +0.4 s whole message, +0.04 s A-tuned, +0.02 s coded A
(250-4000 nodes); CPU charge 300 us per data message moves A-tuned's median by 7 ms.

**26070 Shadow cross-check** (500 nodes, home builder, 1 MiB): whole message medians 4.9 s (harness) vs 3.2 s (Shadow);
A-tuned improves them 6.5x and 4.1x; A-tuned within a few percent across simulators; real Linux stack, 100 nodes:
A-tuned QUIC 0.78/1.07 s (p50/p99) vs Shadow 0.76/1.00; whole message keeps the machine "two to four times busier".

**26167 Figure 4, 16 connections per node, 500 nodes, 1 MiB** (data `raw/seacast/data/u1/seacast_compare.csv`; post
version 0 values in `.../u1/data/post/`):

| network | protocol | p99 (s), median [range] | MiB received per node on the wire |
|---|---|---|---|
| all-home | SEACAST (u1, fixed code) | 0.638 [0.558-0.677] | 1.314 |
| all-home | SEACAST (post v0) | 0.6445 [0.560-0.684] | 1.327 |
| all-home | FullDAS (every node samples every cell) | 0.7555 | 2.103 |
| all-home | ECBroadcast RS | 0.967 [0.897-0.996] | 3.671 |
| all-home | gossipsub | 4.5215 [4.248-4.814] | 4.199 |
| all-home | tier 1 / tier 2 / tier 3 | 1.176 / 0.878 / 0.7095 | 4.691 / 1.505 / 1.973 |
| dcb20 | SEACAST (u1) | 0.4485 | 1.652 |
| dcb20 | SEACAST (post v0) | 0.454 | 1.706 |
| dcb20 | FullDAS | 0.5685 | 2.381 |
| dcb20 | ECBroadcast RS | 0.5765 | 2.862 |
| dcb20 | gossipsub | 1.584 | 3.776 |
| dcb20 | tier 1 / tier 2 / tier 3 | 0.915 / 0.739 / 0.568 | 4.394 / 1.479 / 2.291 |

**Elastic (Figure 5, all-home, uplink cut, downlink 2x, 16 connections)** (`u1/seacast_elastic_all.csv`, bound
`u1/seacast_elastic_all_bound.tsv`):

| uplink | SEACAST p99 / MiB | ECBroadcast p99 / MiB | gossipsub p99 / MiB | lower bound (median, ms) |
|---|---|---|---|---|
| 50 Mbps | 0.638 / 1.314 | 0.967 / 3.671 | 4.52 / 4.20 | 200.9 |
| 25 Mbps | 0.924 / 1.284 | 1.572 / 3.314 | 9.77 / 5.06 | 321.6 |
| 20 Mbps | 1.067 / 1.264 | 1.840 / 3.114 | 12.39 / 5.17 | 381.8 |
| 10 Mbps | 1.777 / 1.266 | 3.262 / 2.765 | 24.96 / 5.50 | 683.2 |

Ratios to the bound (post): SEACAST 2.6-3.2 (computed: 3.18 at 50, 2.60 at 10), ECBroadcast "nearly five times" (4.8),
gossipsub "from 22 to 37 times". The bound: "the larger of two times: the time those late chunks need to spread by
doubling, and the time they need to reach 99 % of the nodes over their fastest paths", for links carrying only the
payload and an omniscient scheduler. Ask window scaled with uplink (SEACAST main rule, tried in the implementation at
~70 connections): at 10/20 Mbps "the tail was about 5 % shorter and the reduction was 0.2 data copies per node".

**Second simulator and scale (living v1)**: SEACAST under Shadow: 0.5955 s all-home (vs 0.638), 0.44 s DC builder (vs
0.4485); gossipsub under Shadow 3.47 s / 3.40 MiB all-home and 1.44 s / 3.15 MiB DC builder (vs 4.52/4.20 and
1.58/3.78). Harness with Shadow's FIFO queue: SEACAST 0.6035/1.35 and 0.4265/1.62; gossipsub 3.55/3.43 and 1.26/3.18;
ECBroadcast 0.985/4.63 and 0.696/3.70 (slower and heavier). 1000/2000 nodes: all-home 0.687/0.6905 s (vs 0.6425 at 500
in that run), DC builder 0.484/0.5005 s (vs 0.4425); bytes within ~4 %.

**Payload size (living v2/v3; `u2/sizes.csv`, `u3_figure6.txt`)**, medians, all-home, p99 s and copies of the compressed
payload: tuned SEACAST 0.2255 s / 4.55 (32 KiB), 0.2655 / 4.54 (128 KiB), 0.3555 / 2.99 (256 KiB), 0.6495 / 1.84
(1 MiB), 0.8725 / 1.78 (2 MiB), 1.364 / 1.61 (4 MiB); ECBroadcast 0.285 / 11.91 (32 KiB), 0.344 / 7.54 (128 KiB), 0.94 /
5.11 (1 MiB), 1.3425 / 4.02 (2 MiB), 1.9455 / 3.20 (4 MiB); gossipsub 0.2875 / 5.26 (32 KiB), 0.664 / 5.28 (128 KiB),
4.5265 / 5.83 (1 MiB), 9.8055 / 7.05 (2 MiB), 20.6075 / 8.00 (4 MiB). DC builder: tuned SEACAST 0.204 (32 KiB) ...
0.891 s (4 MiB); ECBroadcast 0.2125 ... 1.1865; gossipsub 0.2545 ... 4.521. Tuning effect: 32-128 KiB "10 to 21 %
faster, 29 to 45 % more bytes"; 4 MiB coded in 32 KiB chunks "11 to 22 % faster, about the same bytes". Decode cost of a
4 MiB payload on one server core: ~7 ms (Leopard), 18 ms (optimised spec code), "a plain table-driven implementation
takes about 0.3 s, more than coding gains".

**Column proxy** (26167 Fig. 2): 500 nodes, 32 blobs as 128 columns x 32 cells, 8 custody columns per node, 1 Gbps
source, home others: 99 % complete ~0.7 s after publish; median node ~1.3 copies of its columns' data.

**Waggle runs (Kiraly, PR #12671 comment, 2026-11-19, "preliminary")**: research code over go-waggle, 16 connections:
100 nodes all-home: tier 4 556 ms / 1.23 MiB; #12671 985 ms / 1.36 MiB; #12671 + #12674's coded scheme 938 ms / 1.49
MiB. 500 nodes all-home, 1 seed: tier 4 635 ms / 1.31 MiB; #12671 1,088 ms / 1.28 MiB.

**Codec**: Leopard-RS decode+regenerate+tree: 1.8 ms (64+64 chunks of ~11.6 KB, GF(2^8)), 8.6 ms (256+256, GF(2^16))
(PR #12674 body).

**Formal**: TLC K = 1: 3,283,843 states, depth 36; K = 2: 168 M states to depth 29 (8 h, 6 workers); toy monitors ~47
million events; Quint simulation up to 5,000 (20,000) traces per row.

### 5.1 SEACAST data vs the book's ECBroadcast chapter (`book/33-ethp2p-2-coded-broadcast.md`)

| line(s) | book statement | what the SEACAST sources say | verdict |
|---|---|---|---|
| 312, 404, 416-417 | `ForwardMultiplier` = 4, "maximum successful sends of one shard by one relay; the origin is unlimited" | 26167: "A node sends each chunk to up to four peers whose bitmaps lack it; the source has no such limit"; adapter config `ForwardMultiplier: 4` | confirms |
| 365-383 | default `BitmapThreshold` 50 %; "ethp2p's own large-message benchmark configurations use 0 or 100" | SEACAST's ECBroadcast arm used ethp2p's `500n-2mb-rs.yaml` at 78452f02c9: "routing bitmaps on from the first chunk (threshold 0)" | consistent (benchmarks use 0); readers should know SEACAST did not test the default 50 % |
| 247-248, 660-661 | header-time `Redundant` reset means "the 16 KiB never cross the link" | 26167: "most of ECBroadcast's bytes are duplicates that arrive before a cancellation takes effect"; ECBroadcast receives 3.7 MiB per node vs 1.3 for SEACAST at 1 MiB, 16 connections | the SEACAST data show the cancellation does not keep bytes low in that setting; not a contradiction of the mechanism, but of any reading that it eliminates duplicate bytes ("As we read it" - the author's interpretation) |
| 651-654 | 31-34 % of wasted bytes for 2 MB arrive after completion (book's own sim) | not measured by SEACAST | n/a |
| 819-827, 899 | 2 MB, all home: mesh 5.5-7.3x slower than coded broadcast (book's sim); ethp2p 4.2x at p50 | SEACAST data at 2 MiB all-home p99: gossipsub 9.81 s vs ECBroadcast 1.34 s (7.3x); at 1 MiB 4.52 vs 0.967 (4.7x) | confirms the order of magnitude |
| 900-901 | "2 MB, all data-centre nodes: mesh is as fast or faster"; "2 MB from a data-centre publisher: most of the median gain disappears; the mesh tail remains" | SEACAST's dcb20 (DC builder + 20 % DC nodes, not all-DC) at 2 MiB: gossipsub p99 2.53 s vs ECBroadcast 0.81 s, SEACAST 0.62 s | not contradicted (different setting: p99 not median, 80 % home nodes); the "tail remains" part is confirmed |
| 903 | small messages (1-3 kB): coded is slower than the mesh | at 32 KiB all-home ECBroadcast 0.285 s vs gossipsub 0.2875 s (tie), SEACAST tuned 0.2255 s; at 128 KiB ECBroadcast 0.344 s vs gossipsub 0.664 s | consistent: the crossover lies below ~32-64 KiB in SEACAST's harness |
| 1014-1015 | EIP-8411-style segmentation "gets most of the pipelining gain at low cost ... but a receiver still needs every chunk, so the last missing chunk can dominate, and in-flight duplicates are still not cancelled" | Tier 1 (≈ EIP-8411) at 16 connections: 1.176 s / 4.69 MiB vs ECBroadcast 0.967 s / 3.67 MiB; 26025: tier 1 needs "a third more" bytes than today; tier 3's code cuts the tail | confirms |
| 872-877 | 26070 numbers: whole message 4.9 s harness / 3.2 s Shadow; 6.5x and 4.1x | 26070 text identical | confirms |
| 958-968 | EIP-8411: 64 chunks, `MAX_PAYLOAD_CHUNK_SIZE` 163,840, depth-6 proof, forwarded "even before the beacon block arrives"; CFI 29 Oct 2026 | EIP master and forkcast identical | confirms |
| 974-975 | "The P2P call of 7 October 2026 agreed 'to proceed with minimal segmentation and batch publishing'" | forkcast call-9 artifacts record Kiraly arguing "at least the minimum, the segmentation and the batch publishing"; the TL;DR's decisions list only "Lighthouse will implement EIP-8411 regardless of Hegota fork inclusion" | **not supported by the forkcast artifacts** (source of the quoted wording not found here) |
| 987 table | EIP-8411 "Cancel an unwanted transfer: first-seen rule per chunk" | correct for master; PR #12671/#12674 add `have`/`request` bitmaps; SEACAST adds cancel at dispatch (queued only) | confirms for master |

## 6. Open questions and live debates (late Nov 2026)

From the spec ("Open:" items) and the posts:
- **Descriptor placement** (design A in every chunk vs B in the bid) - open in Lite §1; PR #12674 puts a descriptor in
  the bid (design B-like) plus `envelope_root`, and asks "should the bid carry both commitments?".
- **Canonical compressor or builder's bytes** for coded groups (Lite §1; PR #12674 Rationale).
- **Evidence a peer holds the block before pushing** (Lite §3): measured push selectors ignore the rule; striping makes
  it harder.
- **Relabelled copies under proposer equivocation** (F12, Lite §4.6), three candidate fixes, none chosen.
- **Never-parked announcer holds the last resort off** (F14, Lite §6.1).
- **Never-acknowledged chunk at `SOURCE_OFFERS = ACK`** (Lite §5.1).
- **Whether normal-lane control bypasses the window** (Lite §7.1).
- **Push budget rule keyed on K** (Lite §8.3); the v3 tuning gives one empirical schedule.
- **One chunk under two keys** (Lite §4.4), cost not assessed.
- **SEACAST main**: colours 1 < M < N; `R_NODE` for cells (fast class 6 or 2); longer `PROMISE` for cells; shorter
  `SAMPLE_RETRY`; scaling the ask window by the asked peer's link; IHAVE limits trade-off; the fork transition of JOINs;
  a cell before its block under header form (a); strings for cell groups on the gossipsub binding; which Waggle stream
  carries a cell answered across types; the native QUIC binding's open list (§7.9); the bridge to the stock path for a
  mixed network.
- **The gap to the lower bound** (2.6-3.2x): "SEACAST ... pays, in bytes and in time, to learn what its peers hold,
  which the bound gets for free. How much of the gap that explains is still open; we are measuring it."
- **Source privacy**: "SEACAST does not hide the source"; the privacy draft expects no sending change can; letting the
  object enter at another node "at a delay of about a tenth of a second or less over warm connections"; "for the most
  private form, getting copies in place in time is still open".
- **Waggle vs SEACAST rules for EIP-8411**: Kiraly argues Waggle should be only the transport (#12671 comments); Aarsh
  Shah wants a separate Waggle EIP; the client prototypes (Lighthouse PR #10604, Prysm) follow #12671's Waggle design;
  the devnet images keep SEACAST-over-gossipsub and Waggle builds apart (no interop).
- **Scope of EIP-8411 in Hegota**: "scope may be reconsidered pending upcoming ACDC discussions" (call #11); BAL split
  (PR #12535) held until "broad consensus".
- **Peer scoring / long-term penalties**: Kiraly (call #10): scoring "already has weaknesses ... it's not a part that I
  was focusing on first".
- **Realism**: all numbers are simulations without CPU cost for coding (except one 300 us/message test), without block
  propagation, on two network archetypes of 500 nodes (some at 1000-4000); ProbeLab's general warning that simulations
  show "only the positive things" applies.

## 7. Terms

- **Segmented payload diffusion**: sending a large object as independently verifiable pieces that every node forwards
  as they arrive.
- **Informed Diffusion**: the first name of the protocol (26151); now "the name of how SEACAST diffuses": nodes learn
  what their peers hold and send accordingly.
- **SEACAST**: Segmented, Encoded, Availability-sampled broadCAST (E also "Elastic"); the general protocol
  (`seacast.md`).
- **SEACAST Lite**: the payload protocol over gossipsub (`seacast-lite.md`); measured and proved.
- **Card**: one numbered mechanism (0-17). **Tier**: the nested set of cards (1: 1-2; 2: +3-5; 3: +6; 4: +7-17).
- **Variant A/B/C**: segments on one topic / via partial messages / one topic per segment (26025).
- **A-tuned**: tier 2's policy as measured in 26025 (announce, phase, disciplined pulls).
- **Chunk** (earlier "segment"): the unit on the wire with its Merkle proof.
- **Group / group key**: the N chunks of one payload; named by `sha256(0x03 || group_id || slot)`.
- **Descriptor** (`SegmentDescriptor`): version, hash, encoding, count, segment size, total length, Merkle root;
  committed in the bid.
- **K, N**: data chunks and all chunks (N = 2K when coded).
- **Level 1/2/3**: chunk authenticity (Merkle proof vs bid), code consistency (decode/re-encode/root), application
  checks.
- **HAVE / holding**: bitmap of verified chunks held (in IDONTWANT); also the acknowledgement. **Offer**: IHAVE bitmap,
  "you may ask me for these".
- **Claim / decode claim**: a HAVE naming chunks; at K a node claims all N before decoding. "The claim wins": an ask for
  a chunk the asker claimed is a violation.
- **Push budget (`R`, `R_NODE`, `R_FAST`)**: most mesh peers a chunk is pushed to, minus known holders (the phase).
- **Phase**: budget shrinking with known holders.
- **Ask / promise / park / retry / last resort**: one IWANT per chunk; the promise opens at the write and parks the
  peer for the group after 400 ms unanswered; the retry asks the next announcer after 200 ms; when all are parked each is
  asked once more after doubling waits.
- **Offer table / ledger**: record of who announced what; asked when the block installs.
- **Tie**: a sender of a copy waiting for its block is not asked for that index until that root installs.
- **Stop-pull**: no asks after the decode claim.
- **Repair**: a decoded node pushes rebuilt chunks to peers short of K.
- **Cancel at dispatch**: drop a queued chunk the peer has since claimed. **Rarest at pop**: choose the queued chunk
  held by fewest neighbours at send time.
- **Projection**: skip a push to a peer projected to reach K (holdings + 2 x unconfirmed sends).
- **Striped publishing**: a fast source spreads first copies over all connections, two copies per chunk.
- **Static window**: per-node cap on chunks in flight (uplink x 132 ms), freed by HAVEs.
- **Paced gossip**: heartbeat announcements released one peer per heartbeat/16.
- **Furthest behind first / safer form / guard**: push to peers holding fewest chunks, drawn at random below the median;
  demote peers that take pushes but never send a HAVE.
- **Source offers ACK/PUBLISH**: when the source announces unpushed chunks to its mesh.
- **[P4]**: the source-privacy rule for the source's HAVE.
- **Live window / tombstone**: slots a node works on; an expired group keeps only key and slot.
- **Interest (ALL/DERIVED/DECLARED) / duty (FORWARD/NONE)**: what a node receives vs whether it forwards (SEACAST main).
- **Push relation / announce relation / colour / family / floor**: directed per-family-and-colour pusher sets;
  colour `i % M`; floor `F_LO`-`F_HI` in-pushers per colour.
- **Standing WANT / routed request / probe**: a sample request answered on arrival; one passed one hop toward
  custodians; the ask that verifies a claim.
- **Binding**: mapping of SEACAST's messages onto a transport (libp2p stream `/seacast/2.0.0`, Waggle, gossipsub,
  partial messages, native QUIC draft).
- **All-home network / mixed-bandwidth network / dcb20**: all nodes 50/100 Mbps; 20 % at 1 Gbps (dcb20 = with a 1 Gbps
  builder).
- **Toy**: the spec's Python simulator that executes the document. **Lean twin**: a Lean transcription of the code
  checked by trace replay. **Veil**: a Lean framework for verifying distributed protocols.
- **ECBroadcast**: ethp2p's erasure-coded broadcast (here its Reed-Solomon mode).
- **Waggle**: libp2p draft pubsub framework `/waggle/1.0` for incrementally reconstructed objects (libp2p/specs#732).

## 8. Sources

**Specs and EIPs**
- `github.com/cskiraly/seacast-spec` (formerly informed-diffusion-spec), Csaba Kiraly; clone
  `sources/_clones/informed-diffusion-spec` at `de083e75`; copies in `sources/raw/seacast/spec/`:
  `seacast-lite_main-de083e7.md`, `seacast-lite_v0.12.0.md`, `seacast-lite-rationale_main.md` (§9 measured differences),
  `protocol_v0.6-text0.5.md` (the version the post describes), `protocol_v0.10.2.md` (the version the outside claims
  name), `seacast_main.md`, `seacast-bindings_main.md`, `seacast-decisions_main.md`, `CHANGELOG_main.md`,
  `formal_README.md`, `formal_veil_README.md`, `toy_README.md`. The ground truth for every rule and constant.
- EIP-8411 master `41ba25cc` (`raw/seacast/eips/eip-8411_master.md`): base text, 64 chunks.
- EIPs PR #12674 (cskiraly, 2026-11-19), #12671 (dknopik, 2026-11-17), #12535 (nerolation, 2026-10-17): JSON, diffs and
  all comments in `raw/seacast/eips/` (`pr_discussions.md` readable digest).
- forkcast EIP-8411 status: `raw/seacast/forkcast/src_data_eips_8411.json`, `public_eips_history_8411.json`.

**Repositories**
- `github.com/cskiraly/eth-networking-studies`, folder `seacast/`, tags `seacast-u1` (2026-10-29), `seacast-u2`
  (2026-11-17), `seacast-u3` (2026-11-26); clone `sources/_clones/eth-networking-studies`; data copied to
  `raw/seacast/data/` (u1 CSVs, u2 `sizes.csv`, u3 `figure6.txt`, READMEs with code provenance). Use for every number.
- `github.com/cskiraly/prysm` snapshot `fe605ca7e3` (ECBroadcast adapter test): `raw/seacast/code/ecrs_test.go.txt`.
- gattaca-com/pq-silver PR #35; ethpandaops/eth-client-docker-image-builder PRs #460, #461 (devnet images).

**Forum posts**
- ethresear.ch 26025 "EIP-8411: what segmented payload diffusion is made of", 2026-09-17 (`raw/seacast/er_26025.md`): tiers 1-3.
- ethresear.ch 26070 "EIP-8411 payload segmentation under the Shadow simulator", 2026-09-23: simulator cross-check.
- ethresear.ch 26151 "Informed Diffusion: making home builders publish fast", 2026-10-13: tier 4, cards, Table 1.
- ethresear.ch 26167 "SEACAST: fast, lean, sampled broadcast for Ethereum, with an executable spec and a formal model",
  posted 2026-10-21 15:48 UTC, last edit 2026-11-02, replies 2026-10-29 and 2026-11-26 (`raw/seacast/er_26167.md`).
- ethresear.ch 25913 "Wen fast payload broadcast?", 2026-09-04: design space (raw in `raw/ethp2p/external/`).
- ethresear.ch 19529 FullDAS (2024), 21713 batch publishing (2025), 22118 PPPT (2025): ancestors.
- ethresear.ch 26264, 26263, 26236 (Nov 2026): later posts building on SEACAST.
- ethereum-magicians 29613 (EIP-8411 discussion), 29970 (P2P call #10), 30433 (P2P call #11):
  `raw/seacast/magicians/`.

**Notes (HackMD, notes.ethereum.org, fetched 2026-11-27 via `/download`)**
- `@cskiraly/seacast` living version **3, 26 November 2026** (`raw/seacast/hm_seacast.md`): current numbers, FullDAS,
  Shadow, scale, size tuning, caveats.
- `@cskiraly/informed-diffusion-measured` (`hm_informed-diffusion-measured.md`): stress results, negative results.
- `@cskiraly/segmented-stack-cards` (`hm_segmented-stack-cards.md`): each card's rule, costs, lineage; ablation table.
- `@cskiraly/segmented-source-privacy` "Early draft, 2026-10-13" (`hm_segmented-source-privacy.md`).
- `@cskiraly/EIP-8411-shadow-cross-check` (`hm_EIP-8411-shadow-cross-check.md`): technical report behind 26070.

**Call notes**
- forkcast `public/artifacts/p2p/2026-10-07_009`, `2026-10-21_010`, `2026-11-18_011` (tldr.json, notes.json,
  transcript_corrected.vtt, chat): `raw/seacast/forkcast/`; extracted SEACAST segment of call 10:
  `raw/seacast/forkcast/call10_seacast_segment.txt`. Machine-generated; names garbled ("zcast", "CCAST").

**Other**
- ethereum/dc-networking `posts/pq-gasper-on-gossipsub.md` ("Draft, 2026-11-24"): `raw/seacast/dc/` (for claim C4).
- Discord archive: not used (ends 2026-10-09, before the tier-4 and SEACAST posts).

## 9. Not verified

- The 26167 lineage papers themselves (SplitStream, CoolStreaming, PULSE, Plumtree, BitTorrent, Rizzo, Byers, Birke et
  al.) were not opened; what SEACAST "takes" from each is as the posts and card reference state.
- Figures whose data are not published as files (26151 Table 1 and the card ablation table; 26025 and 26070 figures;
  the column proxy): numbers are quoted from the text, not recomputed.
- Kiraly's Waggle results on PR #12671 are "preliminary", from unpublished research code ("not public yet") and an
  unpublished toy re-implementation of #12671's rules.
- The forkcast/Zoom summaries are machine-generated (call #10 summary says "CCAST", "azure coding"); quotes are from
  the corrected transcripts but may still contain transcription errors.
- No independent reproduction of any SEACAST number exists; ECBroadcast has not been run by its authors in the SEACAST
  harness or by SEACAST under Shadow.
- Book ch. 33 line 975's quoted call-9 "agreement" was not found in the forkcast artifacts (see §5.1).
- Conflict of dates: the CHANGELOG heading gives v0.13.0-rc.1 as 2026-11-25; the tag commit is 2026-11-26 05:19 +0100
  and the tag push was 2026-11-26. The README says "2026-11-25".
- Conflict of counts: 26167 says `check.py` "runs twelve small networks" (at v0.6); the toy now has fifteen cells.
- Conflict of naming: the README says the toy models "two of" the bindings (gossipsub and libp2p stream) while the
  post's three-binding list (Oct 21) differs from the spec's current four-plus-draft list.

## Verification of outside claims

Claims from `sources/_work/peer_claims.md` (another analyst, 2026-11-25/26). Spec paths are in the clone
`sources/_clones/informed-diffusion-spec` (tag named) or the copies in `sources/raw/seacast/spec/`. The analyst's own
simulations (its §5) were not used.

| id | verdict | what the source really says | source |
|---|---|---|---|
| S1 | PARTLY | Author Csaba Kiraly; topic 26167 post #1 `created_at` 2026-10-21T15:48:38Z (CONFIRMED). The living version is now **version 3, 26 November 2026** ("Version 3, 26 November 2026: SEACAST tuned by payload size"); version 2 was indeed dated 17 November 2026 ("2 \| 17 November 2026 \| `seacast-u2`"). So "v2 dated 17 Nov" was true when written, outdated now. Note the raw export header shows 2026-11-02 12:55 because that is the post's last edit (7 revisions). | `raw/seacast/er_26167.json`; `raw/seacast/hm_seacast.md` lines 3, 203-207 |
| S2 | CONFIRMED | 26167 opens: "This post follows [Informed Diffusion: making home builders publish fast](https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151)". | `raw/seacast/er_26167.md` line 3 |
| S3 | CONFIRMED | Tag v0.10.2 resolves to commit `f08a90b1b7fdbed26a1407f910e6dbc48e28db03`, committed 2026-11-16T09:18:11+01:00; CHANGELOG: "v0.10.2 — 2026-11-16 (`f08a90b`)"; the tag contains `formal/` (Quint model, Veil proofs) and `toy/`. The repo is now `cskiraly/seacast-spec` (renamed at v0.10.4) and the latest release is v0.13.0-rc.1, with v0.12.0 the latest non-rc. | `git rev-parse v0.10.2^{commit}`; `CHANGELOG.md` |
| S4 | CONFIRMED (with context) | Commit `abb44241fc4f5e00a4c3eedf1f24c49b4b5c1fb3` exists on main of eth-networking-studies, 2026-11-18T11:07:54+01:00, message "eip-8288-networking: its README section back, with the post's URL". It is not a SEACAST tag: the SEACAST data at that time are tag `seacast-u2` (`8b3e7d6a`, 2026-11-17); now `seacast-u3` (`0fb7d4b9`, 2026-11-26). | clone `sources/_clones/eth-networking-studies` (`git log`, `git tag`) |
| S5 | CONFIRMED (11,661 B is the test payload, not a spec value) | v0.10.2 §1: "systematic Reed–Solomon over GF(2⁸) (polynomial 0x11d), with evaluation points 0..N−1. Chunks 0..K−1 are the compressed bytes themselves and K..N−1 are parity, so any K distinct chunks rebuild the payload. At 1 MiB this gives K = 64 and N = 128, chunks of about 12 KB"; "7 digests at N = 128"; `snappy_block_encode(body) if coded` (compress first). 11,661 B = the measured payload (746,262 B compressed / 64): descriptor `[2,0,1,128,11661,746262,...]`. Same at v0.12.0/main. Coding applies only while 2K ≤ `MAX_CHUNKS` = 256. | `raw/seacast/spec/protocol_v0.10.2.md` §1; `raw/seacast/data/u1/payload-sizes.tsv` ("1 11 746262 11661 11619 ...") |
| S6 | PARTLY | Values CONFIRMED at v0.10.2 and v0.12.0: "`R` \| 2", "`R_FAST`, `FAST_UPLINK` \| 6, 500 Mbps". But (a) the budget is `max(0, R_NODE - len(holding))` (the phase), so "R = 2 means one further push per received chunk"; (b) a forwarding node does not simply pick "the peers with the fewest known chunks": it "draws its targets at random among the peers the guard does not demote whose count is at or below their median"; only the source "takes the ranking as it is"; (c) the source pushes to R = 2 and "never uses the fast-class degree of card 17"; a striping source chooses among all connected topic peers, not only the mesh. | `protocol_v0.10.2.md` §5.2, §5.3, §8.3; `seacast-lite.md` §5.1-§5.3 |
| S7 | CONFIRMED (with nuances) | HAVE in IDONTWANT = "I hold these chunks", sent to the mesh and "to the chunk's sender" as the acknowledgement that frees window slots; IHAVE = "I can send you these", to mesh peers not pushed (also at mesh join and in heartbeat gossip to non-mesh peers); one ask per chunk at a time: `IWANT_WINDOW` 200 ms, `PROMISE` 400 ms, park "for this group only, 30 s" (per peer *and group*; parking "affects only asks"). Since v0.5 a last resort re-asks parked announcers. Same values at v0.10.2 and v0.12.0; SEACAST main stretches `IWANT_WINDOW` below 50 Mbps (1 s at 10 Mbps). | `protocol_v0.10.2.md` §2, §6.1, §8.3; `seacast.md` §4.13 |
| S8 | CONFIRMED | "`W = ceil(uplink_bytes_per_s * (RTT_REF + TARGET) / CHUNK_BYTES)` # one window per node", `RTT_REF` 112 ms + `TARGET` 20 ms = 132 ms (counted in chunks of ≈12 KB; 69 chunks at 50 Mbps). Rarest first = card 9 "rarest at pop": the queued chunk the fewest neighbours hold, chosen at dispatch, never overtaking a control-only entry. In SEACAST main the window is in bytes (`W_BYTES = W * CHUNK_BYTES`). | `seacast-lite.md` §7.1, §7.2, §8.3; card reference card 14 |
| S9 | CONFIRMED | Card 12: "Skip a push to a peer projected to reach K distinct chunks without it"; `projected(p,g)`: `popcount(has) + FAN_IN * popcount(sent & ~has) >= K(desc[g])`, `FAN_IN` = 2; answers are never projected away; since v0.5 a skipped push is offered instead (fixing F1). | `seacast-lite.md` §7.2; card reference card 12 |
| S10 | CONFIRMED | "the heartbeat (700 ms, as Prysm sets it)"; "pace tick \| heartbeat / 16 = 43.75 ms \| 15 \| one announcement per tick" (one peer per tick); "D = 8, Dlo = 6, Dhi = 12". Same at v0.10.2 and v0.12.0. | `seacast-lite.md` §0, §6.4, §8.3 |
| S11 | CONFIRMED | 26167 §2: "SEACAST's next version, in its draft, separates the questions a gossipsub topic answers all at once. A node's **interest** is what it wants ... Its **duty** is whether it forwards what it receives. Its relations say to whom it pushes and to whom it announces." That draft is now `seacast.md` (released since v0.6 as `protocol-v2.md`, renamed v0.12.0), which separates five notions: interest, duty, push relation, announce relation, rendezvous. | `raw/seacast/er_26167.md` §2; `seacast.md` §0, §1.2-§1.3 |
| S12 | CONFIRMED (these are the living-version-1 numbers) | Data medians, 500 nodes, 16 connections, 1 MiB, 10 networks (`u1/seacast_compare.csv`): all-home SEACAST 0.638 s / 1.314 MiB, FullDAS 0.7555 / 2.103, ECBroadcast 0.967 / 3.671, gossipsub 4.5215 / 4.199; dcb20 0.4485 / 0.5685 / 0.5765 / 1.584 s. Thin links (`u1/seacast_elastic_all.csv`): SEACAST 0.638 -> 1.7765 s, gossipsub 4.52 -> 24.96 s (50 -> 10 Mbps). "The median of those ratios over the ten networks stays between 2.6 and 3.2." Caveats: the originally posted Figure 4 (version 0) had SEACAST 0.6445 s / 1.327 MiB and no FullDAS; FullDAS was added in update 1 (29 Oct); MiB are on the wire incl. QUIC headers and control. | `raw/seacast/data/u1/`; `raw/seacast/er_26167.md` §3-§4 and reply #2 |
| S13 | PARTLY (each item checked) | (1) bound gap from learning holdings: the post offers it as the reason but says "How much of the gap that explains is still open; we are measuring it" - a hypothesis, not a finding. (2) fixed 200 ms window double-fetches on thin links: CONFIRMED ("a node waits a fixed 200 ms ... and on a thin link a slow answer is asked for again and both arrive"); `seacast.md` §4.13 scales it, `seacast-lite.md` still fixed. (3) relabelling with two proposer blocks: CONFIRMED open ("Open: relabelled copies", F12). (4) 256-chunk limit above 2 MiB: CONFIRMED (`MAX_CHUNKS` = 256; "above 2 MiB of SSZ, at the default `UNIT`, the group is plain", i.e. uncoded, not forbidden); v3 shows 32 KiB chunks restore coding at 4 MiB. (5) source not hidden: CONFIRMED ("SEACAST does not hide the source"). Omitted by the analyst but also open: F14 (never-parked announcer), never-acknowledged chunk at ACK, descriptor placement, canonical compressor, evidence for pushes, control vs window. | `raw/seacast/er_26167.md` §2, §4; `seacast-lite.md` §1, §4.6, §5.1, §6.1, §8.3 |
| C1 | CONFIRMED (as SEACAST's account; mechanism detail differs) | Adapter settings: "RS-ChunkLen with 16 KiB chunks and as many parity as data chunks, ForwardMultiplier 4, routing bitmaps on from the first chunk (threshold 0)"; "every node runs ethp2p's engine on every one of its connections". 26167: "A node sends each chunk to up to four peers whose bitmaps lack it; the source has no such limit ... A node cancels sends that a later bitmap makes redundant. It also cancels incoming copies of a chunk it has already accepted. In these runs, most of ECBroadcast's bytes are duplicates that arrive before a cancellation takes effect." Note: ethp2p also cancels after the chunk header, before the data (book ch. 33 lines 245-248); "duplicates in flight still cost bytes" is SEACAST's reading ("As we read it"). | `raw/seacast/code/ecrs_test.go.txt` lines 3-21, 100; `raw/seacast/er_26167.md` §3 |
| C2 | PARTLY | #12671 (Waggle + EIP-8411) has a per-payload `have`/`request` bitmap, a push to `PUSH_PEERS` = 2 during a 250 ms push phase, announcements and requests - so "holdings bitmaps plus a small push followed by pull" is right. But by Kiraly's own mapping SEACAST adds much more than coding, window and rarest-first: batch publishing (card 2), the holder-based phase (4), one ask per chunk across peers with a last resort (5), cancel (8), decode claim (10), projection (12), striping (13), paced gossip (15), furthest behind first (16), push by uplink (17), and a mesh of about 8 instead of every connection. | `raw/seacast/eips/pr_discussions.md` (Kiraly, 2026-11-19, card table) |
| C3 | CONFIRMED | "Nor is SEACAST [EIP-8411 at `41ba25cc`], which specifies a smaller protocol, close to SEACAST's first tier." | `raw/seacast/er_26167.md` §1 |
| C4 | PARTLY | The dc-networking post confirms uplink, not download, as the binding constraint: "Home nodes fail once forwarding takes about half their uplink"; "At 1,600, a home node without validators hands TCP 115 % of its uplink over 4–8 s on average ... Downloads average 41 % and 50 % of the link." The "7.7 Mbit/s over 4 s" is the analyst's arithmetic (1,600 x 2,404 B x 8 / 4 s = 7.69 Mbit/s), consistent with the post's inputs ("A signature is 2,404 B (leanXMSS)", published 4.0-4.5 s into the slot, deadline 8 s) but not stated there. The post is marked "Draft, 2026-11-24". Not a SEACAST source. | `raw/seacast/dc/pq-gasper-on-gossipsub.md` lines 3, 17-22, 49 |
| C5 | PARTLY | Coding: "Code the payload so that any K of 2K chunks rebuild it, and no chunk is the last one ... The tail shortens (although bandwidth utilization increases by about 25–45%)" (26151 §2); "parity doubles what leaves the source" (26025). So "removes the last-piece problem" overstates it (it shortens the tail; slow nodes still finish last: "the slowest nodes finish last whatever the protocol does"). The PQ part is not from SEACAST sources: SEACAST's chunks are authenticated by SHA-256 Merkle proofs (hash-based); the "homomorphic RLNC authentication is not quantum-safe" point is ethp2p's stated reason against RLNC (book ch. 33 lines 640-641, from ethp2p's design text). | `raw/seacast/er_26151.md` §2; `raw/seacast/er_26025.md` §4; `book/33-ethp2p-2-coded-broadcast.md` 640-641 |
| E1 | CONFIRMED | EIP header: "author: Kamil Salakhiev (@kamilsa), Csaba Kiraly (@cskiraly), Potuz (@potuz), Raúl Kripalani (@raulk), Satyajit Das (@satushh)"; "status: Draft"; "created: 2026-09-05"; "discussions-to: https://ethereum-magicians.org/t/eip-8411-fast-execution-payload-broadcast/29613". Also: category Networking, requires 7732; master = `41ba25cc` only; CFI for Hegota since 2026-10-29. | `raw/seacast/eips/eip-8411_master.md` lines 1-12; forkcast `8411.json` |
| E2 | CONFIRMED | "`TOTAL_EXECUTION_PAYLOAD_CHUNKS` \| `64`"; `ExecutionPayloadBid.payload_chunks_root` "[New in this EIP]"; "each chunk is independently verifiable from a single bid signature check plus an inclusion proof" (`CHUNK_INCLUSION_PROOF_DEPTH` 6); topic `execution_payload_chunks` carries `PayloadChunk` messages, each forwarded "immediately, without waiting for the remaining chunks or for the beacon block". The chunked object is the serialized `ExecutionPayloadEnvelope` with `beacon_block_root` removed. | `raw/seacast/eips/eip-8411_master.md` |
| V9 | PARTLY | Times CONFIRMED: gossipsub p99 4.5215 s in the harness and 3.4735 s under Shadow (all-home, 500 nodes, **16 connections**, 1 MiB; `u1/seacast_compare.csv`, `u1/gossipsub_shadow_500.csv`). Bytes: 4.20 MiB per node on the wire in the harness and 3.40 MiB under Shadow, which is about 5.8 and 4.8 copies of the 0.711 MiB compressed payload (u3 `figure6.txt`: "against gossipsub (4.5265 s 5.83)"), not "~4 copies". The "4.4 copies" figure belongs to the ~70-connection setting where gossipsub took 6.3 s (26151 Table 1). | `raw/seacast/data/u1/`; `raw/seacast/data/u3_figure6.txt`; `raw/seacast/er_26151.md` Table 1 |

## Corrections (technical review of Chapter 35, 2026-11-27)

- 2026-11-27: §3 "Lean twin": at v0.12.0 the twin transcribes `seacast-lite.md`'s Python only, "nor `seacast.md`'s own
  functions" (`formal/README.md` at v0.12.0); v0.13.0-rc.1 extends it to `seacast.md` ("The Lean twin now covers
  SEACAST", CHANGELOG). "Both documents" holds only from v0.13.0-rc.1.
- 2026-11-27: §5 row 958-968: "even before the beacon block arrives" is Chapter 16's paraphrase, not EIP-8411's text.
  The EIP (master = `41ba25cc`) says a chunk "MUST be forwarded immediately, without waiting for the remaining chunks or
  for the beacon block".
- 2026-11-27: the P2P call of 18 November: "scope may be reconsidered" is the machine-made tldr. In the transcript the
  co-author says the EIP "is CFI" and "we will reconsider the scope of the Hegota" (the fork's scope).
- 2026-11-27: lineage: the card reference cites "PULSE (2007) and source-coded epidemic streaming (Bonald et al., 2008)"
  for card 6; "source-coded epidemic streaming" is Bonald et al.'s, not PULSE's. Card 16's Earliest-Latest and
  most-deprived-peer rules are cited as "related", not as sources.

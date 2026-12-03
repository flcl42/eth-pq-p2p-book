# ethereum/EIPs PR #12674

Title: Update EIP-8411: add a chunking descriptor, envelope root and Reed-Solomon scheme
Author: cskiraly
State: OPEN
Created: 2026-11-19T06:00:55Z  Updated: 2026-11-23T08:07:45Z

## Body

Stacked on #12671: @dknopik's commit moves payload chunks onto Waggle. This draft adds three commits. The first two are adapted from [SEACAST](https://github.com/cskiraly/seacast-spec), a broadcast protocol for Ethereum's large objects: a chunking descriptor in the bid, and erasure coding at rate one half. The third leaves dissemination scheduling to nodes, so that clients can adopt better scheduling gradually.

Peers verify chunks on arrival against the bid's descriptor (scheme, count, size and Merkle root), which replaces #12671's chunk root. They decompress only for tracked payloads. Plain chunks are 16 KiB except possibly the last, so the count follows the payload's size instead of being fixed at 64. Nodes check a separate envelope root before counting the envelope as received and again at import. Later schemes within these formats can ship through client upgrades. `envelope_root` covers the whole envelope and does not depend on ethereum/consensus-specs#5820; if that proposal is adopted, its payload root and the bid's existing commitments could replace `envelope_root`. The bid grows by 49 bytes over #12671 (81 over Gloas). Proofs grow from 6 to 11 hashes.

Reed-Solomon adds K parity chunks to K data chunks in the Leopard-RS layout. Any K distinct chunks of a correctly encoded set suffice, so a receiver can finish with any index it lacks. Receivers regenerate parity and check the descriptor, so all nodes reach the same verdict. Parity compresses little, so the Rationale proposes coding the compressed envelope instead, as SEACAST does, and discusses two ways to check such a set.

The third commit keeps #12671's push, announce, request and serve rules as the recommended schedule, and leaves to each node whom it pushes to, when it pushes, announces and serves, and whom it asks; every other rule still applies. Announcing a changed `have` and serving a request stay required, with their timing a recommendation, and `MAX_REQUESTS_PER_PEER` becomes the number of requests every node serves at least, with more outstanding only towards a peer that has said it serves more. `ChunkMetadata` gains a reserved flags byte and `piecesMetadata` a kind byte, so that later mechanisms both ends must support need no new version of the topic.

Authors, should the bid carry both commitments?

The Python reference reproduces klauspost/reedsolomon v1.12.5 vectors for GF(2^8) (up to 256 chunks) and GF(2^16) (larger sets). A benchmark of the Leopard-RS codecs in SEACAST's research implementation, with the same library on one AMD EPYC 9254 core, decodes from half the data and half the parity chunks, regenerates the parity and hashes the tree: 1.8 ms for 64 + 64 chunks of about 11.6 KB over GF(2^8) and 8.6 ms for 256 + 256 chunks of the same size over GF(2^16). SEACAST compresses before coding; this EIP's coded chunks are 16 KiB. The 16 KiB chunk size comes from a [gossipsub size sweep](https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025). First simulations over Waggle are in my comment on #12671. Both schemes retain #12671's dissemination parameters.

cc @kamilsa @potuz @raulk @satushh @dknopik


## Commits

cb6bac6f5c 2026-11-17T08:02:24Z Update EIP-8411: Disseminate payload chunks over Waggle
c334d593a8 2026-11-19T03:27:22Z Update EIP-8411: add a chunking descriptor and envelope root to the bid
71b27e1acc 2026-11-19T05:21:26Z Update EIP-8411: add a rate-one-half Reed-Solomon chunking scheme
523e798770 2026-11-19T05:58:57Z Update EIP-8411: leave dissemination scheduling to nodes
c3ecb42723 2026-11-22T00:13:09Z Update EIP-8411: disseminate the payload when the builder reveals it
c87a264064 2026-11-22T00:13:09Z Update EIP-8411: let an EIP that requires it assign schemes, kinds, f…

# ethereum/EIPs PR #12535

Title: Update EIP-8411: separate bal
Author: nerolation
State: OPEN
Created: 2026-10-17T06:48:38Z  Updated: 2026-11-16T17:29:23Z

## Body

Separate the EIP-7928 block access list from the rest of the EIP-8411 payload envelope before serialization and place its bytes first in the authenticated chunk stream, allowing earlier BAL reconstruction without another gossip topic or Merkle commitment.

## Commits

44ce517649 2026-10-17T06:03:24Z Update EIP-8411: separate BAL before chunking
b8abf43790 2026-10-17T06:34:33Z Clarify EIP-8411 BAL transport validation

## _comments cskiraly 2026-10-25T14:21:39Z  

@nerolation nice, and this is something we consider (as you've seen from my simulation runs dedicated to this question). I would hold back on merging anything like this in the spec before we arrive to the CFI decision, also because it conflicts (in text, not in essence) with other updates in preparation.

## _comments nerolation 2026-10-25T16:52:50Z  

Yeah I agree, I wouldn't merge it without broad consensus neither. Just throwing the 8146 idea out there again as I think it does make sense but requires the two objects, bal and payload, to be semantically separated inside the protocol.
The BAL can be released earlier than the payload (where builders may delay a bit to see some attestations for the beacon block to gain some safety against same-slot unbundling).
Also, payload and BAL are fundamentally different things and in the future we might even have node types that only need one but not the other - so, splitting the two would be great.

## _comments cskiraly 2026-10-25T17:44:56Z  

We are on the same page then. I will publish the simulations. There are a few aspects here, some of which I've already quantified:
- whether separating the two objects make sense (yes, because there are potentially different parties interested)
- how to represent this on the network, and how to handle erasure coding, if we EC them (separate pubsub topics (not necessarily gossipsub, pubsub topic in the generic networking sense); separate segmentation; separate erasure coding)
- whether to prioretize one or the other, and if so, how (from the simulations it seems that the best compromize for now is simply releasing the BAL segments first, without any further priority enforcement)

## _reviews sananpur01 2026-11-16T17:28:25Z APPROVED 



# ethereum/EIPs PR #12671

Title: Update EIP-8411: Disseminate payload chunks over Waggle
Author: dknopik
State: OPEN
Created: 2026-11-17T08:04:01Z  Updated: 2026-11-27T02:32:18Z

## Body



## Commits

cb6bac6f5c 2026-11-17T08:02:24Z Update EIP-8411: Disseminate payload chunks over Waggle

## _comments cskiraly 2026-11-19T06:03:56Z  

@dknopik As agreed, Waggle fits EIP-8411 well as its low-level transport, but I don't think it fits as protocol logic. I've stacked three commits on this branch in #12674 (draft so it is not merged automatically). The first two add a chunking descriptor in the bid in place of the fixed 64 chunks, and a Reed-Solomon scheme at rate one half, which the open question on erasure coding invites. Both draw on SEACAST, the broadcast protocol I've been working on for EIP-8411. The first commit also adds a whole-envelope commitment, so that consensus verifies the envelope without recomputing the chunks. The third concerns the dissemination rules on top of Waggle, which is where I'd go a different way (below).

**Dissemination.** I agree with Waggle as the transport, not with the dissemination logic this PR puts on it. The rules are close to the stack of mechanisms, or cards, that I described in [EIP-8411: what segmented payload diffusion is made of](https://ethresear.ch/t/eip-8411-what-segmented-payload-diffusion-is-made-of/26025) (tiers 1 to 3) and [Informed Diffusion](https://ethresear.ch/t/informed-diffusion-making-home-builders-publish-fast/26151) (tier 4), and specified card by card in [SEACAST](https://github.com/cskiraly/seacast-spec/blob/v0.10.4/protocol.md):

| card | here |
| --- | --- |
| 1, chunks committed in the bid | the same |
| 2, batch publishing | not here |
| 3, announce instead of push | the same: push to `PUSH_PEERS` peers, announce to the rest |
| 4, the phase | another form: pushing stops 250 ms after the first chunk, where card 4 shrinks the push budget by the peers that already hold the chunk |
| 5, disciplined pulls | in part: requests by index, one outstanding per peer, asked again after a timeout, possibly of another peer, and optionally none to a peer that left one unanswered; card 5 adds one ask per chunk across all peers, and a last resort |
| 6, the erasure code and stop-pull | not here; #12674 adds them |
| 7, a bitmap of holdings per payload | the same, as `have` |
| 11, a push budget of 2 | the same value, `PUSH_PEERS = 2` |
| 16, push to the peers furthest behind | another rule: the peers with the fewest pending messages |
| 8 to 10, 12 to 15, 17 | not here |

I propose that the recommended schedule here be **SEACAST Tier 3 with cards 7 to 11**: tier 3's cards 1 to 6, this PR's bitmaps as card 7, and cards 8 to 11 (cancelling a queued chunk the peer has said it holds, rarest first, the decode claim, a push budget of 2), in place of the push phase and the request rules. Tier 3 is specified and measured on gossipsub: in Informed Diffusion's Table 1 (500 nodes, 1 MiB, an all-home network) it reached a p99 of 0.71 s against tier 2's 0.87 s, at 2.5 copies of the payload against 2.0. In first simulations on Waggle (below), tier 3 takes most of the time off this PR's p99, and in the research code cards 8 to 11 take off the bytes tier 3 adds. Tier 3 pushes and announces within a mesh of about 8 peers, where this PR uses every connection; how nodes form such a set over Waggle is open. Cards 8, 9 and 11 are each node's own choice; card 10's claim needs a flag, which #12674's third commit makes room for. #12674 brings a variant of card 6, which codes the uncompressed envelope; its Rationale proposes coding the compressed one, as card 6 does, with two ways to check such a set. #12674's third commit keeps the rules here as the recommended schedule, lets a node schedule differently within the other rules, and reserves a flags byte in `ChunkMetadata` and a kind byte in `piecesMetadata`, so that clients can add further cards one release at a time.

**First simulation results on Waggle.** These are preliminary, and I'll update them as the runs finish. Both simulators use 1 MiB payloads. For each payload they take the p99, over the nodes, of the time until a node holds enough chunks to rebuild the payload; a cell is the median of that over payloads 2 to 6, then over seeds, and a range runs from the lowest to the highest seed. Bytes are those a node receives per payload. In the all-home network every node has 50/100 Mbit/s; in the mixed one a fifth of the nodes, and the builder, have 1 Gbit/s.

The research code is SEACAST's research harness in Prysm, over go-libp2p's simulated network with a virtual clock; it is not public yet. In it, SEACAST's tiers and our implementation of this PR's rules both run on go-waggle, over the same 16 connections per node: SEACAST pushes within a mesh of about 8 of them, and this PR's rules use all 16. Every node tracks the payload from 500 ms before the builder publishes. This PR's builder pushes each chunk to 2 peers, with no per-peer limit. In SEACAST's tiers, card 10 is the claim at K alone, and no chunk is rebuilt.

The toy is the simulator in SEACAST's spec repository: pure Python, executing SEACAST's pseudocode on a simple network model (geographic latencies, the links above, a fair-shared uplink and a first-in, first-out downlink), not on Waggle itself. It runs SEACAST's tiers on a gossipsub-style mesh of 8, and our re-implementation of this PR's rules, not public, on all 70 connections. Every node gets the block when the builder publishes. Its numbers check mechanisms; they are not measurements.

| p99, and bytes received per node and payload | SEACAST tier 4 | SEACAST tier 3 | SEACAST tier 3 + card 7 | SEACAST tier 3 + cards 7–11 | this PR | this PR with #12674's coded scheme |
| --- | --- | --- | --- | --- | --- | --- |
| research code, 100 nodes, all-home, 10 seeds (MiB) | 556 ms, 1.23 | 568–585 ms, 1.70–1.78 (3 seeds) | 592 ms, 1.77 (1 seed) | 578–600 ms, 1.24–1.28 (2 seeds) | 985 ms, 1.36 | 938 ms, 1.49 |
| research code, 100 nodes, mixed, 10 seeds (MiB) | 413 ms, 1.55 | 476–531 ms, 1.89–2.15 (3 seeds) | 511 ms, 1.83 (1 seed) | 481–551 ms, 1.43–1.47 (2 seeds) | 775 ms, 1.65 | 540 ms, 1.85 |
| research code, 500 nodes, all-home, 1 seed (MiB) | 635 ms, 1.31 | running | running | running | 1,088 ms, 1.28 | 999 ms, 1.39 |
| research code, 500 nodes, mixed, 1 seed (MiB) | 480 ms, 1.66 | running | running | running | 811 ms, 1.59 | 665 ms, 1.79 |
| toy, 500 nodes, all-home, 1 seed (copies of the compressed payload, about 0.71 MiB each) | 621 ms, 2.20 | | 584 ms, 2.61 | 611 ms, 2.67 | 803 ms, 2.16 | 779 ms, 2.29 |
| toy, 500 nodes, mixed, home nodes, 1 seed (copies) | 409 ms, 2.67 | | 482 ms, 2.89 | 489 ms, 3.52 | 590 ms, 2.68 | 506 ms, 3.15 |

A single seed checks a mechanism, it does not measure. The parity of #12674's coded scheme compresses little under the per-chunk Snappy: at exactly 1 MiB it has 65 data and 65 parity chunks. In the toy, card 16 is on in every SEACAST column, and tier 3 + card 7 pushes no rebuilt chunks. Tier 3 + cards 7–11 pushes them without card 12's projection, which costs it copies in the mixed network (3.52 against tier 4's 2.67). This PR leaves open how many chunks a builder pushes to each peer (a MAY, with no number). The toy's rows use 4. For plain chunks that is the best of 2, 4, 8, 16 and 64, and 2 cost about 50 ms at the p50 in the mixed network. For the coded scheme it is our default rule, 2 pushes for each of its 130 chunks spread over 70 peers and rounded up, and the best at home; in the mixed network a limit of 130 brings its home nodes to 472 ms at 4.02 copies. What the runs show so far:

- In the all-home network, 54 % of the chunks become valid at a node after its 250 ms push phase, and are then only announced and served; 47 % of the chunks sent are answers to requests, one at a time per peer; and 44 % of the chunks sent arrive as duplicates. In the mixed network these are 26 %, 30 % and 54 % (research code, 100 nodes, medians over 10 seeds and 5 payloads). Tier 3 has the same share of duplicates (43 %), and cards 8 to 11 cut it to about a fifth (1 seed).
- None of the single changes we tried closes the gap (toy, 1 seed, `PUSH_PEERS` kept at 2). An unlimited push phase, no request delay and no announcement batching each moved the p99 by at most 27 ms towards tier 4 in one network, and away from it in the other. Two or four requests per peer, and a builder pushing at once, made it slower, by 30 to 291 ms. Differences of 10 to 20 ms are within the spread over payloads.
- In the research code, tier 3 alone has a 35 to 41 % lower p99 than this PR, for 18 to 29 % more bytes (seeds 7 and 8, both networks). Tier 3 + card 7 runs like tier 3: the bitmaps alone do not cut the duplicate pushes (1 seed). Cards 8 to 11 (cancelling a queued chunk the peer has said it holds, rarest first, the decode claim, a push budget of 2) bring the bytes below this PR's at about tier 3's p99: 578–600 ms and 1.24–1.28 MiB all-home (2 seeds). In the toy, where a decoded node also pushes the chunks it rebuilt, tier 3 + cards 7–11 carries more bytes than tier 3 + card 7.

If I've misread any of this PR's rules in our implementation, tell me and I'll rerun.

Four points on #12671 as it stands:

- **Counted before the commitment check.** A set of proof-valid chunks can reassemble into an envelope that passes the receive checks, can count for `payload_present` if received in time, enters `seen.execution_payloads`, and then fails the commitment check at import, where `verify_execution_payload_envelope` recomputes the chunk root. The commitment check belongs with the checks that replace the signature check.
- **Self-builds.** A self-build's bid signature is the point at infinity, so "the signature on the bid authenticates it" holds only for builders; for a self-build it is the proposer's signature on the block.
- **Bid size limit.** `payload_chunks_root` adds 32 bytes to the bid, so the networking limit `MAX_SIGNED_EXECUTION_PAYLOAD_BID_SIZE` needs to grow by as much, from 196,932 to 196,964.
- **v2 response size.** `ExecutionPayloadEnvelopeWithRoot` adds 36 bytes to the envelope, so both v2 methods need an uncompressed response-chunk limit of `MAX_PAYLOAD_SIZE + 36` to carry every permitted envelope.

#12674 carries the first three in its own text, its limit at 197,013 with its own fields; the fourth is open there too, and #12674 falls back on `ExecutionPayloadEnvelopesByRoot`.


## _comments aarshkshah1992 2026-11-19T09:33:24Z  

I really think Waggle should get it's own EIP so that we can discuss it's design space/tradeoff cleanly without getting caught up in the specifics of how Enevelopes/Payloads work. 

Then, we can rewrite the existing EIP to just point to the Waggle EIP and that will make 8411 easier to read/reason about as well.

## _comments cskiraly 2026-11-19T13:56:19Z  

> I really think Waggle should get it's own EIP so that we can discuss it's design space/tradeoff cleanly without getting caught up in the specifics of how Enevelopes/Payloads work.
> 
> Then, we can rewrite the existing EIP to just point to the Waggle EIP and that will make 8411 easier to read/reason about as well.

I think Waggle should have its scope defined more clearly, and it should have its specification first. Whether in the form of an EIP or not is almost a secondary question compared to the importance of having these defined.

The problem here in this PR is that there are two "Waggles":
1. the Waggle we were discussing to have in EIP-4811: the low-level abstraction layer which defines a common vocabulary for pub-sub applications, supporting the requirements of protocols aimed at various traffic patterns, but which explicitly delegates traffic pattern specific protocol logic to the higher layers;
2. the application logic "Waggle", which it new here and which Waggle is not supposed to define.

I think we can use the first one, in fact I already have bindings to it from SEACAST. I do not support the second one, which is inefficient and feels out-of-scope for Waggle, or at least not in-line with what we've discussed in the past.


## _reviews aarshkshah1992 2026-11-19T09:31:29Z COMMENTED 



## _reviews masyoda25 2026-11-21T09:27:12Z APPROVED 



## _reviews dknopik 2026-11-27T02:30:34Z COMMENTED 



## _reviews dknopik 2026-11-27T02:31:28Z COMMENTED 



## _review_comments aarshkshah1992 2026-11-19T05:58:20Z  EIPS/eip-8411.md

Okay so we agree that Waggle will depend on libp2p streams and not QUIC streams, right ?

## _review_comments aarshkshah1992 2026-11-19T06:03:08Z  EIPS/eip-8411.md

Would be nice to note down the benefits of this i.e. reduced chatter/bandwidth usage (as no more control messages) and better de-dup if app layer shards requests effectively using the bitmap (but that is left to the layer, just note that is now possible because of Waggle)

## _review_comments aarshkshah1992 2026-11-19T06:04:08Z  EIPS/eip-8411.md

What does waggle have to do with making this a `uint8` ?

## _review_comments aarshkshah1992 2026-11-19T06:05:13Z  EIPS/eip-8411.md

Why are we getting rid of "`hash_tree_root` of the `Vector[Bytes32, TOTAL_EXECUTION_PAYLOAD_CHUNKS]` of SHA-256 hashes of the chunks of the serialized `ExecutionPayloadEnvelope`" ?

## _review_comments aarshkshah1992 2026-11-19T09:29:58Z  EIPS/eip-8411.md

I don't think we need to explain specifics of progressive containers here. We can just link to that EIP.

## _review_comments dknopik 2026-11-27T02:30:33Z  EIPS/eip-8411.md

Nothing specific, this was modified to match up with my prototype

## _review_comments dknopik 2026-11-27T02:31:28Z  EIPS/eip-8411.md

Yes, waggle builds upon libp2p and does not care about the underlying transport


# SEACAST for WOOF: the SW-Pull+2 profile

> **First draft, 2026-12-03.** This is a short profile of one SEACAST configuration, SW-Pull+2, the variant a simulation study measured best at 928 hosts. SW stands for SEACAST for WOOF, and a WOOF is any protocol that aims to solve the aggregate distribution problem: getting every aggregate proof to every node fast. The profile is written in the form of Kamil Salakhiev's "Fast leanVM Proof Broadcast" draft, section by section, so the two can be read side by side. It is not SEACAST's spec: [`seacast.md`](https://github.com/cskiraly/seacast-spec/blob/cda2a27d7cbd9d3812c1151c9d579cc57600a1c1/seacast.md) and [`seacast-lite.md`](https://github.com/cskiraly/seacast-spec/blob/cda2a27d7cbd9d3812c1151c9d579cc57600a1c1/seacast-lite.md) stay the reference.

## Abstract

An aggregator of the PQ fork proves its committee's leanXMSS signatures with a leanVM proof of a few hundred kilobytes. This profile broadcasts that proof over Waggle as SEACAST does: the aggregator erasure-codes the proof into N chunks of which any K rebuild it, builds a Merkle tree over the N chunks, and signs a header that holds the tree's root in place of the proof. Nobody pushes chunks. Every node announces the chunks it holds, and asks for the chunks it lacks, one ask at a time to each peer, with room for two asks beyond the K it needs. A node stops asking once it holds any K chunks and rebuilds the proof.

## Motivation

The reasons to chunk a proof, and to sign a root rather than the proof, are those of Kamil's draft: a proof of several hundred kilobytes on a gossipsub topic arrives several times over and travels a full message per hop, and a leanXMSS signature is too large to repeat in every chunk.

This profile differs from that draft in two ways, each measured in a simulation of 928 hosts with proofs of 200,000 bytes:
- **The chunks are erasure-coded.** A node needs any K of N = 2K chunks, not every chunk. The last chunks a node lacks are the slowest to find, and with a code no single chunk is one the node must have. A peer that announces chunks and does not serve them then delays one ask, not a chunk the node cannot do without.
- **Nobody pushes.** The aggregator offers every chunk to its peers, and every node pulls. Without pushes, no chunk arrives twice unasked, and a node asks each peer for at most one chunk of a proof at a time.

In the simulation (one seed), the aggregators of 16 committees each released one proof at the same time. With this profile, 95 % of honest hosts held all 16 proofs after 1,185 ms, against 1,238 ms with KW4, which with KW5 was the strongest of the five variants of Kamil's design that the study ran, and a host sent 4.35 MB for the 16 proofs, against 3.86 MB. With 20 % of hosts withholding it took 1,502 ms against 3,400 ms, and with 20 % lying about what they hold, 1,633 ms against 3,650 ms. The Rationale gives the conditions.

## Specification

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and "OPTIONAL" in this document are to be interpreted as described in RFC 2119 and RFC 8174.

In this document, the proof is the `AttestationProof` of an aggregate, the header is its `SignedAggregateHeader`, and the aggregate is both together. A *group* is the set of N chunks of one proof.

### Parameters

| Constant | Value | Description |
| --- | --- | --- |
| `UNIT` | `16384` bytes | Target size of a chunk |
| `MAX_DATA_CHUNKS` | `MAX_STARK_PROOF_SIZE // UNIT` (64) | Largest K |
| `MAX_PROOF_CHUNKS` | `2 * MAX_DATA_CHUNKS` (128) | Largest N |
| `PROOF_CHUNK_INCLUSION_PROOF_DEPTH` | `7` | `log2(MAX_PROOF_CHUNKS)` |
| `MAX_PROOF_CHUNK_SIZE` | `UNIT` | Largest chunk |

### Custom types

| Name | SSZ equivalent | Description |
| --- | --- | --- |
| `ChunkIndex` | `uint8` | Index of a chunk, `0` through `N - 1` |
| `Chunk` | `ByteList[MAX_PROOF_CHUNK_SIZE]` | A data chunk (a slice of the serialized proof) or a parity chunk |

### Commitment

The aggregator signs an `AggregateHeader`, which is the `AggregateAndProof` of the PQ fork with a commitment to the coded proof in place of the proof:

```python
class AggregateHeader(Container):
    aggregator_index: ValidatorIndex
    aggregate: Attestation
    proof_length: uint32
    proof_chunks_root: Root

class SignedAggregateHeader(Container):
    message: AggregateHeader
    signature: XMSSSignature
```

They replace `AggregateAndProof` and `SignedAggregateAndProof`, which nodes no longer broadcast. `proof_length` is the length of the serialized proof, and `proof_chunks_root` the root of the tree over its N chunks (Coding, below). The signature, its domain and its leaf are those of Kamil's draft: one leanXMSS signature at the aggregator's one leaf for the slot commits to the attestation data, the aggregation bits, the aggregator and every chunk. An aggregator MUST NOT sign two different `AggregateHeader`s for the same slot.

### Coding

The aggregator MUST derive the chunks, and therefore `proof_chunks_root`, as follows.

```python
def code_shape(proof_length: uint32) -> Tuple[int, int, int]:
    K = (proof_length + UNIT - 1) // UNIT        # data chunks
    size = ((proof_length + K - 1) // K + 63) // 64 * 64    # bytes per chunk, a multiple of 64; the last data chunk may be shorter
    return K, 2 * K, size                         # K, N, size

def compute_proof_chunks(proof: AttestationProof) -> List[Chunk]:
    data = serialize(proof)
    K, N, size = code_shape(len(data))
    segments = [data[i * size:(i + 1) * size] for i in range(K)]
    parity = rs_encode([pad(s, size) for s in segments], N - K)    # pad appends zero bytes up to `size`
    return segments + parity

def compute_proof_chunks_root(proof: AttestationProof) -> Root:
    return merkle_root([sha256(b"\x00" + chunk) for chunk in compute_proof_chunks(proof)])
```

- **The code.** `rs_encode` is a systematic Reed–Solomon code over GF(2⁸), in the layout of Leopard-RS, which takes chunks of a multiple of 64 bytes. Chunks `0` to `K - 1` are the serialized proof itself, and chunks `K` to `N - 1` are parity, so any K distinct chunks rebuild the proof. A proof of 200,000 bytes gives K = 13 and N = 26, in chunks of 15,424 bytes, the last data chunk 14,912.
- **The tree.** Its leaves are `sha256(0x00 ‖ chunk)` and its inner nodes `sha256(0x01 ‖ left ‖ right)`, padded to `MAX_PROOF_CHUNKS` leaves with zero digests, so that every inclusion proof has `PROOF_CHUNK_INCLUSION_PROOF_DEPTH` digests.
- **Decoding.** Once a node holds any K valid chunks of a group, it pads the last data chunk, if it holds it, with zero bytes to `size`, recovers the data chunks, deserializes the proof from their first `proof_length` bytes, and requires `compute_proof_chunks_root(proof)` to equal `proof_chunks_root`. Only the aggregator can make this check fail, and it then fails at every node.

Each chunk is disseminated in a `ProofChunk`:

```python
class ProofChunk(Container):
    index: ChunkIndex
    chunk: Chunk
    chunk_inclusion_proof: Vector[Bytes32, PROOF_CHUNK_INCLUSION_PROOF_DEPTH]
```

`verify_proof_chunk_inclusion_proof(proof_chunk, header)` checks that `index` is below the N that `code_shape` gives for `header.message.proof_length`, that `chunk` has `size` bytes, or `proof_length - (K - 1) * size` if it is the last data chunk, and that `chunk_inclusion_proof` is the Merkle branch of the chunk's leaf under `proof_chunks_root`.

### Networking

This profile runs on top of Waggle (`/waggle/1.0`), on the Waggle topic `beacon_aggregate_and_proof`, with the topic ID, fork digests and size limits of Kamil's draft. Each Waggle message carries one SEACAST message, encoded as [`seacast-bindings.md`](https://github.com/cskiraly/seacast-spec/blob/cda2a27d7cbd9d3812c1151c9d579cc57600a1c1/seacast-bindings.md) §1 and §3 define.

#### Messages

| Message | Content | Sent |
| --- | --- | --- |
| `JOIN` | the proof's object type | once per link, first |
| `GRAFT`, `PRUNE` | a neighbour relation, both directions; a `GRAFT` is answered by a `GRAFT` marked `answer` or by a `PRUNE` | to keep neighbours (below) |
| `HAVE`, holding | a group and a bitmap of the chunks the sender holds, all valid; `claim_all` and `complete` once it holds any K | to neighbours and to a chunk's sender |
| `HAVE`, offer | a group and a bitmap of chunks the receiver may ask for | Publish and Offer, below |
| `WANT` | a group and the index of one chunk the sender asks for | Ask, below |
| `CHUNK` | a `ProofChunk` of a group, and the `SignedAggregateHeader` while the receiver is not known to hold it | Serve, below |

A group is named by SEACAST's `GroupId` of the proof's object type, whose key is `hash_tree_root` of the `AggregateHeader`. A holding tells a peer what not to send; only an offer lets the peer ask.

#### Neighbours

A node keeps a set of neighbours on the topic, as gossipsub keeps a mesh: it sends a `GRAFT` to a peer it wants as a neighbour, and the peer answers yes while it has fewer than `D_HIGH` neighbours, else no. At each heartbeat, a node with fewer than `D_LOW` neighbours grafts peers up to `D`, and one with `D_HIGH` or more prunes down to `D`, at random. A relation is symmetric: both ends count it.

#### Group state

A node tracks a group from its first valid chunk until the end of the aggregate's tracking window, as Kamil's draft defines it. For each tracked group it keeps:
- the header, and the chunks it holds, each verified against the header;
- per peer, the chunks the peer holds, from its holdings and from what the two exchanged;
- per peer, the chunks it offered, for `OFFER_TTL` after its last offer of the group;
- its open asks, and per peer and group whether that peer is parked.

A node keeps offers from one peer for at most `MAX_UNOPENED_GROUPS` groups it does not track yet, and ignores further offers from that peer for other such groups until one of them is tracked or its offers expire.

#### Validation

A node checks each message it receives as follows, and a header as Kamil's draft checks it. _[IGNORE]_ drops the message. _[REJECT]_ drops it and SHOULD penalize the sender.

- _[IGNORE]_ The group is not one the node dropped, and is not past its tracking window.
- _[REJECT]_ A `CHUNK`'s header, if the node does not hold one yet, passes the header checks of Kamil's draft, its `proof_length` is between 1 and `MAX_STARK_PROOF_SIZE`, and its `hash_tree_root` is the group's key.
- _[IGNORE]_ A `CHUNK` comes with a header, or the node holds the group's header.
- _[REJECT]_ A `CHUNK` passes `verify_proof_chunk_inclusion_proof`.
- _[REJECT]_ A `HAVE` names no index at or beyond the group's N, once the node knows N.
- _[IGNORE]_ A `WANT` asks for an index below the group's N.
- _[REJECT]_ A `WANT` asks for no chunk its sender claimed in its own holding.

A chunk that passes is stored, unless the node holds that index already.

#### Header

A node sends the `SignedAggregateHeader` with a `CHUNK` to a peer that is not known to hold the group: one that has sent the node no chunk or holding of the group, and to which the node has sent no chunk of it on the current link. On a new link, nothing is known.

#### Dissemination

The following parameters tune the dissemination. They are not part of consensus, and nodes MAY use different values. The values are those measured.

| Name | Value | Description |
| --- | --- | --- |
| `D`, `D_LOW`, `D_HIGH` | 8, 4, 12 | Neighbours kept |
| `HEARTBEAT` | 300 ms | Period of the neighbour upkeep and of the gossip |
| `GOSSIP_PEERS` | `min(n, max(6, ⌊0.25 × n⌋))`, of the n peers that joined the topic and are not neighbours | Peers each heartbeat's gossip offers to |
| `GOSSIP_HISTORY` | 3 heartbeats | Chunks the gossip offers |
| `ASK_WINDOW` | 400 ms | Time after an ask before the chunk is asked of another peer |
| `PROMISE` | 800 ms | Time after an ask is written before an unanswered peer is parked |
| `PARK_TTL` | 30 s | How long a parked peer is not asked for the group |
| `ASK_SPARE` | 2 | Asks of a group allowed beyond K |
| `OFFER_TTL` | 30 s | Lifetime of a peer's offers of a group after its last one |
| `MAX_UNOPENED_GROUPS` | 64 | Groups not yet tracked that one peer's offers may name |
| `MAX_ANSWERS` | 3 | Answers per chunk to one asker |
| `SEND_WINDOW` | the uplink × 132 ms | Bytes of chunks written and not yet acknowledged, over all peers |

A node disseminates the chunks of the groups it tracks as follows:

- **Publish.** The aggregator signs the header, computes the chunks, offers every chunk to every peer on the topic, and gossips them as a node gossips the chunks it received (Offer). It pushes nothing.
- **Hold.** When a chunk passes validation, the node MUST send its holding of the group to the chunk's sender, and to its neighbours if it did not hold that index.
- **Offer.** When a chunk passes validation at an index the node did not hold, the node offers it to each neighbour that is not known to hold it, except the sender. At each heartbeat, it also offers the chunks it received in the last `GOSSIP_HISTORY` heartbeats to `GOSSIP_PEERS` peers that are not its neighbours, chosen at random, one peer every `HEARTBEAT / 16`. An offer names only what the peer is not known to hold. A node does not offer the chunks it rebuilt.
- **Ask.** A node asks for the chunks it lacks from peers that offered them, through `WANT`, with these limits:
  - **one ask per chunk:** it does not ask for a chunk it asked for less than `ASK_WINDOW` ago, of any peer;
  - **one ask per peer and group:** it keeps at most one ask of a group open at each peer, from the ask until the chunk arrives from that peer or `ASK_WINDOW` has run;
  - **K plus two:** it makes no new ask of a group while the chunks it holds and the chunks it lacks and asked for less than `ASK_WINDOW` ago number K + `ASK_SPARE` or more. The asks of move on and of the last resort are not capped, and neither is any ask before the node holds the header, which gives K;
  - **move on:** a chunk not received within `ASK_WINDOW` is asked of another peer that offered it: first one not asked for it yet, in the order they offered it, then the one asked for it longest ago;
  - **park:** a peer that has not answered `PROMISE` after the ask was written is parked for the group for `PARK_TTL`, and is not asked for its chunks. When every peer that offered a chunk is parked, the node asks each of them once more, after waits of `PROMISE × 2ⁿ`, where n is the number of them already asked.

  On an offer, the node asks the peer for one of the offered chunks, picked at random, if the limits allow. The others wait until a peer comes free for the group, or the cap leaves room.
- **Complete.** When a node holds any K chunks of a group, it stops asking for the group, and its holdings carry `claim_all` and `complete` from then on (Hold). It decodes; once decoding succeeds, it holds the rebuilt chunks and sends its neighbours its holding with all N chunks. It then checks the aggregate as Kamil's draft does, with `stark_verify_aggregates`. If decoding or a check fails, the aggregate is invalid: the node drops the group, stops offering and serving it, and does not penalize its peers. Otherwise it processes the aggregate as Kamil's draft does.
- **Serve.** A node MUST answer a `WANT` for a chunk it holds, received or rebuilt, unless the asker claimed the chunk, or it answered `MAX_ANSWERS` asks for that chunk from the asker already. A chunk being rebuilt is not held until decoding ends. When several chunks wait to be written, it SHOULD write first the chunk its peers hold fewest of. It SHOULD keep at most `SEND_WINDOW` bytes of chunks written and not acknowledged, and drop a queued chunk its peer has since claimed.

To avoid being penalized, a node MUST NOT send a holding that names an index it does not hold, MUST NOT ask for a chunk it claimed itself, and MUST NOT send a chunk that fails validation.

### Open questions and future considerations

- **The code.** The simulation used another systematic Reed–Solomon construction over GF(2⁸) than Leopard-RS's. Both give any-K decoding, and the choice changes no message.
- **Offers and neighbours.** The aggregator offers to every peer, and a relay to its neighbours. Whether relays should offer to every peer too, as Kamil's draft announces to every peer, was not measured.
- **Rebuilt chunks.** A decoded node does not offer the chunks it rebuilt, so its peers do not ask for them. Offering them could shorten the tail where many hosts withhold, at the cost of offers that are rarely taken.

## Rationale

**Why erasure coding.** With N = 2K, a node needs any K of the N chunks, so it can stop at K and ask each peer for whatever that peer offers. Without a code, the last chunk is one the node must get, from whichever peers hold it.

**Why nobody pushes.** A push sends a chunk without knowing whether the peer still needs it, so a pushed chunk can arrive twice. A pulled chunk arrives once per ask. The aggregator offers every chunk to every peer rather than pushing a few, so its upload goes to the peers that ask first.

**Why one ask per peer and group.** A peer that is asked for several chunks of a group at once serves them one after another, and the asker waits for the last. One ask at a time spreads a group over more peers, and a peer that does not answer holds up only one chunk. Kamil's draft also requests one chunk per peer at a time (`MAX_REQUESTS_PER_PEER`).

**Why two spare asks.** With no spare asks (`ASK_SPARE` 0), a node asks for no more new chunks than it still needs for K, and it reaches the bytes of KW4. But then every ask it has open is one it needs: a peer that offers and does not answer leaves the node short of K for a whole `ASK_WINDOW`, and a peer that lies offers first. Two spare asks let a node ask other peers for two more chunks than it needs, so one unanswered ask does not hold it up. In the simulation, with one proof from each of 16 committees, released together, and one seed:

| Scenario | No spare asks | Two spare asks | KW4 |
| --- | --- | --- | --- |
| No withholders | 1,332 ms, 3.89 MB | 1,185 ms, 4.35 MB | 1,238 ms, 3.86 MB |
| 20 % withholders | 2,015 ms, 4.81 MB | 1,502 ms, 5.16 MB | 3,400 ms, 4.81 MB |
| 20 % liars | 3,076 ms, 4.79 MB | 1,633 ms, 5.11 MB | 3,650 ms, 3.87 MB |

The times are the 95th percentile, over honest hosts, of the time to hold all 16 proofs, and the bytes are the mean an honest host sends for the 16 proofs. Two spare asks allow 2 open asks of a group beyond K, 15 % at K = 13; measured, they cost 11.8 % more bytes without withholders, 7.3 % with withholders and 6.7 % with liars. They buy 11 % less time without withholders, 25 % with withholders and 47 % with liars. With 4 proofs a committee whose aggregators publish 0.6 s apart (64 proofs, one seed, timed from the first release), they buy only 2.8 % (3,173 against 3,263 ms) for 12.1 % more bytes. The byte percentages are computed from the rounded figures. The cost is paid in every round, attacked or not, and the gain grows with the attack. Where bytes matter more than resistance to withholding, `ASK_SPARE` 0 is the point of the same rules that matches KW4's bytes.

**Why the window and the promise are long.** An ask's answer can take a few hundred milliseconds when the peer's uplink is busy. A short `ASK_WINDOW` moves on from a peer that would have answered, and asks again for a chunk already on its way. The window trades time for bytes: measured without the one-ask rule, going from 200 and 400 ms to 400 and 800 ms took 9.9 % more time for 17.9 % fewer bytes, on the means of three seeds. This profile takes 400 and 800 ms, close to KW4's timer of about half a second, and the one-ask rule and the spare asks win the time back.

**Why the header and the commitment are Kamil's.** They solve the same problem, a signature too large for every chunk, in the same way. The only change is that the root covers N coded chunks and the header carries the proof's length, from which a node derives K, N and the chunk size.

## Security Considerations

The considerations of Kamil's draft on the commitment, the header and invalid proofs apply unchanged: chunks are authenticated through the header's signature, an aggregator can make the network carry an invalid proof once per slot it is selected for, and a node keeps the header of at most one aggregate per slot and aggregator. A coded proof is found invalid at the K-th chunk, when the node decodes, rather than at the last.

**Withholders.** A peer that offers chunks and does not serve them is parked for the group after `PROMISE`, and its offers then wait behind every other peer's. Each withholder costs a node one ask per group, and can cost a second before it is parked, since `ASK_WINDOW` is shorter than `PROMISE`, plus the asks of the last resort.

**Liars.** A peer that offers chunks it does not hold is treated as a withholder. It cannot make a node accept a false chunk, which fails validation and counts against it.

**State.** A peer can offer groups that do not exist, under keys no header has. A node keeps offers for at most `MAX_UNOPENED_GROUPS` such groups per peer, and each offer lives `OFFER_TTL`. Asking for a group that does not exist costs the node an ask, and the peer is then parked, or penalized if it answers with a false chunk.

**Answers.** A node answers a peer at most `MAX_ANSWERS` times per chunk, so a peer cannot make it upload one chunk without bound.

## Copyright

Copyright and related rights waived via CC0.

---

**Cite as.** Csaba Kiraly, "SEACAST for WOOF: the SW-Pull+2 profile", notes.ethereum.org, 3 December 2026, <https://notes.ethereum.org/@cskiraly/seacast-for-woof-sw-pull2>, first draft.

<details><summary>BibTeX</summary>

```bibtex
@misc{kiraly2026seacastswpull2,
  author       = {Kiraly, Csaba},
  title        = {{SEACAST} for {WOOF}: the {SW-Pull+2} profile},
  howpublished = {notes.ethereum.org},
  year         = {2026},
  month        = dec,
  url          = {https://notes.ethereum.org/@cskiraly/seacast-for-woof-sw-pull2},
  note         = {First draft}
}
```
</details>

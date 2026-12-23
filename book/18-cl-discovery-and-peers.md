# Chapter 18. Discovery and peer management on the consensus layer

> **In one paragraph.** A beacon node does not need just any peers. It needs peers on its own chain and fork, peers on
> the attestation and sync-committee subnets of its duties, and peers that hold the data columns it lacks, and all of
> them must fit into about a hundred connection slots. This chapter shows how the consensus layer solves that with
> discv5, a signed Ethereum Node Record (ENR) that advertises a node's duties, and a peer manager in every client. You
> will be able to decode a consensus ENR field by field, compute a fork digest, predict how many peers a node needs
> for full subnet and column coverage, and judge why each piece was built this way. Chapter 17 gave the connection;
> Chapter 19 uses the peers to build the gossip mesh.

**You need:** Chapter 4 (Finding peers: Kademlia, Sybil and eclipse, NAT basics), Chapter 8 (discv5 and the ENR
format), Chapter 17 (libp2p as Ethereum uses it), Chapter 21 (Attestations on the wire: subnets and the backbone),
Chapter 23 (Blobs and data availability: custody groups).  **You will meet again:** Chapter 19 (Gossipsub I), Chapter
20 (Gossipsub II: scoring), Chapter 22 (Request/response: `Status`, `MetaData`, `Goodbye`), Chapter 24 (Attacks,
privacy and measurement), Chapter 30 (Lean networking), Chapter 38 (Secure channels and node identity after elliptic
curves).

## 18.1 The problem: not just peers, but the right peers

Start the home node in Lisbon for the first time. It runs a beacon node with one validator (32 ETH) behind a NAT
router. Chapter 17 showed how it connects to a peer once it has an address. Now we ask which addresses it should
dial. Its duties give a list of needs:

1. **The right chain and fork.** Mainnet, not a testnet, and the current fork of mainnet, not the fork before it.
   A peer on another fork uses other gossip topics and other message types. A connection to it is wasted.
2. **The right attestation subnets.** Every beacon node serves 2 of the 64 attestation subnets as its share of the
   backbone (Chapter 21). Once per epoch the validator must also publish one vote on the subnet of its committee,
   and sometimes it is selected to aggregate there.
3. **The right sync-committee subnet**, during the roughly 27 hours in which its validator is a member of the sync
   committee.
4. **The right data columns.** Since Fulu (December 2025) a node with one validator custodies and samples 8 of the
   128 data columns of every block (Chapter 23). It needs peers on those 8 column subnets. When the validator
   proposes, it must push all 128 columns, one to each column subnet.
5. **Enough independent peers**, so that Mallory cannot surround it (the eclipse attack of Chapter 4).

And it has a budget. Client defaults lie "anything between 25 peers to 200", as a client developer put it in 2024; the
book's reference network uses about 100 peers per node.

### 18.1.1 The naive solution, and why it fails

The simplest thing that could work: find random nodes, connect to the first 100 that answer, and hope that they
cover everything. Let us check this with arithmetic for one need, the attestation subnets.

Each node subscribes to 2 of 64 subnets, so a random peer serves a given subnet with probability 2/64 = 1/32 (we
ignore nodes that subscribe to all subnets; they are a minority). With 100 random peers, the number of peers on a
given subnet is binomial with mean 100/32 ≈ 3.1. The chance that *no* peer serves the subnet is:

```text
P(no peer on subnet s) = (31/32)^100 = e^(100 × ln 0.96875)
                       = e^(-3.17) ≈ 0.042
expected uncovered subnets = 64 × 0.042 ≈ 2.7
```

So in a typical moment, about 3 of the 64 subnets have no peer at all. An epoch lasts 6.4 minutes, so there are 225
epochs per day. If the validator's duty subnet is uncovered with probability 4.2 % and nothing is done about it, its
vote has no direct path to the subnet in about 9 epochs per day. Gossipsub also wants at least `D_low` = 6 mesh peers
on each subscribed topic (Chapter 19). With a mean of 3.1, the chance of 6 or more peers on a given subnet is only
about 10 % (Poisson approximation).

The column subnets give the same picture. A plain full node custodies 4 of 128 columns, again a density of 1/32.
Chapter 23 quotes the experiment in `experiments/erasure-coding`: with 100 random peers that each custody 4 columns,
all 128 columns are within reach only 0.3 % of the time; 298 random peers are needed for 99 %.

And the first need is broken too. The discovery network is shared with execution-layer nodes and with test networks
(section 18.2). A random record may belong to a node that is not a beacon node at all.

Random peering fails because the right peers are rare: 1 in 32 for a given subnet or column, less for a
sync-committee subnet. The repair has three parts, and they give this chapter its order:

- **The record must say what a node does.** The ENR carries the fork (section 18.4), the subnets (section 18.5) and
  the custody (section 18.6).
- **Discovery must find records with the right fields** before the node dials (sections 18.2 and 18.5).
- **A peer manager must keep the right mix** inside a fixed number of slots, and drop the rest (section 18.7).

Table 18.1 summarises the needs of the home node.

Table 18.1 - What the home node (one validator, Fulu) needs from its peers

| Need | How many subnets or columns | How long | Found through |
|---|---|---|---|
| same chain and fork | - | always | `eth2` and `nfd` ENR entries; `Status` |
| backbone attestation subnets | 2 of 64 | about 27 hours, then rotate | `attnets` entry, or computed from the node ID |
| duty attestation subnet | 1 of 64 per epoch | one slot (publish via fanout) | `attnets`; known one epoch ahead |
| aggregation | same subnet | one slot | `attnets` |
| sync committee | 1 or more of 4 | 256 epochs (about 27 hours) | `syncnets` entry |
| custody and sampling columns | 8 of 128 | always (count never falls) | `cgc` entry plus node ID |
| all columns, as proposer | 128 of 128 | the proposal slot | `cgc` entry plus node ID |
| independence from Mallory | - | always | random lookups, outbound share, IP diversity |

## 18.2 discv5 on the consensus layer

### 18.2.1 discv5 in five lines

Chapter 8 explains the Node Discovery Protocol v5 (discv5) in full. For this chapter, five facts are enough:

1. discv5 runs over UDP on its own port, separate from libp2p, with packets of at most 1,280 bytes.
2. Every node has a secp256k1 key; its **node ID** is the Keccak-256 hash of the public key, and nodes sit in a
   Kademlia table of 256 buckets with 16 entries each, ordered by XOR distance (Chapter 4).
3. Two nodes first run a small handshake (`WHOAREYOU`, then a handshake packet with an ephemeral key) and then
   encrypt every message with AES-GCM session keys.
4. `FINDNODE` asks a peer for the records in its buckets at given log-distances; `NODES` returns up to 16 ENRs,
   split over several packets, because 16 records of up to 300 bytes are 4,800 bytes.
5. What travels is always an **ENR**: a signed, sequence-numbered list of key/value pairs of at most 300 bytes
   (EIP-778). A node learns new peers only as ENRs.

The consensus specification fixes the version: discv5 "(Protocol version v5.1) is used for peer discovery". It adds
one integration rule. The client SHOULD wrap discv5 in an adaptor that implements libp2p's "service discovery" and
"peer routing" interfaces. The input is a peer ID or a capability; the output is a list of multiaddresses
"converted from the ENR records returned by the discv5 backend". So inside the client, discv5 is a separate engine
that produces dial candidates, and libp2p dials them.

The same secp256k1 key signs the ENR, derives the discv5 node ID and derives the libp2p peer ID (Chapter 17,
section 17.3). A node that learns an ENR can therefore compute the peer ID it will see in the Noise or TLS
handshake, and the handshake proves that the peer at that address owns the record.

### 18.2.2 The choice of discovery protocol

When the beacon chain chose libp2p in 2019 (Chapter 17), the obvious discovery protocol was the one that came with
libp2p: the libp2p Kademlia DHT. Ethereum did not take it.

> **Design decision: discv5 instead of the libp2p Kademlia DHT**
>
> - **The question.** Which protocol should beacon nodes use to find each other? Decided in 2019, before the unified
>   networking specification was merged (consensus-specs PR #1328, 5 August 2019).
> - **The options.** (a) The libp2p Kademlia DHT, already present in the libp2p libraries. (b) discv4, the execution
>   layer's protocol of 2015. (c) discv5 with ENRs, in one discovery network shared with the execution layer. (d)
>   discv5, but a separate network for consensus nodes only.
> - **The choice and the reason.** (c). The phase0 rationale says that discv5 is "meant for peer and service
>   discovery only" and supports "self-certified, flexible peer records (ENRs) and topic-based advertisement", while
>   the libp2p DHT is "a fully-fledged DHT protocol/implementations with content routing and storage capabilities,
>   both of which are irrelevant in this context". Sharing the network gives "the additive effect on network size
>   that enhances resilience and resistance against certain attacks, to which smaller networks are more vulnerable".
>   The record format mattered as well. A libp2p peer record would be a multiaddress, and a client developer pointed
>   out in 2020 that a multiaddress carries only a hash of the key, while the discv5 handshake needs the public key
>   itself. The discv5 author described the ENR as "a metadata container format ... all info you could ever need to
>   make a connectivity decision".
> - **If we had chosen differently.** With (a), every beacon node would also store and serve provider records and
>   values for others (Chapter 4, section 4.7), and capability data such as subnets would need a separate mechanism,
>   because a multiaddress has no place for it. In its favour, (a) would have saved each client team a second
>   protocol implementation, and libp2p's content routing (announcing that a peer provides a key) is in principle a
>   way to look up peers by capability. With (b), records would have been unsigned address tuples, every packet would
>   carry a signature, and there would be no extension mechanism (Chapter 8). With (d), the network would be smaller
>   and easier to eclipse, but searches would be faster: in 2020 a client developer warned that a shared table "could
>   significantly slow down the search for peers within specific attestation subnets" (issue #1770), and another
>   answered that filtering "goes against the goal to have one global dht".
> - **Status.** Mainnet since genesis (1 December 2020), upgraded from discv5.0 to v5.1 before genesis (October
>   2020). The execution layer was still migrating from discv4 to discv5 in 2026 (Chapter 8).

The price of option (c) is visible in every lookup. A consensus node's table contains execution-layer nodes, testnet
nodes and nodes of other networks that use discv5. ProbeLab's crawler counted 8,115 consensus-layer nodes and 9,546
execution-layer nodes on 17 November 2026. Not every execution node runs discv5 yet, so the share of useless records
in a consensus node's lookups is not known exactly, but it is large. Each record must be checked before dialling.
That check is the `eth2` entry (section 18.4).

> **History.** The move from discv5.0 to v5.1 happened on a live testnet. v5.1 changed the packet format and was
> "incompatible with 5.0", in the words of its author. In October 2020 the Medalla testnet migrated with the help of
> a bridge bootnode that ran two tables, one per protocol version, and copied every new entry from one to the other.
> One client delayed its switch briefly because the testnet was not finalising. About six weeks later, on 1 December
> 2020, mainnet started with the specification requiring v5.1. (The sources contain no direct statement about the
> versions that nodes ran at genesis; "v5.1 only" is inferred from the Medalla migration.)

## 18.3 The consensus ENR, field by field

### 18.3.1 A real record

The best way to learn the record is to decode one. The experiment `experiments/wire-formats` takes the 18 consensus
bootnode records of mainnet from the `eth-clients/mainnet` repository, decodes them and verifies their signatures.
Here is its real output for one bootnode run by the Lighthouse team:

```text
== Detail: Lighthouse team: 172.105.173.25 | linode-au-sydney
  text: enr:-Le4QPUXJS2BTORXxyx2Ia-9ae4YqA_JWX3ssj4E_J-3z1A-HmFGrU8B... (251 chars)
  RLP size 185 B (limit 300 B, 115 B spare)   seq = 2
  signature: f517252d814ce457... (64 B)   valid: True
  eth2        22 B  ENRForkID(fork_digest=b5303f2a, next_fork_version=01000000, next_fork_epoch=74240)
  id           6 B  "v4"
  ip           8 B  172.105.173.25
  ip6         21 B  2400:8907::f03c:92ff:fe6b:a13
  secp256k1   44 B  031c00f624a61ebf1f3d5b409c149162b2475c133907fd676ff625b8daa2caefd3 (compressed, 33 B)
  udp          7 B  9000
  udp6         8 B  9090
  node ID = keccak256(uncompressed pubkey) = 97209eae44c2d45dce2f9d949f33105891c0694a7d1f5f1783c43adce3a3f82e
```

The byte counts include the RLP overhead of key and value. For example, `eth2` costs 1 + 4 bytes for the key and
1 + 16 bytes for the value, 22 bytes in all. Add them up: a 66-byte signature (64 bytes plus 2 bytes of RLP
prefix), 1 byte of sequence number, then 22 + 6 + 8 + 21 + 44 + 7 + 8 = 116 bytes of pairs, and a 2-byte list
header: 66 + 1 + 116 + 2 = 185 bytes. The key and the signature alone take 110 of the 185 bytes.

The record has no `tcp` and no `quic` entry. This bootnode serves discovery only; it accepts no libp2p connections.
Its `eth2` entry also looks strange: the fork digest `b5303f2a` is the digest of phase0, and the next fork is Altair
at epoch 74240 (October 2021). The record was signed before Altair and never updated. We come back to this in
section 18.8.

### 18.3.2 Every consensus key

The phase0 specification requires only one entry: "The compressed secp256k1 publickey, 33 bytes". Everything else is
MAY or is added by later forks. Table 18.2 lists all keys that a consensus node uses in November 2026.

Table 18.2 - ENR keys of a consensus node (consensus-specs at commit `2ea9d96`, November 2026)

| Key | Value | Size in record (with RLP) | Since | Rule |
|---|---|---|---|---|
| `id`, `secp256k1` | identity scheme "v4"; compressed public key | 6 B; 44 B | phase0 (EIP-778) | MUST |
| `ip`, `ip6` | IPv4 / IPv6 address | 8 B; 21 B | phase0 | MAY |
| `udp`, `udp6` | discv5 port | 7-8 B | phase0 | MAY |
| `tcp`, `tcp6` | libp2p TCP port | 7-8 B | phase0 | MAY |
| `quic`, `quic6` | libp2p QUIC port | 8-9 B | PR #3644, merged 2024-12-02 | MAY |
| `eth2` | SSZ `ENRForkID`: `fork_digest` (4 B), `next_fork_version` (4 B), `next_fork_epoch` (8 B) | 22 B | phase0 | MUST |
| `attnets` | SSZ `Bitvector[64]`, attestation subnets | 17 B | phase0 | MUST if any bit is set |
| `syncnets` | SSZ `Bitvector[4]`, sync-committee subnets | 10 B | Altair (October 2021) | set while a validator is a member |
| `cgc` | custody group count, big-endian integer without leading zeros | 5-6 B | Fulu (December 2025) | MUST once `FULU_FORK_EPOCH` is set |
| `nfd` | `ForkDigest` of the next scheduled fork; zeros if none | 9 B | Fulu (PR #4354, merged 2025-06-11) | MUST once `FULU_FORK_EPOCH` is set |

The `quic` port is the libp2p QUIC listener, a UDP port that is different from the discv5 `udp` port. Since July 2026
QUIC is the primary transport, and a client SHOULD prefer a peer's QUIC address when the record has both (Chapter
17). A node with TCP 9000, discv5 on UDP 9000 and QUIC on UDP 9001 advertises `tcp` = 9000, `udp` = 9000 and
`quic` = 9001.

### 18.3.3 A full Fulu record, and the 300-byte budget

The experiment also builds a synthetic record: the Lighthouse bootnode above with every consensus field that a
mainnet Fulu node carries in November 2026. It was built before the Glamsterdam epoch was set, so its next-fork fields
show that no fork is planned (section 18.4.3 gives today's values).

```text
== Synthetic record: Lighthouse bootnode + eth2/attnets/syncnets/cgc/nfd/quic of a Fulu node: 234 B
  attnets     17 B  0x0000000000000600 -> subscribed subnets [49, 50]
  cgc          5 B  4
  eth2        22 B  ENRForkID(fork_digest=8c9f62fe, next_fork_version=06000000, next_fork_epoch=FAR_FUTURE)
  id           6 B  "v4"
  ip           8 B  172.105.173.25
  ip6         21 B  2400:8907::f03c:92ff:fe6b:a13
  nfd          9 B  next fork digest 00000000
  quic         8 B  9001
  secp256k1   44 B  031c00f624a61ebf1f3d5b409c149162b2475c133907fd676ff625b8daa2caefd3 (compressed, 33 B)
  syncnets    10 B  0x00 -> subscribed subnets none
  udp          7 B  9000
  udp6         8 B  9090
```

> **Example.** How do 8 bytes `00 00 00 00 00 00 06 00` mean "subnets 49 and 50"? An SSZ bitvector stores bit *i* in
> byte *i* div 8, at bit position *i* mod 8, counting from the least significant bit. Only byte 6 is non-zero. Its
> value 0x06 is binary 0000 0110, so bits 1 and 2 are set. Subnet = 6 × 8 + 1 = 49 and 6 × 8 + 2 = 50. Two adjacent
> subnets are what the backbone rule of Chapter 21 produces: `p` and `p + 1`.

The new fields add 17 + 10 + 5 + 9 + 8 = 49 bytes, so the full record is 185 + 49 = 234 bytes, 66 bytes below the
limit. The limit is tight enough to shape the protocol. A client developer explained in 2024 that the PeerDAS field
names were shortened "for the ENR ... because there is a max size limit of 300 bytes", and the custody field is a
count, not a list of columns (section 18.6). A 128-bit list of columns would cost 21 bytes instead of 5.

Note what the record does *not* contain: no client name, no version, no list of supported protocols. A node learns
those after connecting, through libp2p identify (Chapter 17) and `Status` (Chapter 22).

### 18.3.4 Records change: sequence numbers and `MetaData`

The subnet and custody fields change over time. The backbone subnets rotate about once a day, a validator joins a
sync committee, a node raises its custody. Each change means a new record: the node increments the sequence number
`seq`, signs again, and peers that see a higher `seq` replace the old copy. In discv5, a `PING` carries the sender's
`enr-seq`, so a peer can notice a newer record and fetch it with `FINDNODE` at distance 0.

But a node that is already *connected* should not depend on discovery to learn that its peer changed subnets. For
this the consensus layer duplicates the same fields in a small req/resp object, `MetaData`. Its Fulu version is:

```text
(
  seq_number: Uint64
  attnets: Attnets
  syncnets: Syncnets
  custody_group_count: Uint64 # cgc
)
```

`seq_number` here is independent of the ENR's `seq`. A node sends `Ping` with its current `MetaData.seq_number`;
when a peer sees a higher number, it asks `GetMetaData` and gets the new fields. The phase0 rule ties the two copies
together: if `MetaData.attnets` has any non-zero bit, "the ENR MUST include the `attnets` entry with the same value".

> **Design decision: `Ping` and `MetaData` for live peer information, instead of the ENR or `Status`**
>
> - **The question.** How does a connected peer learn that the other side changed its subnets? Decided in March 2020
>   (issue #1637, PR #1673).
> - **The options.** (a) Repeat the `Status` handshake periodically (one client did this twice per epoch). (b) Put
>   the subnets into `Status`. (c) Re-read the peer's ENR from discovery. (d) A light `Ping` that carries a sequence
>   number, plus `GetMetaData` when the number changes.
> - **The choice and the reason.** (d). A specification author argued that "there might be other items in the future
>   that we want to exchange on a regular interval. A general ping with a light payload seems reasonable." The discv5
>   author explained why the ENR is the wrong channel: "For real-time in-protocol information exchange ENR is not
>   ideal ... If we are connected to a peer, we already have an authenticated session." TCP keepalives were judged
>   "not reliable" as a liveness signal.
> - **If we had chosen differently.** With (a) or (b), `Status`, a sync message (Chapter 22), would have carried
>   unrelated data and grown with every new subnet type: `syncnets` in 2021 and the custody count in 2025 would each
>   have changed the handshake. With (c), a connected node would depend on a separate UDP protocol, with records that
>   can lag by minutes, to learn facts that the peer could tell it directly. The cost of (d): the same facts live in
>   two places with two sequence numbers, and the specification must keep them equal.
> - **Status.** Mainnet since genesis (`MetaData` v1), v2 in Altair (adds `syncnets`), v3 in Fulu (adds
>   `custody_group_count`). The specification of Izar, the post-quantum fork, defines `MetaData` v4 without
>   `syncnets` (Section 18.5.4); mainnet still uses v3.

## 18.4 Staying on the right chain: the fork digest

### 18.4.1 The problem

Many networks share one discovery DHT: mainnet, the test networks, the execution layer. And mainnet itself splits at
every fork. One epoch before a fork, all nodes speak the old protocol; one epoch after it, the nodes that upgraded
speak the new one and the others are on a dead branch. A node must tell these groups apart, and it should do so
before it dials, because a full libp2p connection costs between two and six round trips (Chapter 17) and then
the `Status` exchange shows the mismatch, the node says `Goodbye` with reason 2 ("irrelevant network") and all
that work is lost.

So the record needs a short value that says "which chain and which fork", and the same value should separate the
gossip topics, so that nodes on different forks never mix messages.

### 18.4.2 The fork digest

The **fork digest** is that value: 4 bytes computed from the current fork version and the chain's genesis. Before
Fulu it was:

```python
# phase0/beacon-chain.md
def compute_fork_digest(current_version, genesis_validators_root):
    return compute_fork_data_root(
        current_version, genesis_validators_root)[:4]
# compute_fork_data_root(v, r) = hash_tree_root(ForkData(v, r))
```

`genesis_validators_root` is the root of the validator list at genesis. It separates chains: two networks that both
call their third fork `02000000` still get different digests. The rationale explains why both inputs are needed:
the root gives "ease of domain separation between chains", and only "contentious forks using the same genesis"
need extra care ("flip a high order bit in all future versions of one of the chains").

The digest appears in three places: in the `eth2` entry of the ENR, in every gossip topic name
(`/eth2/<fork_digest>/beacon_block/ssz_snappy`), and in `Status`. From Altair on, req/resp responses also carry it as
4 "context bytes" (Chapter 22).

Fulu changed the rule. Blob-parameter-only (BPO) forks (EIP-7892, Chapter 23) raise the blob limit without a new fork
version. Nodes with different blob limits must still separate cleanly, so the digest now also depends on the blob
schedule entry that is active at the epoch:

```python
# fulu/beacon-chain.md (abridged)
def compute_fork_digest(genesis_validators_root, epoch):
    fork_version = compute_fork_version(epoch)
    base_digest = compute_fork_data_root(
        fork_version, genesis_validators_root)
    blob_parameters = get_blob_parameters(epoch)
    mask = sha256(
        uint_to_bytes(Uint64(blob_parameters.epoch))
        + uint_to_bytes(Uint64(blob_parameters.max_blobs_per_block)))
    return xor(base_digest, mask)[:4]
```

> **Try it.** `experiments/wire-formats/identifiers.py` computes every mainnet digest and checks it against the 26 Fulu
> test vectors of the specification and against digests seen on mainnet. Real output, abridged (the column of
> topic names and the end of the long root are cut; the full text is in `results/identifiers.txt`):
>
> ```text
> == 3. Consensus-layer fork digests, mainnet
>   genesis_validators_root = 4b363db94e286120d76eb905340fdd4e54bf...
>   fork                   epoch version   digest    observed
>   phase0                     0 00000000  b5303f2a  -
>   altair                 74240 01000000  afcaaba0  -
>   bellatrix             144896 02000000  4a26c58b  -
>   capella               194048 03000000  bba4da96  -
>   deneb                 269568 04000000  6a95a1a9  -
>   electra               364032 05000000  ad532ceb  ad532ceb
>   fulu                  411392 06000000  cc2c5cdb  cc2c5cdb
>   BPO 1 (15 blobs)      412672 06000000  cb0d1acc  cb0d1acc
>   BPO 2 (21 blobs)      419072 06000000  8c9f62fe  -
>
>   fork_data_root(06000000, gvr) = 82fae541f8a3db43...
>                                   (unmasked prefix 82fae541)
>   Fulu (Electra blob params)  mask = sha256(le64(364032) || le64( 9))
>                                    = 4ed6b99a..  -> cc2c5cdb
>   BPO 1                       mask = sha256(le64(412672) || le64(15))
>                                    = 49f7ff8d..  -> cb0d1acc
>   BPO 2                       mask = sha256(le64(419072) || le64(21))
>                                    = 0e6587bf..  -> 8c9f62fe
> ```

Check one byte by hand. The unmasked Fulu root starts with `82`, the Fulu mask with `4e`: 0x82 XOR 0x4E = 0xCC, the
first byte of `cc2c5cdb`. Note the trap in the Fulu line. The mask applies at the Fulu fork itself, with the Electra
blob parameters (epoch 364032, 9 blobs) that were still active. A digest computed without the mask, `82fae541`,
appeared in a Discord summary in December 2025; the real Fulu digest is `cc2c5cdb`, as the "observed" column and a
Prysm log of the fork day (`/eth2/cc2c5cdb/data_column_sidecar_82/ssz_snappy`) confirm. The digest changed three
times within five weeks: Fulu on 3 December 2025, BPO 1 on 9 December 2025, BPO 2 on 7 January 2026. Each time, every gossip
topic got a new name.

> **Common mistake.** "The fork digest changes only when the fork version changes." Since Fulu this is false. A new
> client author learned it on 25 December 2025: the new node computed the digest without the blob mask and dropped
> every mainnet peer. The author asked: "Is this covered in a test vector that I must have missed?" It is: the Fulu test vectors
> include the mask, which is why the experiment above checks against them.

### 18.4.3 `ENRForkID`: the present and the next fork

A digest says where a node is *now*. To keep a connection across the next fork, both peers must also plan the *same*
next fork. The `eth2` entry therefore carries three fields:

```text
ENRForkID (SSZ, 16 bytes)
  fork_digest        ForkDigest  4 B  compute_fork_digest(
                                        genesis_validators_root,
                                        current_epoch)
  next_fork_version  Version     4 B  version at next_fork_epoch
                                      (current version if none planned)
  next_fork_epoch    Epoch       8 B  next planned fork (regular or BPO);
                                      FAR_FUTURE_EPOCH = 2^64 - 1 if none
```

`current_epoch` is the wall-clock epoch, "not necessarily the epoch to which the node is sync[ed]". The specification
gives two rules for dialling: clients SHOULD connect to peers whose three fields all match, and MAY connect to peers
with the same `fork_digest` but a different next fork. The second kind of peer is useful today and becomes useless
"starting at the earlier `next_fork_epoch`", unless one side updates.

> **Example.** The home node on 23 December 2026, with a release that knows the Glamsterdam date. Its wall-clock epoch
> is after BPO 2, so `fork_digest` = `8c9f62fe`. The next fork is Gloas, the consensus half of Glamsterdam:
> `GLOAS_FORK_VERSION` = `0x07000000` and `GLOAS_FORK_EPOCH` = 505,600 (26 January 2027, 14:40:23 UTC). So
> `next_fork_version` = `07000000` and `next_fork_epoch` = 505600. `nfd` is the digest after the fork. The blob
> parameters do not change there, so our own computation with the function of section 18.4.2 gives `ce2153ed`. A node
> that still shows `next_fork_epoch` = `FAR_FUTURE_EPOCH` and `nfd` = `00000000` has not upgraded.

BPO forks break the `next_fork_version` field. At a BPO fork the version does not change, so before BPO 2 an upgraded
node advertised `next_fork_version` = `06000000` and `next_fork_epoch` = 419072, the same version it already had. The
Fulu text notes that "it is possible for `next_fork_version` to equal the current fork version even when a future
fork is planned". Two nodes could agree on all three fields and still disagree about the blob limit of the next BPO
fork, and then split at the boundary without warning.

The `nfd` entry closes that gap: it carries the digest of the next scheduled fork, regular or BPO, and since the
digest includes the blob parameters, a different blob schedule gives a different `nfd`. The rule is careful about
timing: "If there is a mismatch, the node MUST NOT disconnect before the fork boundary, but it MAY disconnect at/after
the fork boundary." A node with a wrong schedule is still a good peer until the boundary, and the operator can
see the problem in advance. Nodes that do not know `nfd` ignore it; for them, the `next_fork_epoch` comparison
still detects most divergences.

> **Design decision: the fork digest in the record and in every topic (and the next digest since Fulu)**
>
> - **The question.** How do nodes avoid peers of other chains and other forks, and how do they keep gossip of two
>   forks apart? Decided in 2019-2020 (ENR `eth2` entry proposed on 2019-12-17; fork digest in topics through PR
>   #1652, March 2020); extended for BPO forks in 2025 (PR #4354).
> - **The options.** (a) The fork version only. (b) An EIP-2124-style fork ID, a checksum over the fork history, as
>   the execution layer uses (suggested by the discv5 author in December 2019; Chapter 8). (c) A chain ID or the
>   deposit contract address. (d) A digest of version and genesis root, placed in the ENR, in every topic name and in
>   `Status`. For BPO forks: full forks with a new version each time, or a digest tweaked by the blob parameters.
> - **The choice and the reason.** (d), with the blob-parameter tweak and `nfd` for BPO forks. A client developer
>   argued in February 2020 that broadcast messages become incompatible at forks and "it would be nice to be able to
>   subscribe to a specific eth2 network without having to listen to all of them". PR #1624 added that gossip peers
>   "are separate from the ETH2 RPC protocol, and thus cannot rely on the application-level `Status` negotiation", so
>   the topic itself must carry the network. The specification calls 4 bytes enough "for practical separation".
> - **If we had chosen differently.** With (a), every network that reuses version `00000000` (every testnet does)
>   would share topics with mainnet; filtering would need a second field. With (b), the record would identify the
>   history but the topic names would need a separate identifier. (c) would not change at forks. For BPO forks, a new
>   version each time would have made every blob increase a full fork, with new signature domains and client
>   releases. The cost of (d): before genesis no digest exists, and the Fulu mask surprised at least one implementer.
>   A 4-byte digest also gives a 1 in 2^32 chance that two unrelated networks collide, which is acceptable for
>   separation but not for security.
> - **Status.** Mainnet since genesis (`eth2`, topic digests). Blob-parameter mask and `nfd`: mainnet since Fulu
>   (3 December 2025), used at BPO 1 and BPO 2.

> **History.** The digest needs `genesis_validators_root`, which does not exist before genesis. A client developer
> noticed the consequence in March 2020: after genesis "we'll have to modify our ENR and basically resubscribe to all
> gossip topics ... seems really brutal" (issue #1700). The fix was to wait. On mainnet the genesis root was known
> `GENESIS_DELAY` = 7 days before genesis, enough time to form ENRs and meshes. Bootnodes, which must exist earlier,
> were allowed a placeholder digest computed from an all-zero root:
> `compute_fork_digest(b'\x00'*32, GENESIS_EPOCH)`. The specification says that "after genesis values are known, the
> bootnodes SHOULD update ENRs". Section 18.8 shows that some never did.

## 18.5 Finding peers on a subnet

### 18.5.1 Search by filter

discv5 has no query "give me nodes on subnet 17". It only answers "give me the records in your buckets at these
distances". So consensus clients search the way the phase0 rationale prescribes: "In Phase 0, peers for attestation
subnets will be found using the `attnets` entry in the ENR." In practice this means a **random walk with a filter**:
the node runs lookups towards random targets, every record that comes back passes through a predicate, and only
records that pass become dial candidates. A client developer summarised it in January 2024: subnet peers are found
by a random walk over the `attnets` field, because topic advertisement was never implemented.

A predicate for "useful peer for attestation subnet 17" might look like this (illustrative Python; the specification
defines the fields, not the code):

```python
def useful_for_subnet(enr, subnet_id, local_fork_id, local_nfd):
    fork_id = ENRForkID.decode(enr.get("eth2"))          # 16-byte SSZ value
    if fork_id is None or fork_id.fork_digest != local_fork_id.fork_digest:
        return False                                     # other chain or fork
    if enr.get("quic") is None and enr.get("tcp") is None:
        return False                                     # discovery-only node
    attnets = Bitvector64.decode(enr.get("attnets", bytes(8)))
    return attnets[subnet_id]                            # bit set: subscribed
```

A client would add more conditions: the peer is not already connected, not banned, not in an IP range that already
supplies too many peers, and a preference for a matching `next_fork_epoch` and `nfd`. After it connects, the node
confirms with `GetMetaData`, because the record may be stale.

How long does such a search take? With the backbone rule, 1 in 32 consensus records has a given subnet bit set, and
some records in each lookup belong to execution-layer or other nodes. A lookup sends about 18 to 21 `FINDNODE`
messages (Chapter 4, section 4.5.3), and each answer carries up to 16 records, many of them duplicates. As a rough
estimate, if one lookup yields about 100 distinct records and half of them are consensus nodes, it gives
100 × 0.5 / 32 ≈ 1.6 candidates for a given subnet. A few lookups are usually enough for a few candidates. The sparse cases are the problem: sync-committee subnets (below) and, before 2023, attestation subnets
whose backbone depended on how many validators each node claimed to have.

### 18.5.2 Since 2023: the backbone can be computed

Chapter 21 showed the backbone rule of consensus-specs PR #3312 (May 2023): every node subscribes to
`SUBNETS_PER_NODE` = 2 subnets computed by `compute_subscribed_subnets(node_id, epoch)`. This changes discovery in a
useful way. A node that sees any ENR can compute the peer's backbone subnets from the node ID alone, without trusting
the `attnets` field, and can later check that the peer really subscribes to them. The pull request listed this among
its benefits: "new nodes connecting can be assessed for subnet subscription before establishing a full connection".
The `attnets` field stays because nodes with validators that aggregate, and nodes that subscribe to all subnets, have
more bits set than the rule predicts.

The rule did not make the search cheaper per subnet. It made the backbone thinner but even:

```text
before (2023 crawl, 4,200 nodes):  about 500 nodes per subnet,
                                   45 % of nodes on no subnet
after  (2 per node, 8,115 nodes):  8,115 × 2 / 64 ≈ 254 nodes per subnet
```

An even backbone means that a node can no longer reach "full subnet coverage" by connecting to a few nodes with many
subnets. A client developer computed the minimum on the pull request:

```text
D_low peers in every subnet, to publish anywhere:   64 × 6 / 2  = 192
D_high peers in each of the node's 2 subnets:        2 × 12 / 2 =  12
                                                                  ---
minimum peer count for a validator                               204
subscribe to all 64 subnets with D_high each:       64 × 12 / 2 = 384
```

The division by 2 is there because each peer serves 2 subnets. The client defaults quoted in section 18.1 stop at
200, so a typical node is not always ready to publish on every subnet. Instead, clients use the lookahead.

### 18.5.3 Searching ahead of a duty

The validator learns its committee one epoch (6.4 minutes) in advance (Chapter 21). That is the time window for
discovery. A typical client flow for the home node's vote in slot N:

```mermaid
flowchart TD
    subgraph e1["t = N - 1 epoch"]
        direction LR
        E1["duty known:<br/>committee 12 -> subnet s"]
        E1 --> E2["count connected peers<br/>with bit s in attnets<br/>(MetaData)"]
        E2 --> E3["below the client's<br/>minimum? start a<br/>filtered search"]
    end
    subgraph e2["t = N - few slots"]
        direction LR
        F1["dial candidates,<br/>Status, GetMetaData"] --> F2["keep them as<br/>fanout peers"]
    end
    subgraph e3["t = slot N, 4 s"]
        P["publish SingleAttestation<br/>on beacon_attestation_s"]:::shown
    end
    subgraph e4["after slot N"]
        A["extra peers become<br/>candidates for pruning<br/>(18.7)"]
    end
    e1 --> e2 --> e3 --> e4
    classDef shown stroke-width:4px
```

Each frame is one moment, named in its title; read the frames from the top down. The vote itself has the thick
border.

The aggregator, if selected, subscribes to the subnet for its slot and needs mesh peers there. The sync-committee
member does the same over a much longer period.

> **Example.** In September 2025, after a discussion on an All Core Devs call, a developer from outside the Prysm
> team walked through Prysm's code for this step in the consensus developers' channel. The default minimum of peers per subnet before publishing was 6
> (`MinPeersPerSubnet`). But a `min()` in the check made the threshold "unconditionally `1`". A Prysm developer
> answered: "That min() is definitely a bug." The lesson for implementers: the subnet search is ordinary code that
> nobody tests across clients, and a wrong threshold silently turns "make sure there are 6 paths" into "make sure
> there is one".

The same discussion produced a different design idea. A developer noted that with about 13,000 peers visible in the
consensus discovery network, "300 bytes per ENR + 64 bytes NodeID + some other metadata", a node can hold "the full
view of the network in less than ~7MiB" (13,000 × 364 bytes ≈ 4.7 MB before the other metadata). Crawlers already walk
the whole discv5 network in less than a minute (FastEthereumCrawler, 2024). With the full view, a node can compute
every peer's backbone and custody columns locally and dial exactly the peers it needs when a duty approaches, instead
of searching at random. As of November 2026 this is an **idea** discussed by developers, not a specified mechanism.

### 18.5.4 Sync-committee subnets: the sparse case

The sync committee has 512 members and 4 subnets, so 128 members per subnet. Assignments are known
`EPOCHS_PER_SYNC_COMMITTEE_PERIOD` = 256 epochs (about 27.3 hours) in advance. The Altair validator guide tells each
member to set the right bit in `syncnets` "as soon as they have joined the subnet", and to unset it once the node "no
longer has any validators in the subcommittee". So at most 128 validators per subnet advertise a bit, and they sit on
fewer nodes than that, because large operators run many validators per node. Compare with the attestation backbone of
about 254 nodes per subnet that everybody serves: a sync-committee subnet may have only a few dozen advertising nodes
among more than 8,000. A random walk finds them slowly, which is why members start searching long before their period
begins. The guide even foresaw the bootstrap problem at the Altair fork: "Some early sync committee rewards may be
missed while the initial subnets form."

**What Izar changes.** Izar is the post-quantum fork after Hegotá. Its main feature, PQ Orbit (Section 31.6), was
scheduled on 22 December 2026; no date is fixed. Two parts of this chapter change.

- **Sync committees are removed.** After `IZAR_FORK_EPOCH` nodes no longer put `syncnets` into their ENR.
  `MetaData` loses the field too, and a new request `GetMetaData` v4 (`/eth2/beacon_chain/req/metadata/4/`) returns
  the shorter object.
- **There is one attestation subnet.** `ATTESTATION_SUBNET_COUNT_IZAR` = 1 and every node subscribes to
  `beacon_attestation_0`. Every peer serves it, so the search for attestation subnet peers disappears. `attnets`
  keeps its 64 bits, and a node sets bit 0 only.

The search for column peers stays. On mainnet, `syncnets`, 64 attestation subnets and `MetaData` v3 stay as
described above.

### 18.5.5 Why not search by topic?

The phase0 text itself calls the `attnets` approach temporary: "we aim to use the more appropriate discv5 topics for
this and other similar tasks in the future. ENRs should ultimately not be used for this purpose. They are best suited
to store identity, location, and capability information, rather than more volatile advertisements." Six years later
the stopgap is still the mechanism. Chapter 46 (Sections 46.11 to 46.25) describes the topic discovery that was
specified in 2026, the revision proposed in December 2026, and what it would cost compared with ENR bitfields.

> **Design decision: advertise subnets in the ENR instead of using topic discovery**
>
> - **The question.** How does a node find peers that serve a particular subnet? Decided in December 2019 (PR #1534,
>   `attnets` bitfield, merged 2019-12-18) for phase0; extended by `syncnets` (Altair, 2021) and `cgc` (Fulu, 2025).
> - **The options.** (a) discv5 topic advertisement: nodes register "I serve topic X" at other nodes, and searchers
>   ask for registrations. (b) Bitfields in the ENR, found by a random walk with a filter. (c) A separate discovery
>   network per subnet. (d) Subscribe to all subnets and skip discovery (what clients did in early 2020). (e) Map
>   subnets to node-ID prefixes, so a Kademlia lookup towards the prefix finds the subnet (PR #3545, 2023).
> - **The choice and the reason.** (b), as a stopgap that became permanent. Topic advertisement did not work: its
>   author wrote in August 2020, "The algo in the spec doesn't really work, which is why we're not using it (in eth2)";
>   it was removed from the draft in 2023 as "not ready yet", and a Lighthouse developer called it "harder than you
>   might think". A 64-subnet bitfield fits into a record; the discv5 author had observed in 2019 that shard
>   participation "could be a bitmap because it fits into ENR". (d) failed on CPU: "the biggest bottleneck of this
>   'workaround' is having to verify signatures of all unaggregated atts", a client developer reported. (e) was closed
>   unmerged in August 2024: a specification author asked "does this make it much easier to grind node-id's", and
>   another noted that prefix searches would never meet the subscribe-all-subnets nodes.
> - **If we had chosen differently.** With working topics (a), a node could ask directly for subnet 17 instead of
>   filtering random records, and records would not need to change when subscriptions rotate. But topic registries
>   are themselves a target: the discv5 author's view is that "there is no general solution to the sybil problem",
>   and an attacker who fills the registrations for one topic controls whom searchers meet. With (c), each subnet
>   network would be small and "easier to isolate or eclipse". With (e), an attacker could grind node IDs into the
>   prefix of one subnet. The real costs of (b): every subscription change means a new signed record; records lag;
>   sparse properties (sync committees, light-client servers) are slow to find; and until 2023 the `attnets` bits
>   told everybody which nodes had validators (Chapter 24).
> - **Status.** ENR bitfields: mainnet since genesis (`attnets`), Altair (`syncnets`), Fulu (`cgc`). Topic discovery:
>   a new design (TopDisc, with `REGTOPIC`, `TOPICQUERY` and related messages) was merged into the discv5
>   specification on 15 June 2026; it is **specified**, not deployed by any consensus client as of November 2026.

The privacy cost deserves one more sentence. A node's backbone subnets are public and predictable. When the node also
publishes a vote on a third subnet, the vote stands out, and an observer who sees it first from that node can link the
validator to the node's IP address. Heimbach et al. located more than 15 % of validators this way in 2024. Chapter 24
explains the attack and the mitigations.

## 18.6 Finding the columns: custody advertisement

### 18.6.1 What the record must say

Chapter 23 explains why a node custodies some of the 128 columns of every block and how the custody is chosen. For
discovery, only three facts matter:

1. A node's custody groups are a public function of its node ID and its **custody group count**:
   `get_custody_groups(node_id, custody_group_count)` hashes `node_id`, `node_id + 1`, ... with SHA-256 and takes the
   first 8 bytes of each hash modulo 128 until it has enough distinct groups. On mainnet one group is one column.
2. The count depends on the attached stake: at least `CUSTODY_REQUIREMENT` = 4 for any node. A node with validators
   custodies one group per 32 ETH of attached effective balance (`BALANCE_PER_ADDITIONAL_CUSTODY_GROUP`), but never
   fewer than `VALIDATOR_CUSTODY_REQUIREMENT` = 8 and never more than 128: the count is
   min(max(balance / 32 ETH, 8), 128). A node with 4,096 ETH or more custodies everything and is a **supernode**.
3. Raising the count *extends* the list. The groups for count 8 are the groups for count 4 plus four more.

So a record needs only two things to tell the world which columns a node holds: the node ID, which every record
already has, and the count. The count goes into the `cgc` entry and into `MetaData`. The specification adds two
rules for peers: clients "MAY reject peers with a value less than `CUSTODY_REQUIREMENT`", and, under "Peer scoring",
"Due to the deterministic custody functions, a node knows exactly what a peer should be able to respond to. In the
event that a peer does not respond to samples of their custodied rows/columns, a node may downscore or disconnect".
This is a contrast with the attestation backbone, where down-scoring of nodes that ignore the rule was deferred to "a
subsequent hard fork" and never specified. Custody is checkable through req/resp; a subnet subscription is much
harder to check.

### 18.6.2 Covering columns with a hundred peers

The home node has one validator of 32 ETH, so its count is max(32 / 32, 8) = 8. It custodies and samples 8 columns,
and Fulu makes subnet sampling the only form of sampling: the node must receive its 8 columns on the 8
`data_column_sidecar_{subnet_id}` topics in every slot. That is the same need as for its attestation backbone, with
one difference: the density of peers per column depends on the peers' counts. A peer with count *c* holds a given
column with probability *c*/128.

```text
peer count c   P(peer holds column k)   expected holders among 100 such peers
     4          4/128 = 1/32                  3.1
     8          8/128 = 1/16                  6.3
   128          1                           100
```

With minimum-custody peers the numbers are exactly those of section 18.1: about 4 % of columns would have no holder
among 100 random peers. Chapter 23 quotes the exact result of the experiment: all 128 columns are within reach only
0.3 % of the time with 100 peers of count 4, and 82 % of the time with 100 peers of count 8.

Two moments need *every* column, not only the node's own 8:

- **When the node proposes.** The proposer computes all 128 column sidecars and publishes each on its own subnet. A
  column whose subnet has no peer does not leave the node. Distributed blob publishing helps: nodes that rebuild the
  columns from their execution-layer pool publish them too (Chapter 23). But the proposer's own path needs a peer on
  each of 128 subnets during its slot.
- **When the node syncs or backfills.** `DataColumnSidecarsByRange` requests go to peers that custody the requested
  columns (Chapter 22). Without a holder of column *k* among its peers, the node must find one first.

A client therefore selects peers by columns, not at random. The specification does not prescribe how; one natural
rule is to keep a counter of connected holders per column; when choosing
among dial candidates, compute each candidate's columns from its node ID and `cgc`, and prefer the candidate that
covers the columns with the fewest holders. A single supernode peer covers all 128 at once. The Fulu text expects
"many (hundreds) of supernodes on mainnet" and finds it "likely (though not necessary) for a node to be connected to
several of these by chance"; a 2026 study of distributed reconstruction estimated "2000+ such high-custody nodes".

> **Example.** The home node is connected to 100 peers: 60 plain nodes (count 4), 38 validator nodes (count 8) and 2
> supernodes (count 128). The two supernodes alone cover all 128 columns, so the node can sync and propose. For its
> own 8 sampling columns it wants mesh peers on each subnet; the expected number of holders of a given column is
> 60 × 4/128 + 38 × 8/128 + 2 = 1.9 + 2.4 + 2 = 6.3, close to the gossipsub target of 8 but with high variance. If a
> supernode disconnects, the expected count of holders drops to 5.3 and some columns may lose all non-supernode
> holders. So a sensible pruning rule treats "only holder of column *k*" as a reason to keep a peer (section 18.7).

### 18.6.3 The shape of the advertisement

> **Design decision: custody advertisement as a count in the record, never lowered**
>
> - **The question.** For Fulu (specified 2024-2025): given that custody is a public function of the node ID
>   (Chapter 23 explains that choice), what exactly does a node advertise, and may the value go down?
> - **The options.** (a) Advertise nothing; peers assume `CUSTODY_REQUIREMENT`. (b) A count in the ENR and in
>   `MetaData`. (c) A 128-bit list of columns, so that nodes choose their columns freely. (d) A count that follows the
>   attached stake both up and down.
> - **The choice and the reason.** (b), and the count never falls. The count costs 1 byte of value for every count
>   up to 127 (5 bytes in the record with its key) and 2 bytes for 128; a list would cost 16 bytes of value (21 in
>   the record), a large share of the 66 bytes left in a full record. The prefix property makes an unknown count
>   safe: a peer that has not seen the record can still rely on the first 4 groups. On the downward direction, the
>   Fulu validator guide says that increases are advertised at once, while decreases are not advertised: the node keeps
>   its highest count, also across restarts, and `Status` v2 gained `earliest_available_slot` so that a node whose
>   count rose recently can say from which slot it holds the new columns. Client developers had warned of a "downscoring
>   spree" against nodes that raised their count and could not yet serve old data.
> - **If we had chosen differently.** With (a), validators' extra custody would be invisible, and a node would need
>   extra round trips to find holders. With (c), nothing would check that a node's columns are not chosen
>   strategically, and an attacker could claim exactly the columns it wants to withhold from a victim; the record would
>   also be 16 bytes larger. With (d), a node could move its custody away from columns it once advertised, and peers
>   would downscore it for columns it no longer holds; a node could also lower its count quickly to shed load, then
>   raise it again. The cost of (b): a node that once had many validators keeps a high custody (and its bandwidth) after
>   they leave, and node IDs can be ground to target particular columns, as with subnets.
> - **Status.** Mainnet since Fulu (3 December 2025).

## 18.7 Peer management: keeping the right hundred

### 18.7.1 The job

Discovery fills a list of candidates. The **peer manager** is the part of the client that decides which candidates to
dial, which inbound connections to accept, and which peers to drop. It works against a **peer target**: the number
of connections the client tries to hold, usually with some headroom above it before it starts pruning. The
specification sets no target. A client developer described the range of defaults in 2024 as "anything between 25
peers to 200", and added that the need "varies depending on which subnets are required at the time and whether
they're suitably covered by existing peers". This book uses about 100.

A hundred slots must serve all the needs of Table 18.1 at once. Section 18.5 showed that 204 peers would be needed
to be ready for every attestation subnet, and section 18.6 that 100 random peers do not cover all columns. So the
peer manager must choose. Its decisions fall into four groups.

**Admission at connect time.** After the libp2p handshake the dialer sends `Status`. A peer whose fork digest
differs gets `Goodbye` with reason 2, "irrelevant network". A peer whose finalized checkpoint conflicts with the
local chain is also dropped; one client uses its private code 128, "failed to verify network", for this (Chapter 22
explains the checks). A peer with `cgc` below 4 may be rejected.

**Inbound versus outbound.** A node that accepts every inbound connection lets others choose its peers, and an
attacker who connects first can fill its slots. A client developer put it plainly in 2021: with almost all peers
inbound, "you'd be much more susceptible to an eclipse attack ... Having a minimum number of outbound peers ensures
that you chose at least some of your peers." The same developer recalled that his client kept about "10% ... entirely
randomly selected outbound connections". The randomness matters as much as the direction: peers chosen only for
their subnets come from a small, predictable set, which an attacker can join by setting the right bits.

**Diverse candidates.** The candidates come from discv5, so discovery's own defences apply (Chapter 4): IP limits per
/24 in the table, liveness checks, lookups over disjoint paths. Clients add their own. A Lighthouse developer described
theirs in 2021: "We pick a random distance and find nodes close to that distance. We dont return the query early until
all nodes close to a random distance have been contacted", which "makes it hard for an attacker to generate and
posses all nodes closer to random distances than we can find on the DHT".

**Scoring and pruning.** Each client keeps a score per peer. It combines the gossipsub score of Chapter 20 (mesh
deliveries, invalid messages), the peer's behaviour on req/resp (wrong or missing answers, columns it should custody
but does not serve), and protocol violations. A peer whose score falls below the client's threshold is disconnected and often banned for a
while. Lighthouse uses private `Goodbye` codes 250 (bad score) and 251 (banned); Teku uses 129 for "too many peers".

### 18.7.2 Pruning without losing coverage

When the node is above its target, it must drop someone. The order matters: the wrong choice drops the only peer on a
duty subnet. The specification is silent, but any reasonable rule respects the constraints that this chapter has
derived:

```text
never prune (or prune last):
  - the only peers on a subnet needed now or in the next epoch
    (duty, aggregation, sync committee)
  - the only holders of a column in the node's sampling set; supernodes
  - outbound peers, if the outbound share would fall below the minimum
  - the random outbound peers kept against eclipse
prune first:
  - peers with low or negative score
  - peers that add nothing: their subnets and columns are covered
    several times over
  - peers on a different next fork (nfd mismatch), but only at or
    after the fork boundary
```

"Too many peers" is not only a reply at connect time. A Teku developer explained that the message can come after a
long connection, "because we got new peers that pushed us over the peer limit and we decided they were better than
you". Syncing nodes feel this most. In 2021 a Lodestar developer saw disconnects "relatively often with reason
`Client has too many peers`" during sync and assumed that a syncing node scores lower than synced peers; another
developer's explanation pointed to the shortage of nodes that accept inbound connections (section 18.9).

> **Design decision: leave peer limits, scoring and pruning to the clients**
>
> - **The question.** Should the specification define peer targets, scoring weights and pruning order, as it defines
>   messages? Open since 2020: the phase0 text says scoring parameters are "currently under investigation and will be
>   specified and released to mainnet when they are ready".
> - **The options.** (a) Specify targets, scoring parameters and pruning rules for all clients. (b) Specify only what
>   is needed for interoperability (message validity results, `Goodbye` codes 1-3, `MetaData`) and leave the rest to
>   each client.
> - **The choice and the reason.** (b), by default rather than by a single decision: the promised scoring
>   specification never came. A developer answered a new client team in June 2026 that "the peer scoring is mostly up
>   to implementation ... kind of self-regulating". Clients have different libraries, resources and users, and each
>   tuned its own manager on testnets.
> - **If we had chosen differently.** With (a), behaviour would be uniform and testable: a node could predict how a
>   peer will treat it, and a cross-client test suite could check it (developers asked for networking conformance tests
>   in 2026). But one wrong parameter would hit every client at once, and an attacker would know the exact thresholds
>   to stay under. With (b), client diversity extends to peer management: a weakness in one client's pruning affects
>   only its share of the network. The cost of (b) is subtle bugs that no one else notices (the `min()` example of
>   section 18.5) and interactions nobody planned: one client's pruning can starve another client's syncing nodes.
> - **Status.** Unchanged since genesis (December 2020): peer management is client-specific; Fulu adds only the
>   permission to downscore peers that fail custody requests.

## 18.8 Bootnodes and the first minute

### 18.8.1 Who the bootnodes are

A node that starts for the first time has an empty table. Chapter 4 (section 4.2) explained the general answer: a
short list of well-known nodes, the **bootnodes**. The consensus specification defines no DNS list like the execution
layer's EIP-1459 trees (Chapter 8); clients ship bootnode ENRs, and the shared list for mainnet lives in the
`eth-clients/mainnet` repository. The experiment decoded all 18 records of that list. Real output, abridged to the
summary:

```text
== 18 mainnet consensus-layer bootnode records (eth-clients/mainnet bootstrap_nodes.yaml)
  origin                                                size          seq  sig  keys
  Teku team: 3.147.37.0 | aws-us-east-2-ohio             141            1  ok   id,ip,secp256k1,tcp,udp
  Prylab team: 18.223.219.100 | aws-us-east-2-ohio       173            1  ok   attnets,eth2,id,ip,secp256k1,udp
  Lighthouse team: 172.105.173.25 | linode-au-sydney     185            2  ok   eth2,id,ip,ip6,secp256k1,udp,udp6
  EF: 212.99.218.66 | colo-dcl1                          163            1  ok   id,ip,ip6,secp256k1,udp,udp6
  Nimbus team: 3.120.104.18 | aws-eu-central-1-frankfu   180            1  ok   attnets,eth2,id,ip,secp256k1,tcp,udp
  Lodestar team: 160.119.254.161 | hostafrica-southafr   134            1  ok   id,ip,secp256k1,udp
  ... (18 rows in results/enr.txt)
  sizes: min 134 B, max 185 B, mean 167 B; all signatures valid: True
```

The full list has 2 records from the Teku team, 3 from Prysm (all three with the same IP address), 4 from Lighthouse, 5
from the Ethereum Foundation, 2 from Nimbus and 2 from Lodestar. They run on at least seven hosting providers (AWS,
Linode, OVH, DigitalOcean, Hetzner, HostAfrica, Kamatera) and a colocation site, from Ohio and San Francisco to
Frankfurt, London, Tel Aviv, South Africa, Bangalore, Singapore and Sydney.

Three observations matter for implementers:

- **Most bootnodes are discovery-only.** Fourteen of the 18 records have no `tcp` entry and none has `quic`. They answer
  `FINDNODE`, nothing else.
- **Their `eth2` fields are old.** The records that have one show the phase0 digest `b5303f2a` or, for the Prysm
  records, `f5a5fd42`, the digest of an all-zero `ForkData`. One Nimbus record says
  `next_fork_version=00000000, next_fork_epoch=FAR_FUTURE`, as if no fork would ever come. The other nine records
  have no `eth2` entry at all. A client that applied its fork filter to bootnodes would reject all of them. Bootnodes must be
  exempt from the filter: they are entry points into the table, not peers.
- **They are a trust point once.** A fresh node believes whatever the bootnodes return in its first lookups. If all
  bootnodes were Mallory's, a fresh node could be eclipsed from its first second. The spread over six organisations
  and many providers is the defence. After the first start, clients store their table and connect from it, so the
  bootnodes matter little afterwards.

### 18.8.2 The first minute, step by step

```mermaid
sequenceDiagram
  participant P as new peers
  participant H as Home node (fresh start)
  participant B as bootnode
  Note over H: 1. load bootnode ENRs<br/>(built in or from config)
  Note over H,B: 2. discv5 handshake<br/>with a bootnode
  H->>B: random packet
  B-->>H: WHOAREYOU
  H->>B: handshake + FINDNODE
  B-->>H: NODES (up to 16 ENRs)
  loop 10. repeat 3-9 until the peer target is reached
    Note over P,B: 3. lookups towards random targets and towards its own node ID
    Note over P,B: 4. filter: same eth2 digest, has tcp or quic, not too many per IP range
    Note over P,B: 5. rank candidates: needed subnets, needed columns, outbound quota, randomness
    H->>P: 6. dial (QUIC first),<br/>Noise or TLS handshake (Chapter 17)
    H->>P: 7. Status: same digest? compatible<br/>finalized checkpoint? else Goodbye
    H->>P: 8. GetMetaData: confirm attnets,<br/>syncnets, custody_group_count
    H->>P: 9. gossipsub subscriptions<br/>and mesh building (Chapter 19)
  end
  Note over P,B: then keep searching slowly
```

The home node is in the middle column. Step 2 is its exchange with the bootnode; steps 6 to 9 happen with each new
peer it dials. The loop frame is step 10. In step 3 the node talks to other discovery nodes, and its table fills with
consensus, execution and other records. Steps 4 and 5 are local decisions of the home node, drawn across the
columns only for room. In step 5 the needed subnets come from `attnets` and the computed backbone,
the needed columns from the node ID and `cgc`. After the loop, the node keeps searching slowly for subnets of
upcoming duties and to replace pruned peers.

Each discv5 request has a recommended timeout of 500 ms, so a lookup of about seven rounds takes seconds in the
worst case and well under that when peers answer quickly. Steps 6 to 8 cost between two and six round trips per peer
(Chapter 17). The node does not wait for one peer at a time; clients dial many candidates in parallel.

## 18.9 Home nodes, NAT and the inbound imbalance

### 18.9.1 The rule that nobody enforces

The phase0 specification is strict: "All listening endpoints must be publicly dialable, and thus not rely on libp2p
circuit relay, AutoNAT, or AutoRelay facilities." Nodes behind NAT "MUST have their infrastructure configured to
enable inbound traffic". For the home node in Lisbon this means three forwarded ports on its router: TCP for libp2p,
UDP for discv5 and UDP for QUIC (Chapter 17, section 17.4). Many home operators never do this. The node then works
outbound-only: it dials peers, but nobody can dial it.

How common is this? In May 2024 Heimbach et al. saw about 16,500 IP addresses per day in the consensus discovery
network but only about 8,100 per day that answered (Chapter 4, section 4.10). Roughly half of the nodes that discovery
returns cannot be dialled.

### 18.9.2 What half the nodes being unreachable does to the other half

A small model shows the consequence. Let *N* nodes each want *P* peers, and let a fraction *r* of them be reachable.
Two unreachable nodes can never connect to each other, so every connection of an unreachable node ends at a reachable
one. The unreachable nodes together want (1 - *r*) × *N* × *P* connections, spread over *r* × *N* reachable nodes:

```text
inbound connections per reachable node, from unreachable nodes alone
   = (1 - r) × N × P / (r × N) = P × (1 - r) / r

r = 0.5, P = 100:   100 × 0.5 / 0.5 = 100
r = 0.7, P = 100:   100 × 0.3 / 0.7 ≈  43
```

With half of the nodes unreachable, the unreachable nodes alone would fill every slot of every reachable node, before
the reachable nodes connect among themselves. Real numbers are less extreme: unreachable nodes do not all reach their
targets, and targets differ. But the direction is clear, and it matches what developers report. A Teku developer in
2021: "there are a very significant number of nodes which don't accept inbound connections meaning the ones that do
tend to be quite heavily in demand and you get these too many peers rejections a lot. The flip side is that if you
ensure your ports are open ... you wind up getting all the peers you can handle." In 2023 the same developer warned
that discovery finds subnet peers easily, but "nodes with open ports often are at their peer limit so can be hard to
get a stable connection to". Another agreed: "I don't think the bottleneck is discovery currently, but managing to
establish the actual connections".

For the home node, the advice is therefore practical, not protocol-level: forward the ports. An outbound-only node
depends entirely on the peers it can dial, competes with every other outbound-only node for the slots of reachable
nodes, and has no inbound peers to fall back on (Chapter 4, section 4.10.2).

### 18.9.3 Learning one's own address

A node behind NAT does not know its public address, but it must put an address into its ENR. Two mechanisms help.
discv5's `PONG` returns `recipient-ip` and `recipient-port`, the address from which the peer saw the ping; Lighthouse
takes the majority of these answers "over a moving window of 10 peers", because a single malicious peer could report
junk. libp2p identify returns `observedAddr` (Chapter 17). When the majority agrees on a public address, the client
updates `ip` and `udp` in its ENR and increments `seq`. If the NAT maps ports consistently ("full-cone"), discovery
then works without forwarding: the discv5 rationale notes that "No explicit hole-punching is required if the NAT setup
is capable of full-cone translation". libp2p connections still need the forwarded TCP or QUIC port.

Explicit hole punching for discv5, in which a third node helps two NATed nodes open mappings towards each other at the
same moment, was designed in the discv5 v5.2 branch (2022-2023) but is not in the main specification as of November
2026.

> **Design decision: publicly dialable endpoints required, not enforced, and no relays**
>
> - **The question.** What should the protocol do about nodes that cannot accept connections? Set in the genesis
>   specification (2020); revisited in 2021 and 2023.
> - **The options.** (a) Require public reachability and enforce it, for example by dialling back every peer before
>   accepting it (proposed by a client developer in 2021). (b) Use libp2p's NAT services: circuit relays, AutoNAT
>   reachability tests, hole punching through relays (DCUtR). (c) Require reachability in the text, enforce nothing,
>   and leave port forwarding to operators.
> - **The choice and the reason.** (c). On enforcement, a client developer explained in 2021 that because of ISPs and
>   VPNs "we can't make this a hard requirement without cutting off a non trivial amount of node operators", and
>   another was "a bit wary of making it a hard requirement". On relays, the text excludes them explicitly; the libp2p
>   specification itself calls relays "expensive to scale and maintain", and in Ethereum somebody would have to run
>   them for thousands of home nodes during every slot's critical seconds.
> - **If we had chosen differently.** With (a), roughly half of today's nodes (by the 2024 count) would be refused,
>   many of them home stakers: the network would be more reachable but smaller and more concentrated in data centres
>   (constraint 2 of Chapter 1). With (b), unreachable nodes could accept connections, which would spread the inbound
>   load, but relayed traffic adds a hop to every message of the slot's time budget, and the relays become central
>   points that see and can delay traffic. The cost of (c) is the imbalance of section 18.9.2: reachable nodes run at
>   their limits, outbound-only nodes struggle to connect, and the specification states a MUST that the network does
>   not meet.
> - **Status.** Mainnet since genesis (December 2020), unchanged. discv5 hole punching: **proposed** (v5.2 branch).

## 18.10 What crawlers see

Because every node publishes a signed record into one DHT, the network can be enumerated. A **crawler** walks the
discv5 table by asking every node it finds for all its buckets, then tries to connect to the nodes behind the records.
This is how the numbers that this book uses are made. Chapter 24 treats measurement in depth; here are the numbers
that concern peer discovery.

Table 18.3 - What crawls of the consensus discovery network found

| Date | Who | Finding |
|---|---|---|
| 2023 (PR #3312) | a client developer's DHT walk | 4,200 nodes; 45 % on no long-lived subnet; 7 % on 64 or more; about 500 nodes per subnet |
| May 2024 | Heimbach et al. | about 16,500 IP addresses per day seen, about 8,100 per day reachable |
| Nov 2024 | FastEthereumCrawler | crawls "large portions of the network in less than a minute" |
| Feb-May 2025 | ProbeLab | crawls used to follow the share of nodes without gossipsub IDONTWANT: 1,879 on 2025-02-24, about 400 on 2025-05-27 |
| Sep 2025 | a developer, in chat | "~13k peers in the CL network" visible to discovery |
| 17 Nov 2026 | ProbeLab | 8,115 consensus-layer nodes; Lighthouse the most common client; more nodes in the United States than in any other country |

Two lessons follow. First, the counts depend on the method. "Seen in discovery" (records in tables, including stale
ones and nodes behind NAT) gives numbers well above "reached by a crawler". This is why 13,000 and 8,115 can both be
true; the book uses ProbeLab's 8,115 (17 November 2026) as its reference count.
The research notes do not give current client percentages, so this chapter does not quote any.

Second, the same openness that makes discovery work makes the network transparent to observers. A record shows a
node's IP address, its subnets and its custody; identify shows its client and version (Chapter 17). The IDONTWANT
measurements above were possible because crawlers can see which protocol version each node speaks. An attacker can
use the same view to find all nodes of a vulnerable client version, or, with the subnet information of section 18.5,
to link validators to IP addresses. Chapter 24 follows that thread.

## 18.11 Back to the opening problem

The home node needed peers on its chain and fork, on its subnets, with its columns, and not all from Mallory, inside
about a hundred slots. Here is how each need is met:

- **Chain and fork.** The `eth2` entry carries the 4-byte fork digest, which mixes the fork version, the genesis
  validators root and, since Fulu, the active blob parameters. `nfd` warns of a disagreement about the next fork
  without cutting connections early. The node filters records before dialling and checks `Status` after.
- **Subnets.** `attnets` and `syncnets` in the record, plus the backbone that anybody can compute from a node ID, let a
  random walk with a filter find subnet peers. The one-epoch lookahead gives the time to search before a duty.
- **Columns.** `cgc` and the node ID give every peer's columns before a connection exists, so the node can choose
  peers that cover what it lacks, and score peers that do not serve what they should.
- **Mallory.** Random lookups, a share of random outbound peers, IP limits and a spread-out set of bootnodes keep the
  peer set from being chosen by one party.
- **The budget.** A client-specific peer manager prunes peers that add nothing and keeps the only holders of anything
  that is needed.

Two weaknesses remain. The search is a filter on random samples, so rare properties are slow to find, and the
records are signed copies of facts that change; topic discovery, designed to fix both, is specified but not deployed.
And the peer manager has to work in a network where half the nodes accept no connections.

The next problem is what the node does with its peers. It has connections, but a block must reach about 8,000 nodes
in seconds, and each node can send to only a few of its peers without wasting bandwidth. Chapter 19 (Gossipsub I:
the mesh) builds the mesh on top of the peer set of this chapter.

## 18.12 What changes in the post-quantum era

Everything in this chapter rests on one secp256k1 key per node (thread 5 of the book: identity and keys). The key
signs the ENR, the node ID is the hash of the key, the libp2p peer ID contains the key, and the discv5 handshake uses
an elliptic-curve Diffie-Hellman exchange plus an ECDSA identity proof. A quantum computer that runs Shor's algorithm
(Chapter 25) breaks all of that:

- **Forged records.** Every ENR contains its public key, so an attacker with a quantum computer could compute any
  node's private key and sign new records in that node's name: a different IP address, other subnets, a higher
  `seq`. Discovery would spread the forgeries, and libp2p handshakes would accept the attacker as that node.
- **Readable discovery traffic.** Recorded discv5 handshakes could be decrypted later, because the session keys come
  from an elliptic-curve exchange. The content is mostly public anyway (records), so this matters less than forgery.

The symmetric and hash-based parts survive. AES-GCM inside discv5 sessions, the SHA-256 fork digest, the subnet
function `compute_subscribed_subnets` and the custody function `get_custody_groups` all use hashes of the node ID, not
elliptic curves.

The hard part is size. No standardised post-quantum signature fits into a 300-byte record. The experiment in
`experiments/wire-formats` replaced only the key and the signature of real records:

```text
== Record size if the identity key and signature were post-quantum (limit 300 B, discv5 packet limit 1280 B)
  record                                 secp256k1 (today)            Falcon-512  ML-DSA-44 (FIPS 204)
  (key B / signature B)                            33 / 64             897 / 666           1312 / 2420
  Lighthouse bootnode                         185 B (0.6x)         1655 B (5.5x)        3824 B (12.7x)
  synthetic full Fulu node record             234 B (0.8x)         1704 B (5.7x)        3873 B (12.9x)
```

A full Fulu record with ML-DSA-44 would be about 3.9 kB, three times the largest discv5 packet. It could not travel in
one `NODES` packet, let alone 16 per answer. A post-quantum node identity therefore needs a protocol change, not a new
value of the ENR `id` key: for example node IDs that are hashes of keys, with keys fetched separately, or a different
way to move records. The discv5 author had wanted a second identity scheme for this kind of moment, to "test the
pipeline of shipping new ones, in case it has to be done quickly someday"; only "v4" was ever deployed.

Izar does not do this migration. It gives validators post-quantum signatures, but the node keys of discovery and
libp2p stay as they are. A draft of QUIC between nodes (network-specs pull request #340, open) would use an ML-DSA-44
node key and keep only its certificate hash in the ENR. The format of a post-quantum ENR is still an open issue
(network-specs issue #294).

A migration has one more effect on this chapter. The node ID determines a node's backbone subnets and custody
columns. A new key type means a new node ID, so every node's subnets and columns would move at the switch, and the
two identities would have to coexist in discovery for a while, as discv5.0 and v5.1 had to in 2020. Chapter 38
(Secure channels and node identity after elliptic curves) discusses the candidate designs. Chapter 30 shows that the
lean consensus devnets, which use post-quantum signatures for votes, avoided discovery altogether with static peer
lists; that is possible with a few dozen known nodes, not with 8,000 unknown ones.

## Summary

- A beacon node needs rare peers: a given attestation subnet or column is served by about 1 in 32 random consensus
  nodes, so 100 random peers leave about 4 % of subnets and columns without any peer.
- The consensus layer uses discv5, shared with the execution layer, instead of the libp2p Kademlia DHT, because it
  needs only peer discovery with signed, extensible records, and a larger shared network is harder to attack; the
  price is that many records in every lookup are useless and must be filtered.
- The consensus ENR carries the fork (`eth2`, `nfd`), the subnets (`attnets`, `syncnets`), the custody group count
  (`cgc`) and the ports (`tcp`, `udp`, `quic`); a full Fulu record is 234 bytes of the 300 allowed.
- The fork digest is 4 bytes of the fork data root of version and genesis validators root; since Fulu it is XORed
  with a hash of the active blob parameters, so every BPO fork renames all topics, and `nfd` announces the next digest
  without allowing disconnects before the boundary.
- Subnet peers are found by a random walk over discv5 with a filter on ENR fields, confirmed by `GetMetaData`; topic
  discovery was designed for this but, as of November 2026, is specified and not deployed. Izar leaves one
  attestation subnet that every node joins, so only the column search stays hard.
- Since 2023 a node's two backbone subnets, and since Fulu its custody columns, are public functions of its node ID,
  so a node can check a peer's duties before and after connecting.
- Covering every column with random peers would need about 298 peers of minimum custody; nodes therefore choose peers
  by column, and a supernode covers all 128 alone.
- Peer targets (25 to 200), scoring and pruning are left to clients; a good pruning rule keeps the only peers on
  needed subnets and columns, a share of random outbound peers, and drops peers that add nothing.
- The specification requires publicly dialable nodes but does not enforce it; with about half of discovered nodes
  unreachable, reachable nodes run at their peer limits.
- Every identity in this chapter is a secp256k1 key; post-quantum signatures do not fit into a 300-byte record, so a
  post-quantum node identity needs a change in the discovery protocol itself.

## Check yourself

1. A client has 60 peers, each serving 2 random attestation subnets. What is the probability that a given subnet has
   no peer? How many of the 64 subnets are uncovered on average?
2. Why does the home node compute a peer's backbone subnets from its node ID, when the peer's ENR already has an
   `attnets` field?
3. Before BPO 2, two upgraded mainnet nodes both advertised `eth2` = (`cb0d1acc`, `06000000`, 419072). Node B had a
   wrong blob limit for BPO 2 in its configuration. What would each node see in the other's record, and what does the
   specification allow them to do, and when?
4. Decode the `attnets` value `0x0100000000000080`. Which subnets are set? Could this node follow the backbone rule
   with no validators?
5. A record has 66 spare bytes. A proposal wants to add a list of all 128 custody columns as a bitfield. Does it fit?
   What would the proposal lose compared with `cgc`?
6. Why must a client not apply its fork-digest filter to bootnode records?
7. In a network where 40 % of nodes are reachable and every node wants 80 peers, how many inbound connections from
   unreachable nodes would each reachable node have to accept? What does that predict about "too many peers"?
8. A node lowers its advertised `cgc` from 16 to 8 after its validators exit. Which rule does this break, and what
   would its peers do?
9. Why did the consensus layer not adopt prefix-based subnet assignment (PR #3545), even though it would make subnet
   searches much faster?
10. Name two things that a quantum attacker could do to discv5 today, and explain why registering a new ENR
    identity scheme name would not be enough to stop them.

### Answers

1. (31/32)^60 = e^(60 × -0.03175) = e^(-1.905) ≈ 0.149. Expected uncovered subnets: 64 × 0.149 ≈ 9.5.
2. Because the rule can be checked: the computed subnets do not depend on what the peer claims, and the node can
   later verify the subscription. `attnets` may be stale and may show extra subnets (aggregation, subscribe-all).
3. Both `eth2` values match, so neither can see the problem there. Their `nfd` values differ, because the BPO 2 digest
   includes the blob limit. They MUST NOT disconnect before epoch 419072 and MAY disconnect at or after it; at the
   boundary their topic names differ anyway.
4. Byte 0 = 0x01: bit 0, subnet 0. Byte 7 = 0x80: bit 7, subnet 7 × 8 + 7 = 63. The backbone gives `p` and
   `(p + 1) mod 64`, so 63 and 0 are adjacent; this is consistent with the rule for a node whose permuted prefix is 63.
5. A 16-byte value plus key and prefixes is 21 bytes, so it fits in 66, but leaves little room. It would lose the
   link to the node ID (custody could be chosen strategically and not checked) and the prefix property, and it is 16
   bytes larger than the count.
6. Bootnode records are old: they show the phase0 digest, an all-zero placeholder digest or no `eth2` entry. They
   serve discovery only; the filter applies to peers that the node will dial for libp2p.
7. 80 × (1 - 0.4) / 0.4 = 120, more than the 80 slots. Reachable nodes would be full all the time and would reject
   many connection attempts with "too many peers"; unreachable nodes would struggle to reach their targets.
8. The Fulu validator guide says decreases are not advertised: a node keeps its highest count. Peers would expect
   columns 9 to 16 of its list, find them missing in req/resp, and may downscore or disconnect it.
9. Reviewers feared that pure prefixes make it easier to grind node IDs into one subnet, and that prefix lookups would
   never meet the subscribe-all-subnets nodes. The current rule permutes the prefix with an epoch-dependent seed.
10. Forge ENRs (and libp2p handshakes) for any node, because every public key is in its record; decrypt recorded
    discv5 sessions. A new scheme name would still need post-quantum keys and signatures inside a 300-byte record and
    1,280-byte packets, which do not fit (1.6 kB to 3.9 kB per record), and new handshake code without elliptic-curve
    Diffie-Hellman.

## Terms introduced

- **Node Discovery Protocol v5 (discv5)** - Ethereum's UDP discovery protocol with encrypted sessions, `FINDNODE` by
  log-distance and ENRs as the only record format; v5.1 runs on both layers.
- **Ethereum Node Record (ENR)** - a signed, sequence-numbered list of key/value pairs of at most 300 bytes that
  describes a node's identity, addresses and capabilities (EIP-778).
- **fork digest** - 4 bytes derived from the current fork version and the genesis validators root (and, since Fulu,
  the active blob parameters) that separate networks and forks in the ENR, in topic names and in `Status`.
- **`ENRForkID`** - the 16-byte SSZ value of the ENR key `eth2`: current fork digest, next fork version and next fork
  epoch.
- **`nfd`** - the ENR key, added in Fulu, that carries the fork digest of the next scheduled fork, regular or BPO.
- **`attnets` / `syncnets`** - ENR and `MetaData` bitfields of the attestation (64) and sync-committee (4) subnets a
  node subscribes to.
- **`cgc` (custody group count)** - the ENR key and `MetaData` field that gives how many custody groups a node holds;
  with the node ID it determines the node's columns.
- **`MetaData`** - the small req/resp object (`seq_number`, `attnets`, `syncnets`, `custody_group_count` in version 3,
  the mainnet version; version 4 of Izar has no `syncnets`) that a connected peer reads with `GetMetaData`
  when a `Ping` shows a new sequence number.
- **random walk with a filter** - the consensus layer's way to find peers with a property: lookups to random targets,
  with every returned ENR tested against a predicate on its fields.
- **topic discovery (TopDisc)** - a discv5 extension in which nodes register and query service advertisements;
  specified in June 2026, not deployed.
- **peer target** - the number of connections a client tries to keep; client defaults range from about 25 to 200.
- **peer manager** - the client component that admits, ranks, keeps and prunes peers within the peer target.
- **bootnode** - a well-known node whose ENR is shipped with clients so that a fresh node can make its first discv5
  contacts.
- **supernode** - a node that custodies all 128 columns; required for nodes with 4,096 ETH or more of attached stake.
- **outbound-only node** - a node behind NAT without forwarded ports, which can dial peers but cannot be dialled.
- **crawler** - a program that walks the whole discovery table and tries to contact every node, to count and
  describe the network.

## Sources and further reading

Primary sources:

- Consensus specifications, phase0 `p2p-interface.md`, sections "The discovery domain: discv5", "Attestation subnet
  subscription" and the "Design decision rationale" (discovery, fork version, topic discovery):
  https://github.com/ethereum/consensus-specs/blob/master/specs/phase0/p2p-interface.md . Read for the `eth2` and
  `attnets` rules and the reasons for discv5.
- Consensus specifications, Altair `p2p-interface.md` and `validator.md` (`syncnets`, "Sync committee subnet
  stability"), and Fulu `p2p-interface.md` (`eth2` changes, `cgc`, `nfd`, `MetaData` v3, "Peer scoring",
  "Supernodes") and `das-core.md` (`get_custody_groups`), in the same repository under `specs/altair/` and
  `specs/fulu/`.
- Izar networking (`specs/izar/p2p-interface.md`): the one attestation subnet, `MetaData` v4 and the removed
  `syncnets`.
- EIP-778, Ethereum Node Records: https://eips.ethereum.org/EIPS/eip-778 . The record format and the 300-byte limit.
- EIP-7892, Blob Parameter Only Hardforks: https://eips.ethereum.org/EIPS/eip-7892 . The reason for the digest mask.
- discv5 specification (wire, theory and rationale documents) in the network-specs
  repository (formerly devp2p): https://github.com/ethereum/network-specs/blob/master/discovery/discv5/discv5.md .
  The protocol that Chapter 8 explains in full.
- consensus-specs PR #3312, "attnets revamp" (2023), with the 2023 crawl statistics and the 204-peer computation in
  its comments: https://github.com/ethereum/consensus-specs/pull/3312 .
- consensus-specs PR #3545 (subnets from node-ID prefixes, closed 2024): https://github.com/ethereum/consensus-specs/pull/3545 .
- consensus-specs PR #4354 (BPO-aware fork digest and `nfd`, 2025): https://github.com/ethereum/consensus-specs/pull/4354 .
- Mainnet bootnode list: `eth-clients/mainnet`, `metadata/bootstrap_nodes.yaml` (decoded in
  `experiments/wire-formats`).

Experiments in this repository:

- `experiments/wire-formats` (`enr.py`, `identifiers.py`): decodes the 18 mainnet bootnode ENRs, builds the full Fulu
  record, computes every mainnet fork digest including the Fulu blob mask, and the record sizes with post-quantum keys.
- `experiments/erasure-coding` (`das_sampling.py`, Part 4c): how many random peers are needed to cover all 128
  columns for a given custody count.

Measurements and discussion:

- ProbeLab, Ethereum network overview (node counts, client and country leaders): https://probelab.io/ethereum/ .
- Heimbach, Vonlanthen, Villacis, Kiffer, Wattenhofer, "Deanonymizing Ethereum Validators: The P2P Network Has a
  Privacy Issue", arXiv 2409.04366: https://arxiv.org/abs/2409.04366 . Crawl numbers and the subnet-based attack that
  Chapter 24 explains.
- cskiraly, "Crawling the Ethereum discv5 network - fast" (2024): https://ethresear.ch/t/20962 . A crawler that walks
  most of the network in under a minute.
- ProbeLab, "Status Update: IDONTWANT Message Adoption on Ethereum Mainnet" (2025): https://ethresear.ch/t/21819 .
  An example of crawls used to follow protocol adoption.
- Eth R&D Discord, `#networking` (2019-2026) and `#consensus-dev` (2025): the discussions on peer targets, outbound
  peers, "too many peers", NAT and the subnet search quoted in this chapter (`sources/discord/archive/`).


# Chapter 42. The decision catalogue

> **In one paragraph.** This chapter collects every "Design decision" box of the book in one place, in the order of
> the chapters. Each entry is reduced to four lines: the question, the choice, what would have happened otherwise,
> and the status at the time of writing (November 2026, or 2 December 2026 where the entry says so). Use it in
> three ways: to review the book in one sitting, to find the chapter that explains a decision, and to see the
> patterns that repeat across twenty years of protocol design. The entries are shortened by a script from the
> chapters, so the chapter itself is always the authority.

**You need:** nothing to browse; the chapter named in each entry to understand it. **You will meet again:** Chapter 43
(Open problems) takes up the entries whose status is still open.

## 42.1 How to read the catalogue

Each entry has a number, a name and a link to its chapter, followed by up to four lines.

- *Question* is the full question from the chapter.
- *Choice* is the first one or two sentences of "The choice and the reason". The argument continues in the chapter.
- *Otherwise* is the first one or two sentences of "If we had chosen differently". Most boxes discuss several
  alternatives; only the first appears here.
- *Status* is given in full, with the labels defined in the preface.

A few decisions appear twice, in a foundations chapter and again in the chapter that owns the mechanism. The second
box is usually short and points to the first. Both are listed, because they sit in different chapters for a reason:
the first explains the principle, the second the protocol.

## 42.2 Six patterns to look for

Read fifty of these entries and the same arguments begin to return. Six of them are worth naming, because they are
the arguments you will hear again in the debates of the post-quantum era.

**1. At an upgrade, the smallest change wins.** The Merge kept the execution clients and their network and added a
local interface. The consensus layer took an existing library. PQ-Gasper keeps Gasper and replaces only the
cryptography. A smaller change is easier to specify, to test and to ship on time, and time matters when the reason
for the upgrade is a threat. The price is paid later and slowly: two networks instead of one, a transport whose
cryptography is from 2015, a protocol structure that does not fit its new signatures. Look for this pattern whenever
an entry's "Otherwise" line begins with "would have meant rewriting".

**2. What ten teams can implement beats what one team can optimise.** Ethereum has many independent clients, so a
protocol is only as good as its worst implementation. This is why parameters are plain numbers, why encodings are
simple, why peer scoring was left to each client when it proved too hard to specify, and why clever dissemination
schemes wait for years. When you judge a proposal, ask who else has implemented it.

**3. No node is special.** Almost every faster design in this book needs somebody to be known and trusted: a list of
validators with addresses, a tree ordered by stake, a set of relays, a chosen aggregator. Ethereum refuses most of
them, because a known node is a target and a privileged node is a dependency. The entries on relaying, on peering,
on proposer privacy and on aggregator selection are the same decision made four times. The post-quantum drafts put
this principle under more pressure than anything before: proving is expensive, so somebody has to be the prover.

**4. Measure first.** Many entries end with "open; depends on measurements". This is not weakness. Dissemination
behaves differently at 10,000 nodes than on paper, and the history of gossipsub is a history of parameters corrected
by measurement. The lean devnets gave aggregators 800 milliseconds in the specification and measured 3 to 4 seconds
in practice. A deadline written into a specification is a wish until a network has met it.

**5. Aggregation carries everything.** Follow the entries of Chapters 2, 14, 21, 27, 28 and 31 in order. One
property of one signature scheme - that signatures can be added - made it possible for hundreds of thousands of
validators to vote within a slot, and shaped committees, subnets, deadlines and block size. Take the property away
and each of those decisions must be made again. No other single fact explains so much of this book.

**6. The slot is the budget.** Every message that is added, every message that grows and every second that is cut
from the slot is paid from the same few seconds. Larger blocks, blob data, separate builders, inclusion lists,
proofs of execution and post-quantum votes all ask for the same time. The entries of Chapter 16 show the budget;
the entries of Chapter 31 show two ways to spend it.

There is a seventh pattern, and it is the reason this book has decision boxes at all: **most decisions were
reasonable when they were made.** The "Otherwise" lines rarely say that the alternative was simply better. They say
that it was better in one respect and worse in another, and that the constraint which made the difference - anyone
may join, home nodes must keep up, many clients must interoperate, attackers have money - was real. When an old
decision looks wrong today, it is usually because a constraint has moved. The post-quantum transition moves several
of them at once. Sometimes the constraint is found within a day: the PQ-Gasper draft specified "only the best"
forwarding of aggregates on 17 November 2026 and removed it on 18 November, after developers pointed out that it
could keep votes off the chain (Chapter 28). Entries like that one carry the status Abandoned.

## 42.3 The catalogue

<!-- generated catalogue starts here -->


## Orientation


### Chapter 0. Preface: how to use this book

**1. An example** ([Chapter 0](00-preface.md))

- *Question.* What had to be decided.
- *Choice.* What was chosen, and the argument that won.
- *Otherwise.* A concrete consequence for each alternative.
- *Status.* One of the labels above.


### Chapter 1. The map: two networks, one chain

**2. Two networks instead of one** ([Chapter 1](01-the-map.md))

- *Question.* At the Merge (2022), how should the running proof-of-work network of execution clients be connected to the beacon chain, which had its own network since 2020?
- *Choice.* Option (b). The Merge specification (EIP-3675) removed block gossip from the execution network and changed nothing else there.
- *Otherwise.* A single network would have meant rewriting the networking of one client family before the Merge, and a delay of unknown length. In exchange, a node today would have one discovery system instead of two, one set of peers instead of two, one handshake to keep secure, and one place to defend.
- *Status.* Mainnet since the Merge, 15 September 2022.

**3. Many clients instead of one reference implementation** ([Chapter 1](01-the-map.md))

- *Question.* Who implements the protocol: one team that publishes the software, or several teams that implement a written specification?
- *Choice.* Option (b), from the first days of Ethereum, and written into the consensus design: if a client with a bug is used by more than one third of validators, the chain stops finalising; if it is used by more than two thirds, a wrong chain can become final. With several clients of moderate share, one bug stops only a part of the network.
- *Otherwise.* With one implementation, protocol changes would be faster and the protocols could be more complex and more tightly tuned; some other chains show this. But one bug would stop or corrupt the whole network at once.
- *Status.* Practice on mainnet since 2015.

**4. Every node relays, no node is special** ([Chapter 1](01-the-map.md))

- *Question.* Who carries a new block from the proposer to everybody else?
- *Choice.* Option (c). It works without permission and without a map of validators, it does not reveal which internet address belongs to which validator, and it does not depend on any single node.
- *Otherwise.* Option (a) fails on arithmetic. A block of 79 KiB sent to 8,115 nodes is 79 × 1,024 × 8,115 ≈ 656 MB.
- *Status.* Mainnet since 2015 on the execution layer and since 2020 on the consensus layer. Chapter 5 compares the options in full.


## Part I - Foundations


### Chapter 2. Cryptography for network engineers

**5. Secp256k1 for node identity** ([Chapter 2](02-cryptography-for-network-engineers.md))

- *Question.* Which curve should devp2p nodes use for their identity keys? Decided with the first devp2p specifications (2014-2015).
- *Choice.* (a). One key serves discovery, the encrypted transport and the signed node record, on the same curve as Ethereum accounts, with no authority.
- *Otherwise.* With (b), every client would carry a second curve library, because it needs secp256k1 for transactions anyway. Ed25519 has no key recovery, so a discv4-style packet would carry the 32-byte key next to a 64-byte signature: 96 bytes instead of 65, or 31 more bytes per packet.
- *Status.* Mainnet since the launch of Ethereum (2015) for devp2p, and the consensus-layer node identity since the beacon chain launch (2020-12-01).

**6. BLS for consensus instead of ECDSA or Schnorr** ([Chapter 2](02-cryptography-for-network-engineers.md))

- *Question.* Which signature scheme should validators use, when every validator signs a vote in every epoch? Decided during the beacon chain design, 2018-2019.
- *Choice.* (c). With aggregation, one vote per validator per epoch can give the fork choice and finality the weight of the whole validator set, while a block carries a few hundred bytes of signatures per slot instead of megabytes (Table 2.4).
- *Otherwise.* With (a), a block would carry about 1.6 MB of signatures per slot and every node would spend about 4.2 s of CPU per slot on them, at today's validator count. (b) has the same order of costs: about 1.6 MB per slot with Ed25519's 64-byte signatures.
- *Status.* Mainnet since the beacon chain genesis (2020-12-01). Its replacement is under debate (Chapters 27, 28 and 31). Chapter 21 shows how attestation traffic is built on this choice.

**7. A proof of possession at registration** ([Chapter 2](02-cryptography-for-network-engineers.md))

- *Question.* How to stop rogue-key attacks on aggregated signatures? Fixed with the choice of BLS ciphersuite for the beacon chain (2019-2020).
- *Choice.* (a), the `POP` ciphersuite. The proof costs one signature check per validator, once in its lifetime, and keeps the fast same-message check for every vote afterwards.
- *Otherwise.* With (b), the signers of an attestation no longer share one message, so the fast check is lost: verifying an aggregate needs one pairing per signer plus one. With about 0.5 ms per pairing (half of the 1 ms estimate), an aggregate of 384 signers would cost up to about 385 × 0.5 ms ≈ 190 ms instead of about 1.4 ms.
- *Status.* Mainnet since genesis (2020-12-01). The proposed post-quantum key registry also asks for a proof of possession, for a different reason: to catch broken key generation years before the keys are used (Chapter 41).

**8. KZG commitments for blobs instead of Merkle or hash-based proofs** ([Chapter 2](02-cryptography-for-network-engineers.md))

- *Question.* How should the network commit to blob data so that nodes can check pieces of it? Decided for EIP-4844 (Deneb, 2024) with sampling in mind, and kept for PeerDAS (EIP-7594, Fulu, 2025).
- *Choice.* (c). A 48-byte commitment and a 48-byte proof per cell, and an extension that verifies against the same commitment, so correct encoding is checked with every cell.
- *Otherwise.* With (a), each cell proof would be 224 bytes instead of 48, and a bad extension would be found only when someone tried to rebuild the blob; the network would need a fraud-proof protocol with its own timing assumptions. With (b), there would be no trusted setup and no elliptic curve, so the scheme would survive a quantum computer.
- *Status.* KZG mainnet since Deneb (2024-03-13); cell proofs since Fulu (2025-12-03). EIP-8479 is a draft (October 2026).


### Chapter 3. Encodings: RLP, SSZ, Protobuf, Snappy

**9. SSZ, not RLP or Protobuf, for consensus objects** ([Chapter 3](03-encodings.md))

- *Question.* Which encoding should the beacon chain use for its objects, its signatures and its network messages? Decided while the beacon chain was designed; the network specification of 2019-08-05 (consensus-specs PR #1328) uses SSZ for everything on the wire.
- *Choice.* (c). The phase0 network specification gives the network-side reason: "SSZ is used at the consensus layer, and all implementations should have support for SSZ-encoding/decoding, requiring no further dependencies", and SSZ "has well-defined schemas for consensus objects", so no schema data travels.
- *Otherwise.* With (a), messages would be 3-10 % smaller before compression (Table 3.2), but every light-client proof would need a second commitment structure next to the encoding, as the execution layer has with its tries. The Altair light-client protocol and the 4-byte fork digest, both built on `hash_tree_root`, would have needed their own hashing rules.
- *Status.* Mainnet since the beacon chain genesis (2020-12-01). The SSZ specification moved to `ethereum/ssz-specs` in 2026.

**10. One encoding, `ssz_snappy`, named in every topic and protocol ID** ([Chapter 3](03-encodings.md))

- *Question.* Should the consensus layer allow several encodings (plain SSZ, compressed SSZ, perhaps others), and how should a node know which one a message uses? 2019-2020.
- *Choice.* (c). Naming the encoding in the protocol ID was agreed in consensus-specs PR #1281 (July 2019) because it "seems to be in the spirit of libp2p and gives us flexiblity".
- *Otherwise.* With (a) or (b), a node that spoke only plain SSZ could not receive a block that was published only in compressed form: the network would split by encoding unless some nodes translated between topics, and translators add a hop of latency to every message. With no suffix at all, a later change of encoding could not run old and new topics side by side at a fork.
- *Status.* Mainnet since genesis (2020-12-01); `ssz_snappy` is still the only encoding (November 2026).

**11. Snappy, not no compression and not zstd or gzip** ([Chapter 3](03-encodings.md))

- *Question.* Should the consensus layer compress its messages, and with which algorithm? 2019-2020.
- *Choice.* (c). The phase0 specification explains why not (b): libp2p had no negotiable compression, and "Compression tends not to be a one-size-fits-all problem", so "the wisest choice is to consider libp2p a messenger of bytes, and to make application layer participate in compressing those bytes".
- *Otherwise.* With (a), every node would upload the zero bytes of every fixed-width integer in every copy of every message; for small attestations this changes little (240 against 231 bytes), but for blocks with empty or repetitive fields and for sync, where EIP-706 measured a 60 % saving, it would be a large waste on home upload links. With (d), messages could be somewhat smaller: a client developer wrote in 2025 that zstd ...
- *Status.* Mainnet since genesis (2020-12-01) on the consensus layer; on devp2p since 2017 (EIP-706).

**12. Snappy blocks for gossip, Snappy frames with an uncompressed-length prefix for request/response** ([Chapter 3](03-encodings.md))

- *Question.* Which Snappy format on each domain, and what goes in front of a request/response payload? Debated in February-March 2020; consensus-specs PR #1606 merged 2020-03-09.
- *Choice.* Option B with frames for request/response; plain blocks for gossip. The argument against A was memory: it needs "3 copies ... of the chunk in memory.
- *Otherwise.* Frames on gossip would add 10 + 8 = 18 bytes to every message (Table 3.4: 231 becomes 249 bytes for an attestation, about 8 % more), on the busiest message type of the network. Blocks on request/response would force a node to hold a whole response chunk (up to 10 MiB, section 3.8) compressed and uncompressed in memory before it can check anything, and option A would add a third copy.
- *Status.* Mainnet since genesis (2020-12-01), unchanged; blob and column sidecar responses (Deneb, Fulu) use the same framing.

**13. Limit the uncompressed payload, at 10 MiB** ([Chapter 3](03-encodings.md))

- *Question.* How large may one consensus message be, and is the limit on compressed or uncompressed bytes? Set at genesis, raised at Bellatrix (2022), restated in 2025.
- *Choice.* (b), as one constant `MAX_PAYLOAD_SIZE` with derived compressed and frame limits. Bellatrix raised the limit because an execution payload's `transactions` "can validly exceed" 1 MiB: a block of about 30 million gas "filled entirely with data at a cost of 16 gas per byte can create a valid `ExecutionPayload` of ~2 MiB".
- *Otherwise.* With (a), a valid ~2 MiB block would be rejected by every node and the chain would stall on it. With (c) or larger, each node would accept larger amplified messages: a block "cannot be fully verified synchronously as part of gossipsub validity checks", so "invalid messages signed by a validator may be amplified by the network".
- *Status.* Mainnet: 1 MiB since genesis (2020-12-01), 10 MiB since Bellatrix (2022-09-06), one constant since 2025-01-09. Gloas adds per-type limits (specified, not on mainnet).

**14. Keep RLP on the execution layer, for now** ([Chapter 3](03-encodings.md))

- *Question.* Once the consensus layer had SSZ with Merkle proofs, should the execution layer move its wire protocol and its data structures to SSZ too? Open since at least 2023 (EIP-6404).
- *Choice.* In practice (a) plus (c). No specification in the sources states a decision against (b); the EIPs are Draft or Stagnant and none is scheduled.
- *Otherwise.* With (b), receipts and transactions would get stable field proofs, which light clients and zero-knowledge provers want, and a node would need one encoding instead of two. The EIPs also give transactions a place for new signature schemes: EIP-6404 and EIP-6493 were cited in the August 2025 discussion of post-quantum transaction signatures (Chapter 39).
- *Status.* RLP: Mainnet since 2015. EIP-6404 to EIP-7807: Specified (Draft EIPs), not scheduled; EIP-7919 Stagnant. EIP-8178: Specified (Draft). Progressive SSZ types: Scheduled with Gloas (Glamsterdam) on the consensus layer.


### Chapter 4. Finding peers: overlays, Kademlia, Sybil and eclipse

**15. How a new node finds its first peers** ([Chapter 4](04-finding-peers.md))

- *Question.* What does a node that knows nobody contact first? This had to be decided for Frontier in 2015, and again when DNS lists were added in 2018-2019.
- *Choice.* Clients ship (a), and most execution clients also use (c). EIP-1459 gives its reasons: DNS is "a low-latency protocol that is pretty much guaranteed to be available", one signature authenticates the whole tree, and resolvers can block but not corrupt it.
- *Otherwise.* With (b), the server would choose every node's peers forever, not only the first few, so one compromise would eclipse every new node; it would also be one machine to block. With (a) alone, a node whose bootnodes are offline or blocked cannot join: the DNS list is a second path that uses different infrastructure.
- *Status.* Mainnet: bootnodes since Frontier (July 2015); DNS lists deployed in geth since 2019-2020. On 23 December 2026 Besu, Erigon, Nethermind and Reth also ship the address of a list; Nimbus does not use them.

**16. Keep old live entries instead of replacing them with new ones** ([Chapter 4](04-finding-peers.md))

- *Question.* When a k-bucket is full and a new node appears, which one stays? Inherited from Kademlia (2002) by discv4 (2015) and discv5.
- *Choice.* (b). Old nodes are more likely to stay online (the Gnutella data in the paper), and an attacker cannot flush a table by creating new identities.
- *Otherwise.* With (a), the newest contacts always win, so an attacker who sends a stream of fresh identities owns every full bucket within minutes. The experiment shows the flip side of (b): keep-old protects whoever arrived *first*.
- *Status.* Mainnet since 2015 (discv4); discv5 guidance since 2020.

**17. A discovery-only DHT instead of a general-purpose DHT** ([Chapter 4](04-finding-peers.md))

- *Question.* Should the DHT that every node runs also store data, or only node records? Asked when devp2p was designed (2014-2015), again when the beacon chain chose its stack (2018-2020), and again when Portal wanted a data DHT (2020-2021).
- *Choice.* (a). The consensus specification rejects (b) for the beacon network because content routing and storage are "irrelevant in this context" and because a shared discovery network with the execution layer gives an "additive effect on network size".
- *Otherwise.* With (b) or (c), every node would store and serve other people's data, which costs disk and bandwidth that home nodes may not have (constraint 2 of Chapter 1), and the DHT would become a place where attackers can place or withhold content, not only addresses. The storage attacks of S/Kademlia's threat model would all apply.
- *Status.* Mainnet: discovery-only since 2015 (execution layer) and 2020 (consensus layer).

**18. A Kademlia-like discovery instead of address gossip or a central server** ([Chapter 4](04-finding-peers.md))

- *Question.* How do nodes keep learning about each other after the first contact? Decided in 2014-2015 for devp2p, confirmed for discv5 (designed 2017-2020).
- *Choice.* (c). The discv4 specification: Kademlia "is an efficient way to organize a distributed index of nodes and yields a topology of low diameter".
- *Otherwise.* With (a), see Section 4.1: one point of failure and of control. With (b), a node could not search for a node ID or a region of the key space, and the network could not be crawled as easily.
- *Status.* Mainnet: discv4 since July 2015, discv5 on the consensus layer since December 2020 and on by default in the major execution clients by October 2026.

**19. Node ID = hash of a freely generated public key** ([Chapter 4](04-finding-peers.md))

- *Question.* What is a node's identity in discovery, and should creating one cost anything? Fixed in devp2p (2014-2015) and kept in discv5.
- *Choice.* (a). One key serves discovery, the encrypted transport and the signed node record, on the same curve as Ethereum accounts, with no authority (Chapter 2).
- *Otherwise.* With (b) at a difficulty a phone can afford, the 272 IDs of the 2018 attack cost about half an hour more on a laptop (the example above): an annoyance, not a barrier. With (c), every household or office with one public address could run only one node, and an attacker could block a victim by registering identities for the victim's own IP (the discv5 rationale lists this as an attack, 1.2.9).
- *Status.* Mainnet since 2015, unchanged in 2026. Only the "v4" (secp256k1) identity scheme is deployed.

**20. Keep Kademlia's public distance metric after the 2018 eclipse attack** ([Chapter 4](04-finding-peers.md))

- *Question.* After Marcus et al., should geth make its bucket placement secret (CM3) and hide its own lookup target (CM4)? Decided for geth 1.8.0 in early 2018.
- *Choice.* (a). The paper reports that the developers "decided to preserve this feature" because CM3 and CM4 "eliminate the public distance metric that Kademlia leverages", which they wanted to keep available for future versions of the protocol.
- *Otherwise.* With (b), mined IDs would lose their aim: an attacker would have to generate IDs at random and would get the fair share of Table 4.4, not the 40 % to 100 % of Sections 4.9.1 and 4.9.2. But lookups, enumeration and resolving a node ID would stop working through that table, and later features that use the key space (subnet search by node ID, topic discovery, Portal) would have had no base.
- *Status.* Mainnet: public metric kept since 2018 and in discv5.

**21. Limit entries per IP subnet instead of binding one key to one IP** ([Chapter 4](04-finding-peers.md))

- *Question.* How can a node stop one attacker from holding many table entries, when IDs are free? Decided for geth 1.8.0 (2018) and written into the discv5 guidance.
- *Choice.* (b). The discv5 rationale: these limits "significantly increase the number of hosts an attacker must control to overtake the routing table.
- *Otherwise.* With (a), a household or office with two nodes behind one router would lose one of them, and the attack of rationale item 1.2.9 would be possible. With (d), Table 4.7 shows the result: the whole table for two IP addresses.
- *Status.* Mainnet: in geth since 1.8.0 (February 2018); recommended in the discv5 rationale.


### Chapter 5. Spreading messages: flooding, gossip, trees, coding

**22. Push full objects on the consensus layer, not hashes** ([Chapter 5](05-spreading-messages.md))

- *Question.* When the beacon chain network was designed (2018-2020), should blocks and attestations be pushed in full through the mesh, or announced by hash and pulled, as the execution layer did for transactions?
- *Choice.* Option (a). The consensus specification's rationale says: "Entire objects should be sent to get the greatest propagation speeds.
- *Otherwise.* With (b), every hop would cost three link delays: in the simulator, 2.7 times the mesh's time at 1 kB, for a saving of about 7.7 kB per node per attestation. With (c), the 2020 evaluation measured the weakness under Sybil attack (p99 8 s against 141 ms).
- *Status.* Mainnet since beacon chain genesis (2020-12-01). The execution layer's announce-and-fetch for transactions: mainnet since eth/65 (2020).

**23. Flood hash announcements instead of reconciling sets (execution layer)** ([Chapter 5](05-spreading-messages.md))

- *Question.* How should execution-layer nodes tell each other which transactions they have?
- *Choice.* Option (a), since eth/65. It is simple to specify and implement in every client, and it is fast: a hash moves one hop per link delay.
- *Otherwise.* Bitcoin's numbers show the size of the prize and the price: about 40 % of total node bandwidth saved for about 2.6 s of extra latency (3.15 s to 5.75 s in simulation). In a 12-second slot with builders competing for fresh transactions, 2.6 s is a large share of the budget.
- *Status.* (a) Mainnet since eth/65 (2020). Erlay (BIP330) is a Draft in Bitcoin; set reconciliation in Ethereum is research only.

**24. Erasure-code blob data, gossip blocks whole** ([Chapter 5](05-spreading-messages.md))

- *Question.* Where should Ethereum use coding: for the availability of large data, for the speed of block broadcast, or both?
- *Choice.* Option (b) since Fulu. Blob data is where the bytes are, and coding there buys something that no gossip trick can: a node can be convinced that the data is available without downloading all of it (Chapter 23).
- *Otherwise.* With (a), every node would have to download every blob in full, which ties blob capacity to the weakest home uplink. With (c), the simulator suggests a gain mainly for large messages on slow links (2 MB, all home: 2.3 s for RLNC against 12.4 s for the mesh with `IDONTWANT`) and a loss for small ones; the price is chunk authentication, more control messages, and for RLNC a patent problem.
- *Status.* Reed-Solomon columns (PeerDAS): mainnet since Fulu (2025-12-03). Coded block broadcast: proposed (ethresear.ch 21370, 2025; ethp2p, which two lean clients ran as an extra transport in July 2026; Chapter 33). An open draft pull request of November 2026 adds Reed-Solomon coding to the payload chunks of EIP-8411 (Chapter 35, Section 35.13.2).

**25. Mesh gossip instead of flooding, a tree, or stake-weighted broadcast** ([Chapter 5](05-spreading-messages.md))

- *Question.* When the beacon chain network was designed (2018-2020), how should blocks and votes reach every node?
- *Choice.* Option (e), gossipsub v1.1 with D = 8, `D_low` 6, `D_high` 12, heartbeat 0.7 s. It needs no identity and no stake table, so it fits a permissionless network of home nodes and hides which node runs which validator.
- *Otherwise.* (a) In the same evaluation, emulated Bitcoin-style flooding had a p99 of 3 s and 1.8-3.2 million duplicates against 153,000-223,000 for gossipsub; in our simulator, flooding a 2 MB message among home nodes took 82.9 s. (b) A plain tree loses about half the network when 20 % of the nodes are silent (Section 5.4).
- *Status.* Mainnet on the consensus layer since beacon chain genesis (2020-12-01). Gossipsub v1.2 implemented but not mandated; coded broadcast proposed (Chapters 20 and 33).


### Chapter 6. Transports and secure channels

**26. 0-RTT resumption on peer-to-peer connections** ([Chapter 6](06-transports-and-secure-channels.md))

- *Question.* Should Ethereum nodes that reconnect to a known peer use TLS 1.3 session resumption and 0-RTT data, to send a message before the handshake completes? Raised in libp2p and ethp2p discussions in 2025-2026.
- *Choice.* No consensus-specs text addresses resumption, so libp2p clients follow their libraries. The ethp2p transport specification (Chapter 32) chose (a) explicitly: an endpoint "MUST NOT enable session tickets, resumption or 0-RTT, so every connection runs the full certificate check." The identity of the peer is the reason: in these stacks the peer's identity is proven by its certificate in each handshake (Section 6.6.4), ...
- *Otherwise.* With (c), a reconnecting node would save one RTT: about 100 ms within Europe and 300-400 ms between continents, on every reconnection. The cost would be replayable first messages without forward secrecy, a resumption secret to store per peer, and a second authentication path that every client must implement correctly.
- *Status.* Under debate. ethp2p: Specified as forbidden (2026). libp2p consensus clients: no Ethereum rule; not required by any specification as of December 2026.

**27. Streams or datagrams for small urgent gossip** ([Chapter 6](06-transports-and-secure-channels.md))

- *Question.* Should votes and other small, redundant gossip messages travel on reliable QUIC streams, as all Ethereum gossip does today, or in unreliable QUIC datagrams? Raised in post-quantum networking research in 2025-2026, because post-quantum signatures make each vote one or two packets (Chapter 28).
- *Choice.* None yet. Streams are what gossipsub and every client implement.
- *Otherwise.* With (b) the simulation above suggests up to about 300 ms less delay at the p95 milestone under 1% loss with BBR, which is a large part of an 800 ms interval in lean consensus (Chapter 29). The costs: a message that does not fit one packet needs a fallback; a lost copy is not repaired, so the gossip protocol's redundancy must cover it; and every client must implement a second delivery path.
- *Status.* Proposed (research and simulation, 2026). Not specified for the beacon chain or lean consensus as of November 2026.

**28. Encrypt peer-to-peer traffic at all** ([Chapter 6](06-transports-and-secure-channels.md))

- *Question.* Should connections between nodes of a public blockchain be encrypted and authenticated, when the data they carry is public anyway? Decided separately by each stack: devp2p in 2014-2015, the beacon chain in 2019, Bitcoin much later with BIP324.
- *Choice.* (c). The consensus rationale gives the properties: authentication, confidentiality, integrity and, depending on the mechanism, forward secrecy, "useful for privacy, safety, and censorship resistance".
- *Otherwise.* With (a), Mallory on the path could impersonate any node, rewrite unsigned messages and drop chosen announcements without detection. Peer scores would attach to IP addresses rather than keys.
- *Status.* Mainnet: RLPx since Frontier (30 July 2015); Noise on the beacon chain since genesis (December 2020); TLS 1.3 on QUIC, the primary consensus transport since 6 July 2026.

**29. Authenticate every connection to a node key, or encrypt without authentication** ([Chapter 6](06-transports-and-secure-channels.md))

- *Question.* Should the secure channel prove the peer's long-term identity in every handshake, or only encrypt and leave identity to other mechanisms?
- *Choice.* Ethereum chose (a), because its node identity is used everywhere above the transport: discovery tables, node records, peer scoring. Bitcoin chose (b) and explained why in BIP324: "Due to Bitcoin's permissionless nature, authentication will always be restricted to specific scenarios", so it "should be addressed separately (if desired)".
- *Otherwise.* With (b), an Ethereum handshake would reveal nothing to an observer: BIP324 sends a 64-byte ElligatorSwift-encoded key that looks like random bytes, followed by up to 4,095 bytes of random "garbage", so even the first message has no fixed size. Ethereum's handshakes are recognisable.
- *Status.* (a) Mainnet on both Ethereum layers. (b) Deployed in Bitcoin; not considered for Ethereum in the sources.

**30. A fixed cipher suite, or negotiated algorithms** ([Chapter 6](06-transports-and-secure-channels.md))

- *Question.* Should a handshake fix its algorithms, or let the peers negotiate them in each handshake? Decided for RLPx in 2014-2015 and for libp2p Noise in 2019-2020; TLS 1.3 arrived with QUIC.
- *Choice.* Both stacks chose (a) where they could. libp2p fixed one suite because negotiation is "a huge source of incidental complexity" (Chapter 17), and a fixed suite cannot be downgraded. On QUIC, Ethereum took TLS 1.3 because QUIC requires it, not because negotiation was wanted.
- *Otherwise.* The post-quantum transition is the clearest test. TLS libraries added the hybrid group X25519MLKEM768, and consensus clients on QUIC started to use it with no change to any Ethereum specification (Section 6.10).
- *Status.* Mainnet: fixed suites in RLPx (since 2015) and Noise (since December 2020); negotiation in TLS 1.3 on QUIC (primary consensus transport since 6 July 2026).

**31. QUIC as the primary consensus transport, and why TCP stays** ([Chapter 6](06-transports-and-secure-channels.md))

- *Question.* Which transport should consensus clients prefer, and should TCP remain? The multiplexer problem forced the question: libp2p deprecated mplex, yamux never became mandatory in every client, and in 2024 the clients agreed "to move straight to QUIC" instead of migrating to yamux. Decided on 6 July 2026.
- *Choice.* (b), by consensus-specs PR #5330. The new rationale names exactly the properties of this chapter: "native stream multiplexing, built-in TLS 1.3 security, lower connection-establishment latency (including 0-RTT), and superior NAT-traversal properties".
- *Otherwise.* With (a), the consensus layer would keep a multiplexer that its own library maintainers deprecated, plus three negotiation round trips per connection (6 RTT to the first answer, against 3 on QUIC). With (c), the stack would lose a whole column of Figure 6.1 (Noise, mplex, yamux, two negotiations), and the classical-only Noise handshake would disappear from the post-quantum work list (Section 6.10).
- *Status.* Mainnet specification since 6 July 2026; client defaults differ (Nimbus had not enabled QUIC by default in June 2026; Teku added QUIC in September 2026).

**32. Require public reachability instead of relays and hole punching** ([Chapter 6](06-transports-and-secure-channels.md))

- *Question.* How should nodes behind NAT take part: by making themselves reachable, or with help from the network (relays, coordinated hole punching, dial-back tests)? Decided in the consensus specification of 2019-2020; unchanged since.
- *Choice.* (a). A relay is a third party on the path of time-critical messages: it adds a hop and its latency, it must be trusted to forward, it concentrates traffic, and someone must pay for its bandwidth.
- *Otherwise.* With (b), the home node in Lisbon could accept peers through a relay and often upgrade them to direct connections, so the inbound load of Section 6.9.1 would spread more evenly. But each relayed gossip message would take an extra hop, relays would see the traffic pattern of every node behind them, and an attacker who runs many cheap relays would gain a position on many paths, which is the start of an eclipse attack ...
- *Status.* Mainnet rule since genesis (December 2020); "will be specifically re-examined soon" in the text; discv5 hole punching Proposed (discv5 v5.2 branch) as of December 2026.


### Chapter 7. Consensus basics for network engineers

**33. A fixed slot clock as the delay bound** ([Chapter 7](07-consensus-basics.md))

- *Question.* How should validators know when to stop waiting and act? Decided for the beacon chain in the Gasper design (2017-2020), with the slot length revisited in 2025-2026.
- *Choice.* Option (a), with 12-second slots. A fixed clock lets the chain keep growing when many validators are silent (Section 7.5), because nobody waits for a quorum before the next block, and it makes every validator's work predictable.
- *Otherwise.* With (b) the chain would advance at network speed when everyone is online, but stop whenever a quorum is missing (Section 7.5). With a 6-second slot (EIP-7782) the 4-second vote window would shrink to about 2 seconds, and the slow path of Section 7.3.2 (2.4 s) would miss it.
- *Status.* Mainnet since 1 December 2020 with 12-second slots (today written `SLOT_DURATION_MS = 12000`). The Gloas fork, the consensus half of Glamsterdam, moves the vote deadline to 25 % of the slot (`ATTESTATION_DUE_BPS_GLOAS = 2500`, 3 s). It is Scheduled: it runs on the test networks Sepolia (since 6 October 2026) and Hoodi (since 15 December 2026), and it starts on mainnet on 26 January 2027. Quick slots (EIP-8198, 10 s) are declined for Hegotá, the fork after Glamsterdam. Their champion asked for this on 12 November 2026, to put the resources into the post-quantum work (according to the published call summary). Chapter 16 treats all of this.

**34. A two-thirds quorum for finality** ([Chapter 7](07-consensus-basics.md))

- *Question.* How much stake must sign before a block is final? Decided in the Casper FFG design (2017) and kept in every successor design up to 2026.
- *Choice.* Option (b). It gives the best possible fault tolerance in the partially synchronous model, fewer than one third faulty for both safety and liveness, and two conflicting decisions need an overlap of one third that can be punished (Section 7.7).
- *Otherwise.* With (a), two quorums could overlap only in the attacker, so a small equivocating group could finalise two histories (Section 7.4.1). With (c) and q = 80 %, safety needs 2q - n = 60 % > f, so it survives fewer than 60 % faulty, but liveness needs q ≤ n - f, so more than 20 % of the stake offline stops finality.
- *Status.* Mainnet since 1 December 2020 (Casper FFG). The decoupled-consensus drafts of 2026 keep two thirds.

**35. Dynamic availability plus finality instead of a pure BFT chain that halts** ([Chapter 7](07-consensus-basics.md))

- *Question.* When many validators are silent, should the chain stop to protect safety, or continue and protect liveness? Decided in the Casper and Gasper research of 2017-2020; restated as a strict requirement for all successor designs in 2026.
- *Choice.* Option (c). The dilemma (Neu, Tas and Tse, 2020) shows that a chain that must never stop *and* must offer irreversible finality needs two layers, and a chain run by hundreds of thousands of validators, many at home, will regularly see large parts of the set offline.
- *Otherwise.* With (a), Ethereum would have stopped in the May 2023 incident, when over 90 % of slots still had a block, and at the 33 % participation that real outages have reached. It would have gained finality in seconds instead of about 13 minutes, and a simpler protocol.
- *Status.* Mainnet since 1 December 2020 (Gasper: LMD-GHOST plus Casper FFG, Chapters 14-15). Neu, Tas and Tse also found an attack on Gasper, so LMD-GHOST "cannot be *proven* dynamically available" (Zanolini). The post-quantum design that is Scheduled, PQ Orbit in the Izar fork, keeps both layers of Gasper and changes who votes (Section 31.6). Decoupled consensus would keep two layers and replace the available chain. It is a research line, Specified in draft branches (its post-quantum version is PQ-DC) and not scheduled (Section 31.5). Chapter 15 treats the finality gadget in full.

**36. Finality signed by the whole validator set, so that safety is accountable** ([Chapter 7](07-consensus-basics.md))

- *Question.* Which validators must sign for finality? Decided with Casper FFG (2017) and Gasper (2020); debated again in 2023-2026 because of the signature load.
- *Choice.* Option (b). Vitalik Buterin explained why (a) is not enough in "Sticking to 8192 signatures per slot post-SSF" (ethresear.ch, end of 2023): a committee "does not provide accountability".
- *Otherwise.* With (a) and a committee of about 1,000, a finality reversion would expose only the committee members' stake. With (c) the cost of an attack would fall but stay large: Buterin put the cost under (b) at "around 9 million ETH" at the time and argued that "1-2 million ETH should be totally sufficient".
- *Status.* Mainnet since 1 December 2020. For the Izar fork the choice changes to option (c): PQ Orbit (EIP-8558, Scheduled on 22 December 2026, no date) lets a core of at most 7,168 validators with the largest balances decide finality, because the whole post-quantum signatures of everybody do not fit into the blocks. One third of the voting stake then falls from about 14 to about 9 million ETH in the middle scenario of its authors (ACDC #194, 00:31:41). Section 31.6 describes the design.

**37. Proof-of-stake with a very large validator set and a low minimum stake** ([Chapter 7](07-consensus-basics.md))

- *Question.* How many validators should vote, and how much stake should one validator need? Decided for the beacon chain launch (2020); reopened in 2023-2026.
- *Choice.* Option (b), for decentralisation and accountability: individuals can stake directly, and an attack exposes the stake of everyone who signs (Section 7.7). BLS aggregation made the message load affordable.
- *Otherwise.* With (a) every validator could send its vote directly to every other, finality in seconds would be easy, and post-quantum signatures would be a small problem; but staking would be closed to most individuals. With (c) a slot would carry at most 4,096 votes instead of about 24,600, and Buterin argued it would make even "boring long-existing signature schemes like Winternitz viable"; the price is a divide between large ...
- *Status.* Mainnet since 1 December 2020. Since the Electra fork (7 May 2025) a validator may hold up to 2,048 ETH (`MAX_EFFECTIVE_BALANCE_ELECTRA`, EIP-7251), and operators merge validators step by step (Chapter 14). The Izar fork (Scheduled, no date) raises the maximum to 8,192 ETH (EIP-8561) and adds a cap and a rotation: at most 8,192 validators vote per epoch, 7,168 fixed large ones and 1,024 drawn from the others (PQ Orbit).


## Part II - The execution-layer network


### Chapter 8. Discovery on the execution layer: discv4, ENR, DNS, discv5

**38. UDP for discovery** ([Chapter 8](08-el-discovery.md))

- *Question.* Which transport should carry discovery messages? Decided for discv4 in 2014-2015 and confirmed for discv5 (2017-2020).
- *Choice.* (b). The discv5 rationale (Felix Lange) gives four reasons.
- *Otherwise.* With (a), each node would hold hundreds of idle TCP connections or open many per second; a 7-round lookup would add about 0.7 s of handshakes at 100 ms round-trip time. With (c), two nodes with no common transport could not talk, and the network would split into islands.
- *Status.* Mainnet since 2015 (discv4) and 2020 (discv5).

**39. The endpoint proof (bonding)** ([Chapter 8](08-el-discovery.md))

- *Question.* How does a UDP discovery node avoid becoming an amplifier for spoofed requests? Settled in the discv4 design (2015).
- *Choice.* (b). The geth source names the threat: a "malicious actor would send a findnode request with the IP address and UDP port of the target as the source address", and the neighbors packet "is a much bigger packet than findnode".
- *Otherwise.* With (a), every discv4 node would be an amplifier with a factor of about 8.7 (171 bytes in, 1,482 bytes out). With (c), a node could return only one or two neighbours per request and lookups would need many more round trips.
- *Status.* Mainnet since 2015 in discv4; replaced in discv5.

**40. The ENR as a signed, versioned, size-limited, extensible record** ([Chapter 8](08-el-discovery.md))

- *Question.* How should nodes describe themselves to each other? Decided in EIP-778 (2017) by Felix Lange.
- *Choice.* (c). The signature means that "any node's information is either available in the exact form it was published or not at all" (discv5 rationale).
- *Otherwise.* With (a), every relayed address could be falsified, and chain filtering would need a TCP connection per candidate (Section 8.4.4). With (b), each new field (the fork ID in 2019, subnet bitfields in 2020, custody counts in 2025) would have needed a new record version.
- *Status.* Mainnet since 2019 (discv4 EIP-868, October 2019) and in discv5 from its start; only the "v4" scheme exists in December 2026; issue #294 proposes another (Section 8.12).

**41. The fork ID in the node record** ([Chapter 8](08-el-discovery.md))

- *Question.* Can a node reject peers of another chain *before* it connects to them, and how much record space may that cost? Decided in EIP-2124 (May 2019); the `eth` ENR entry followed.
- *Choice.* (d). The authors: "the discovery protocol's total space allowance for all ENR entries is 300 bytes", so the hash is cut to 4 bytes, which "is more than enough for arbitrarily many Ethereum networks from a (practical) collision perspective".
- *Otherwise.* With (a), each wrong candidate costs a TCP handshake, an RLPx handshake (about 800 bytes and several elliptic-curve operations, Chapter 9) and a `Status` exchange before rejection; on a small testnet most dials would be wasted. With (b), mainnet's 18 listed forks at 8 bytes each plus a 32-byte genesis hash would take about 180 bytes, more than half of the record.
- *Status.* Mainnet since 2019 (EIP-2124 Final; timestamps added by EIP-6122).

**42. Signed node lists in DNS as a second bootstrap source** ([Chapter 8](08-el-discovery.md))

- *Question.* How does a new node get a large, fresh set of first contacts, even when UDP discovery is blocked? Decided in EIP-1459 (2018), deployed in geth in 2019-2020.
- *Choice.* (c). DNS "is a low-latency protocol that is pretty much guaranteed to be available"; it works where UDP to arbitrary ports does not; resolvers cache it; one signature over a Merkle root covers any number of records; links allow several operators.
- *Otherwise.* With (a) alone, a dozen bootnodes are the only entry point and a target for denial of service. With (b) alone, a node behind a UDP-blocking firewall cannot join.
- *Status.* Mainnet: on 23 December 2026 Geth, Besu, Erigon, Nethermind and Reth ship addresses of the lists published at ethdisco.net; Nimbus does not use them. EIP status Stagnant; kept as a fallback (July-August 2026).

**43. A masked header with an explicit protocol identifier (v5.1)** ([Chapter 8](08-el-discovery.md))

- *Question.* How should a discv5 packet identify itself and its type, given the type-confusion bug of v5.0 and the wish to share a UDP port with other protocols? Proposed by Felix Lange on 2020-05-20 (issue #152), merged on 2020-10-07.
- *Choice.* (c). The explicit flag fixed the type confusion.
- *Otherwise.* With (a), the type-confusion bug stays and a static byte matcher can recognise every packet (Lange published one, `isWhoareyou(p)`). With (b), a firewall vendor could block discovery for every Ethereum node with one rule on bytes 16 to 23.
- *Status.* Mainnet: the v5.1 format is the only discv5 format in use, on both layers.

**44. Encrypted sessions instead of signed packets** ([Chapter 8](08-el-discovery.md))

- *Question.* How should discv5 authenticate packets and stop replay and amplification? Settled in the discv5 design (2018-2020).
- *Choice.* (c). The rationale: "traffic amplification, replay and packet authentication could all be solved by introducing a real encryption scheme." The handshake "costs as much to create as it costs to verify and cannot be replayed", so it does not give attackers cheap CPU work, and after it each packet costs 2 µs instead of 170 µs.
- *Otherwise.* With (a), a FINDNODE to an unknown node would keep costing seven packets, each with a signature recovery (1.2 ms of crypto on each side, Section 8.3.4); replay would still depend on clocks; and passive observers would still see every query. With (b), nothing would be authenticated.
- *Status.* Mainnet since 2020 (consensus layer) and 2024-2026 (execution layer).

**45. FINDNODE by distance instead of by target** ([Chapter 8](08-el-discovery.md))

- *Question.* What should a lookup request contain? Debated in network-specs issue #141 in March 2020, after a simulation found discv5's FINDNODE slower than discv4's.
- *Choice.* (c). Felix Lange: "If the FINDNODE message contains the lookup target directly (like in discv4), an attacker node can return nodes which are very close to the target and make the lookup terminate early with a chosen result.
- *Otherwise.* With (a), a responder's answer cannot be checked, and the eclipse attacks of Chapter 4 can end lookups with chosen IDs. (a) is a little more precise without churn and less precise with stale entries; hops, rounds and messages are almost the same (Chapter 4, Section 4.5.4, from the `kademlia-sim` experiment).
- *Status.* Mainnet since v5.1 (2020).

**46. Topic advertisement - postponed, removed, re-specified** ([Chapter 8](08-el-discovery.md))

- *Question.* Should discv5 let nodes find peers by service, and how? Open since 2017; current answer merged on 2026-06-15.
- *Choice.* For six years, in practice, (b): no topic design was good enough, and the consensus layer could live with ENR bitfields. In 2026, (e) was specified, because it keeps the security of a large shared network, spreads advertisements over registrars at all distances instead of at the few nodes nearest the topic, and bounds registrar storage.
- *Otherwise.* With (a), a 100-node light-client network could be eclipsed by an attacker with modest resources. With (c), an attacker who mines 16 IDs next to a topic ID owns that topic; by the arithmetic of Chapter 4 (Section 4.9.1), 16 IDs at depth 16 cost about 2.1 million hashes, about one minute on a laptop.
- *Status.* The 2019 design: abandoned (never deployed; removed in the v5.2 branch in 2023). TopDisc: specified (June 2026), in no released client on 23 December 2026; open PR #338 proposes a revision (Chapter 46). Nethermind offered to test it with `topic = keccak(rlp([fork_hash, fork_next]))`. Open issues: `δ`, an ENR key named `ng` in the theory document but `topic-discovery` in the registered entry, and message types 0x07/0x08 that collide with the hole-punching messages of the unmerged discv5.2 draft.

**47. A new protocol beside discv4, and a long overlap** ([Chapter 8](08-el-discovery.md))

- *Question.* How do you move a running network to a new discovery protocol? Open from 2019 to today.
- *Choice.* (b). Points 1, 2, 3, 5, 6 and 7 of Section 8.3.6 cannot be fixed in place.
- *Otherwise.* (a) would have left the clock problem, the fragile bonding and plaintext in place forever. (c) would have coupled a networking change to the fork schedule and to the slowest client; one missing implementation could have delayed a fork, or a fork could have split discovery.
- *Status.* Mainnet: both protocols run; discv5 is on by default in all major clients (Besu since v26.10.0). Turning discv4 off by default is under debate; the specification index already calls discv4 "the legacy discovery protocol of the execution layer".


### Chapter 9. RLPx: the devp2p transport

**48. A custom handshake instead of TLS (2014-2015)** ([Chapter 9](09-rlpx.md))

- *Question.* How should execution clients encrypt and authenticate their TCP connections, at a time when every peer identity was a bare secp256k1 key with no certificate?
- *Choice.* Option (c). *Documented:* the RLPx specification dates from 2014 (Alex Leverington); it builds the handshake on ECIES to the secp256k1 node key; the same key signs discovery packets and, later, ENRs (Chapter 8). *Not documented:* the reasoning. We found no decision record or rationale from 2014-2015, and `rlpx.md` does not mention TLS at all. *Our reconstruction from the design itself:* the main requirement seems to ...
- *Otherwise.* With (a), Ethereum would have no peer authentication: Mallory on the path could impersonate any node and rewrite messages, and any reputation a node keeps about its peers would mean little. With (b), every client would have to wrap its node key into a self-signed certificate and check a custom binding, because no certificate authority vouches for node IDs. libp2p later did exactly this with a certificate extension ...
- *Status.* Mainnet since Frontier (30 July 2015); its cryptography is unchanged since then (EIP-8 changed only the encoding).

**49. Forward compatibility by Postel's law (EIP-8)** ([Chapter 9](09-rlpx.md))

- *Question.* How can a network of independent clients change its wire protocols without a flag day, when old clients disconnect anything they do not recognise? Decided for Homestead, 2015-2016.
- *Choice.* Option (c), proposed by Felix Lange in EIP-8. The argument of the EIP: as long as newer versions stay backwards-compatible, a newer node can "simply send a packet with higher version and possibly additional list elements"; an older node "will blindly assume that the remote end is backwards-compatible".
- *Otherwise.* With (a), every later change in this book, from Snappy (EIP-706) to new `eth` versions, would have needed all clients to switch at the same moment, and a node that missed the switch would lose all peers. With (b), the next change would have hit the same wall, because the fixed-size packet left no room.
- *Status.* Final; Mainnet since Homestead. All later devp2p upgrades deploy by adding list elements.

**50. Protect frames with AES-CTR and a running Keccak MAC** ([Chapter 9](09-rlpx.md))

- *Question.* How to encrypt and authenticate each message after the handshake (2014).
- *Choice.* Option (c). The sources record no rationale.
- *Otherwise.* With (a), each frame would carry one 16-byte tag instead of two (16 bytes saved per frame), implementations could use audited library code, and the keystream reuse of 9.7.3 could not happen, because GCM requires a unique nonce per key. With (b), the design would also be standard and the two-direction flaw easy to avoid.
- *Status.* Mainnet since 2015; described by the specification as "considered 'broken'" because of the keystream reuse; unchanged as of December 2026.

**51. Multiplex capabilities by message-ID offsets** ([Chapter 9](09-rlpx.md))

- *Question.* How can several application protocols share one RLPx connection (2014-2015)?
- *Choice.* Option (b). It needs no extra bytes and no extra messages: both sides already know both capability lists after `Hello`, so they "are able to form consensus over the composition of message ID space" without talking.
- *Otherwise.* With (a), a message's protocol would be explicit in every frame, and the offset table, with its mistakes above, would not exist; the cost would be one more RLP integer per frame header, which still fits in the 16-byte block. With (c), every capability would need its own TCP connection and its own handshake: with 100 peers and two capabilities, 200 connections instead of 100, each with its own 701 to 899 bytes of ...
- *Status.* Mainnet since 2015. The `capability-id` and `context-id` fields remain zero and are listed under "Known Issues". The QUIC transports of 9.13 give capabilities their own streams.

**52. One ordered stream with whole messages, no stream multiplexer** ([Chapter 9](09-rlpx.md))

- *Question.* Should messages of different capabilities, or different requests, be interleaved on one connection, with flow control per stream?
- *Choice.* Option (a), by default rather than by an explicit decision: the chunked design stalled (EIP-8: discussions "have faltered"), and, between nodes, the later proposals (c) and (d) never got past discussion or draft. Option (a) is the simplest to specify and to implement in many clients.
- *Otherwise.* With (b) or (c), the 10 MiB response above would share the line with small messages, and an announcement would not wait 4.2 s. A multiplexer also brings costs: per-stream windows, more state and more code.
- *Status.* Mainnet since 2015; a QUIC transport between nodes with named streams is an open draft (network-specs PR #340).

**53. Compress at the devp2p layer, with Snappy** ([Chapter 9](09-rlpx.md))

- *Question.* How to cut the bandwidth of initial sync and normal operation (2017)?
- *Choice.* Option (c), with a 16 MiB limit on the decompressed size. Doing it at the devp2p level "would enable compression for all sub-protocols (eth, les, bzz) seamlessly".
- *Otherwise.* With (a), each of the four protocols of 2017 would have needed its own EIP and its own rollout, and a forgotten one would still waste up to 60-80 % of its traffic. On the other hand, (a) could skip compression for data that does not compress, such as hashes and signatures; (c) compresses everything, and EIP-706 notes that Snappy "usually detects" incompressible data and stores it as literals.
- *Status.* Final; Mainnet since 2017 (`p2p` version 5).

**54. Patch RLPx, replace it, or leave it alone** ([Chapter 9](09-rlpx.md))

- *Question.* What to do with a transport whose encryption is documented as "broken" (repeatedly asked since about 2019, still open in December 2026)?
- *Choice.* So far (c). The sources give no explicit decision; the arguments above (public content, the cost of coordinating all clients, other priorities) are the inferred reasons.
- *Otherwise.* A patch (a) in, say, 2019 would have removed the keystream flaw with a small change negotiated in `Hello`, but it would have left multiplexing, browser access and the post-quantum problem untouched. A replacement (b) by TLS 1.3 or QUIC would today give execution clients the hybrid X25519MLKEM768 key exchange that consensus-layer QUIC connections already negotiate when both sides support it (Chapter 38), at the cost ...
- *Status.* Under debate. RLPx v5 is Mainnet. WebTransport for browsers is Specified (PR #276, merged 8 December 2026). QUIC between nodes is Proposed (PR #340, open on 23 December 2026). No EIP.


### Chapter 10. The `eth` protocol, version by version

**55. The fork ID in the `eth` handshake** ([Chapter 10](10-eth-protocol.md))

- *Question.* How do two nodes find out, before they waste resources, that they follow different fork rules? Decided in 2019 for eth/64 (EIP-2364, building on EIP-2124).
- *Choice.* (c). Discovery filtering is cheaper, because it avoids a TCP connection and an RLPx handshake.
- *Otherwise.* With (a), a node that missed an upgrade keeps its connections until the first block it cannot validate; it occupies peer slots of upgraded nodes, and they must detect the split by failed imports, which costs execution time. EIP-2364 names the macro effect: keeping incompatible nodes apart "ensures that disjoint clusters retain more resources for maintaining their own chain".
- *Status.* Mainnet since eth/64 (November 2019); timestamps for post-Merge forks added by EIP-6122.

**56. Announce-then-fetch for transactions** ([Chapter 10](10-eth-protocol.md))

- *Question.* How should a node pass a new transaction to its peers without sending the same bytes over every link? Decided in January 2020 (eth/65, EIP-2464).
- *Choice.* (c), with (b) added later for large transactions. EIP-2464 argues from the block design: the square-root push reaches the well-connected nodes, and the announcements cross degenerate topologies.
- *Otherwise.* With (a), every node uploads each transaction about N times; with 50 peers and the 500-byte example above, that is about 4.6 times the bytes of (c), and a new connection still costs megabytes of pool exchange. With (b) everywhere, each hop costs at least one extra round trip: with the 50-100 ms links of the reference network and several hops, a transaction would reach a builder hundreds of milliseconds later.
- *Status.* Mainnet since eth/65 (2020). Chapter 11 explains the fetch scheduling that clients built on top.

**57. Request IDs in every request/response pair** ([Chapter 10](10-eth-protocol.md))

- *Question.* How does a node match responses to requests on one connection? Decided in 2020-2021 (eth/66, EIP-2481).
- *Choice.* (c): "a single integer per command while at the same time reducing code complexity and improving networking efficiency" (EIP-2481). (d) was rejected because "peers that serve the `les` protocol are much harder to find in the network".
- *Otherwise.* With (a), every client keeps heuristic matching code, and an empty response cannot be attributed at all: a peer that has none of three requested ranges sends three `[]`, and the requester cannot tell which request failed. With (b), a syncing node must wait one round trip per request type: at 100 ms round-trip time, that is at most 10 header requests per second per peer, and pipelining is lost.
- *Status.* Mainnet since eth/66 (April 2021); every request/response message defined since then has an ID.

**58. Removing `GetNodeData`** ([Chapter 10](10-eth-protocol.md))

- *Question.* Should `eth` keep a message that some clients cannot implement efficiently? Decided in March 2022 (eth/67).
- *Choice.* (c). EIP-4938: "some client implementations cannot serve `GetNodeData` requests because they do not store the state in a compatible way.
- *Otherwise.* With (a), a syncing node cannot know in advance which peers will answer; it learns by failed requests, one peer at a time, and the message stays in every client's code. With (b), every client pays for a second index of hundreds of millions of trie nodes only to serve a sync method that the benchmark in the snap/1 text of `snap.md` showed to be about five times slower (10 h 50 min against 2 h 6 min at block ...
- *Status.* Mainnet since eth/67 (2022). The IDs `0x0d`-`0x0e` remain unused in eth/72.

**59. Deprecate block propagation without a version bump** ([Chapter 10](10-eth-protocol.md))

- *Question.* How should `eth` stop carrying blocks at the Merge? Decided in 2021-2022 (EIP-3675); revisited in 2024 during the eth/69 work.
- *Choice.* (b). The Merge was already the largest coordinated change in Ethereum's history; a behaviour rule needed no wire coordination at the fork, and old and new nodes could keep their connections.
- *Otherwise.* With (a), every client would have needed a new `eth` version in the same release as the Merge code, and a node with the wrong version at the transition would have lost its peers at the worst moment. With (c), every later version would have carried a second, unrelated change, which makes reviews and rollouts harder.
- *Status.* Deprecated on mainnet since the Merge (2022-09-15); codes still assigned in eth/72.

**60. Announce the served history range in the handshake** ([Chapter 10](10-eth-protocol.md))

- *Question.* How do peers learn which part of history a node serves, once nodes may drop old blocks? Decided in 2024-2025 (eth/69).
- *Choice.* (d). (a) was withdrawn "because a political decision on history expiry had not been reached at the time" (EIP-7642).
- *Otherwise.* With (b), a client looking for old history learns about each peer by a failed request; with about 100 peers that is up to 100 wasted round trips per search. With (c), nodes could store scattered spans of history (sharded history) and still be found, which (d) cannot express: a range has one start and one end.
- *Status.* (d) Mainnet since Pectra/Fusaka (2025); EIP-7542 Withdrawn; EIP-7639 Stagnant; EIP-7801 Draft.

**61. Drop total difficulty and blooms from the wire** ([Chapter 10](10-eth-protocol.md))

- *Question.* Should the wire keep fields that the consensus no longer uses (`td`) or that no client stores (receipt blooms)? Decided in 2024-2025 (eth/69).
- *Choice.* (c). For `td`, EIP-7642 argues that the remaining use, telling synced from unsynced peers, "can be accomplished with the forkid as well".
- *Otherwise.* With (a), each full-history receipt sync still moves about 530 GB of regenerated blooms (at least 95 GiB after Snappy), and serving nodes still spend CPU to rebuild them. With (b), `Status` keeps a frozen number that every implementer must still parse and that can mislead naive peer-selection code into treating all post-Merge peers as equal.
- *Status.* Mainnet since Pectra/Fusaka (2025).

**62. Paginate receipts with a flag, not with proofs** ([Chapter 10](10-eth-protocol.md))

- *Question.* How can a block's receipts cross several messages and still be verified? Decided in 2025-2026 (eth/70).
- *Choice.* (b). One of the EIP authors replied (2026-02-15) that "the downside of attaching a proof is that it slows down the delivery.
- *Otherwise.* With (a), the limit protects memory: at 200M gas a node would need to accept 24 MiB messages from any peer before validating them, and the next gas increase would push the limit again. With (c), every partial response costs the server a full rebuild of the block's receipt trie; the gain is that a lying peer is caught after the first piece instead of after the last, so (c) would limit unverified buffering better.
- *Status.* Mainnet since Geth v1.17.3 (2026-05-11), whose release notes say eth/70 "is now live on the network": eth/70 needs no fork, so two peers that both offer it use it. The EIP itself is still in Last Call (deadline 2026-11-01); the devp2p text was merged on 2026-03-30; Besu also implements it; it is listed among the Glamsterdam networking EIPs.

**63. BALs in their own messages** ([Chapter 10](10-eth-protocol.md))

- *Question.* How should peers exchange BALs? Discussed from November 2025 to March 2026 (eth/71).
- *Choice.* (c). Against (a), another developer answered that "if it's not served over devp2p, then BALs cannot be used for the removal of snap sync healing phase" (snap/2, Chapter 12).
- *Otherwise.* With (b), a node backfilling 100,000 bodies would also download about 100,000 × 70 KiB ≈ 6.7 GiB of BALs it may not need, and a node keeping full history of bodies would also have to keep BALs forever. With (a), snap/2 could not exist and sync would keep its slow healing phase.
- *Status.* Specified: EIP-8159 Last Call; devp2p text merged 2026-06-04; implemented by several clients; listed among the Glamsterdam networking EIPs. Its messages carry data only after Amsterdam, which runs on the Sepolia testnet (since 6 October 2026) and on Hoodi (since 15 December 2026) and is scheduled on mainnet for 26 January 2027, 14:40:23 UTC.

**64. One growing `eth` versus many small capabilities** ([Chapter 10](10-eth-protocol.md))

- *Question.* When a new feature needs messages, should it extend `eth` with a new version, or become its own capability? Decided case by case since 2015; debated explicitly in 2026.
- *Choice.* A mix. Features that every full node needs went into (a): announcements, request IDs, history ranges, receipt pagination, BALs, cells.
- *Otherwise.* With (c), a peer would have to describe a combination of flags; three binary features already give 2³ = 8 combinations that every client must test against each other, instead of 4 linear versions (eth/69 to eth/72). With (b) for everything, each small feature would need its own handshake or dependence rules, and a session would carry many capabilities.
- *Status.* Linear `eth` plus satellite `snap` on mainnet; `etha` (EIP-7801) Draft; feature flags not proposed as an EIP.

**65. How hard to punish a peer with the wrong fork ID** ([Chapter 10](10-eth-protocol.md))

- *Question.* A peer fails the fork ID check. Should the node only disconnect, wait before trying again, or exclude the peer for good? The specification says only "disconnecting"; each client team decided for itself.
- *Choice.* The clients split. reth states the reason in a code comment: a fork ID mismatch is often temporary, a genesis mismatch never is. Besu's denylist makes the same distinction (`PeerDenylistManager.java` lists the network and genesis reasons, not the fork ID reason), but its code gives no reason.
- *Otherwise.* With (a) everywhere, a stale node may redial as often as the inbound throttle allows: one attempt per 30 s per IP in Geth (K2), so up to 24 × 3,600 / 30 = 2,880 full RLPx handshakes per day per stale node, each one rejected only after `Status`. With (c) everywhere, an operator who upgrades one hour after a fork stays outside the dial lists of the nodes that saw the old fork ID; at a fork, when many operators upgrade ...
- *Status.* Mainnet: client behaviour at the commits of Table 10.4. Not specified.

**66. Check the `vsn` field of `Status`, or ignore it** ([Chapter 10](10-eth-protocol.md))

- *Question.* `Status` repeats the version that `Hello` already negotiated. What should a node do with the copy? Each client decided alone; the specification is silent.
- *Choice.* No common choice. Nethermind gives its reason in a code comment: "The negotiated version, not the one the peer put in its status - that field is unvalidated, so gating on it would let a peer opt out of fork ID validation by claiming an older version".
- *Otherwise.* (a) and (c) are both safe, because neither lets the field steer anything. The unsafe variant is the one nobody chose: reading `vsn` to decide which rules apply.
- *Status.* Mainnet: client behaviour at the commits of Table 10.4. Not specified.

**67. Clamp an oversized message, or treat it as a violation** ([Chapter 10](10-eth-protocol.md))

- *Question.* A request asks for more than the node will serve, or a push carries more items than the node wants to accept. Serve or accept part of it, or disconnect? Decided client by client; the specification speaks only to the responder.
- *Choice.* For responses, the specification chose (a) in 2020. EIP-2464: "the recipient may enforce an arbitrary cap on the reply (size or serving time), which **must not** be considered a protocol violation." It says nothing about punishing the sender of a large message, so clients chose (b) where they judged that no honest client exceeds the number.
- *Otherwise.* With (a) everywhere, Mallory may send 10 MiB announcements of about 317,750 hashes, one after another, and the node parses each one before it drops the excess. With (b), the thresholds must agree, and they do not: an eth/68 announcement of 5,000 hashes is accepted by Nethermind (limit 16,384) and by Geth (no handler limit), but disconnects the sender at Erigon and Besu (limit 4,096).
- *Status.* Mainnet: client behaviour at the commits of Table 10.4. No normative inbound item limit exists (Section 10.17.13).

**68. Disconnect on a late response, or ignore it** ([Chapter 10](10-eth-protocol.md))

- *Question.* A response arrives after the requester's deadline. Is the peer broken, or only slow? Each client team answered for itself; no specification addresses it.
- *Choice.* The clients split. Nethermind states its reason in a code comment: punishing late answers would "decrease number of peers".
- *Otherwise.* A short deadline with disconnection would hit home nodes first. A peer on the Lisbon uplink of 20 Mbit/s needs 10,485,760 × 8 / 20,000,000 ≈ 4.2 s just to transmit one 10 MiB eth/70 `Receipts` response; behind other traffic on a busy day it can pass Nethermind's 10 s request timeout, and a strict client would drop an honest peer for it.
- *Status.* Mainnet: client behaviour at the commits of Table 10.4. Not specified.

**69. Soft limits or hard limits on response size** ([Chapter 10](10-eth-protocol.md))

- *Question.* How large may one response be? Each client decides when it serves; the specification recommends a soft 2 MiB.
- *Choice.* (a) is the specification's recommendation and the majority practice. `execution/eth.md` gives the reason: limiting requests and responses "ensures that concurrent activity, e.g. block synchronization and transaction exchange work smoothly over the same peer connection".
- *Otherwise.* With (b), one response occupies the Lisbon uplink for about 4.2 s, and every transaction announcement on the same connection waits behind it; the requester must also buffer up to 10 MiB per response before it can check anything. The honest advantage of (b) is fewer round trips: 100 MiB of bodies take 10 responses instead of about 50.
- *Status.* Mainnet: (a) in four clients, (b) in Besu, at the commits of Table 10.4.

**70. Push full transactions, or only announce them** ([Chapter 10](10-eth-protocol.md))

- *Question.* When a node relays a transaction, should some peers receive the full body (one hop faster), or should all receive only the hash (fewer duplicate bytes)? Since eth/65 the specification allows both; the five clients chose four different policies.
- *Choice.* The argument for pushing is the one of EIP-2464, restated in Geth PR #29034: the push "ripples through well connected peers very fast and any degenerate part of the network is covered by announcements". Geth added the 4 KiB line in June 2023 (PR #27618).
- *Otherwise.* For a 128 KiB transaction and 50 peers, (a) sends 6 surplus copies, about 768 KiB per relaying node; (b) saves them but adds a request round trip at every hop, plus the fetcher's wait (Chapter 11). (c) sends almost no duplicate bodies, but every hop through a Nethermind node costs an announcement, up to 1 s of batching and a request round trip, so a transaction that crosses three such nodes can arrive seconds later.
- *Status.* Mainnet: client behaviour at the commits of Table 10.4. The specification says only "small, random fraction".

**71. Starve, score or disconnect a peer that announces but does not deliver** ([Chapter 10](10-eth-protocol.md))

- *Question.* A peer's announcements are often not followed by deliveries. Honest peers do this too, when a transaction is included between announcement and request. How should the node react? Decided by each client; the specification permits refusals.
- *Choice.* Geth's comment states its reason: "We could also penalize (Drop), but there's nothing to gain". Nethermind chose a test that protects honest peers: in a sample of 128 request messages, it expects 128 × 8 / 100 = 10.24 productive ones, with a standard deviation of √(128 × 8 × 92) / 100 ≈ 3.07.
- *Otherwise.* With (a), Mallory keeps her slot for free; she only loses the ability to make that node wait, and with one request in flight per peer she was never able to block more than one request at a time. With (b), honest peers that lose inclusion races lose reputation; at -4,096 per timeout, reth reaches its ban level of -51,200 after 13 timeouts if nothing else changes the score (51,200 / 4,096 = 12.5).
- *Status.* Mainnet: client behaviour at the commits of Table 10.4. Not specified.

**72. Disconnect, ban or tolerate a peer that sends an invalid transaction** ([Chapter 10](10-eth-protocol.md))

- *Question.* A peer relays a transaction that fails local validation. Is the peer hostile, or does it run a client with slightly different rules? The specification answered "tolerate"; three of five clients punish anyway, and the conflict with EIP-2976 is open as devp2p issue #311 (23 December 2026).
- *Choice.* `execution/eth.md` gives the argument for (a): "the peer might be operating under slightly different validation rules". The argument for (b) and (c) is the cost of validation.
- *Otherwise.* The 2026 incident shows what (b) and (c) cost when rules differ. Besu had no 128 KiB size cap.
- *Status.* Mainnet: client behaviour at the commits of Table 10.4. Specification conflict open (devp2p #311).

**73. What to do with block gossip after the Merge** ([Chapter 10](10-eth-protocol.md))

- *Question.* A peer sends `NewBlock` or `NewBlockHashes` on a proof-of-stake network. EIP-3675 (2021-2022) gave a sequence: discard from the first finalized block, remove the handlers from the next one, then disconnect peers that "keep sending". Each client turned that sequence into code differently.
- *Choice.* EIP-3675 chose (b) for the transition: during the Merge itself old and new nodes had to coexist, and a peer might send one late message honestly. Four years after the Merge the reason for patience is gone, so Geth applies "remove the handlers" literally: one message is enough.
- *Otherwise.* With (c), a peer can send these messages forever; reth decodes each one before ignoring it, so the cost is decoding work bounded by the 10 MiB message limit. The Besu advisory shows the worst case of a client that still handled them on eth/68: unbounded fetch work and threads from one peer.
- *Status.* Mainnet since the Merge (2022-09-15) for the EIP-3675 rules; the client behaviour above is that of the commits in Table 10.4. The messages remain assigned in eth/72 (Section 10.8.2).


### Chapter 11. Transactions and blobs in the pool

**74. A public gossip pool instead of direct submission to block producers** ([Chapter 11](11-transactions-and-blobs-in-the-pool.md))

- *Question.* How does a transaction reach the party that includes it? Decided implicitly in 2014-2015 with the first `eth` protocol, and kept at the Merge (2022) and in every version since.
- *Choice.* (a). Direct forwarding needs the producer's network address to be known in advance, which turns each producer into a denial-of-service target; the 2024 study by Heimbach et al. located more than 15 % of validators with four listening nodes in three days even without such a path (Chapter 24).
- *Otherwise.* With (b), inclusion would be faster (no multi-hop relay), and every node would save the pool's gossip bandwidth, but the leader schedule would be an attack schedule, and Solana had to add QUIC and stake-weighted quality of service after its 2022 outages to protect the leader path. Option (c) is what part of the market did anyway: private order flow to builders "has partly recreated a leader-known path off-protocol" ...
- *Status.* Mainnet since 2015. FOCIL (declined for Hegotá on 10 December 2026) would, in a later fork, make the public pool load-bearing for censorship resistance.

**75. Keep gapped transactions locally, but do not relay them** ([Chapter 11](11-transactions-and-blobs-in-the-pool.md))

- *Question.* What should a node do with a transaction that cannot execute yet because an earlier nonce is missing? Each client decides; there is no specification rule.
- *Choice.* Geth chose (c) for normal transactions and, at first, (a) for blob transactions (Section 11.5). Relaying gapped transactions would let one funded account load every node with transactions that can never pay; rejecting them would break honest senders whose transactions arrive out of order.
- *Otherwise.* With (b), Mallory's thousand gapped transactions would cost about a thousand times the relay work of one transaction, network-wide, for the price of one funded account. With (a) for normal transactions, every reordering on the way - common, because each transaction takes its own path (Section 11.4.2) - would drop a transaction and force the wallet to resend.
- *Status.* Mainnet, client policy (Geth, Besu differ). EIP-8077 (sender and nonce in announcements) was declined for Hegotá on 17 December 2026 (ACDE #251).

**76. A percentage price bump for replacements** ([Chapter 11](11-transactions-and-blobs-in-the-pool.md))

- *Question.* When may a pending transaction be replaced by another with the same sender and nonce? Each client decides; Geth's 10 % dates from the proof-of-work era, its 100 % blob rule from Dencun (March 2024).
- *Choice.* (c). Each replacement costs the network a full propagation; a percentage bump makes n replacements cost the sender a factor of 1.1ⁿ (or 2ⁿ for blobs) on the final fee, while one or two honest bumps stay cheap.
- *Otherwise.* With (a), a transaction sent with a low fee during a fee spike could stay stuck for hours, and its sender could do nothing but wait; wallets would have no cancel button. With (b), one account could generate about 51 MB of network-wide upload per replacement (our estimate above) at no extra cost.
- *Status.* Mainnet, client policy. Geth: 10 % (legacy pool), 100 % (blob pool), 23 December 2026.

**77. Choose push peers per sender, not per transaction** ([Chapter 11](11-transactions-and-blobs-in-the-pool.md))

- *Question.* Which ⌈√n⌉ peers receive a full copy of a transaction? Changed in Geth in March 2024 (PR #29034).
- *Choice.* (c). Random choice per transaction reorders a sender's nonces on the way, and nodes do not relay gapped transactions, so a burst from one account stalled.
- *Otherwise.* With (a), every account that sends several transactions in a row - exchanges, rollup batchers, bots - would see later nonces stall at nodes that missed an earlier one, until the slower announce-and-fetch path filled the gap. With (b), one slow or malicious peer in the fixed set would delay all of a node's pushes, and an observer in the set would see all of them first.
- *Status.* Mainnet in Geth since 2024. A client choice; the specification only says "small, random fraction".

**78. Flood hashes instead of reconciling sets** ([Chapter 11](11-transactions-and-blobs-in-the-pool.md))

- *Question.* How should nodes learn which transactions their peers have? Ethereum chose per-transaction hash announcements in eth/65 (2020) and kept them in every later version.
- *Choice.* (a). Ethereum's transactions compete for inclusion within a 12 s slot, builders want them early, and the √n push already carries most small transactions without an announcement round trip.
- *Otherwise.* With Erlay-like reconciliation, a node with about 100 peers would save most of the 3 kB of announcements per small transaction computed above, but each transaction would reach the network seconds later; Erlay's +2.6 s is more than a fifth of a slot. For data whose deadline is minutes rather than seconds - pool synchronisation with a new peer, state sync - the trade would look better.
- *Status.* Ethereum: hash announcements, Mainnet since eth/65 (2020). Erlay: BIP330 Draft; whether Bitcoin Core enables it by default in 2026 was not checked.

**79. Never broadcast blobs in full** ([Chapter 11](11-transactions-and-blobs-in-the-pool.md))

- *Question.* How should blob transactions spread through the execution-layer pools? Decided in EIP-4844 (Dencun, March 2024).
- *Choice.* (b). Blobs "must traverse the network the absolute minimum number of times" (Geth's blob pool design comment); announcing lets every receiver throttle, choose its source and refuse.
- *Otherwise.* With (a), each node would receive about 8.6 MiB per six-blob transaction instead of about 0.8 MiB (simulator amplification, our arithmetic); at Dencun's target of 3 blobs per block that is the difference between about 0.3 Mbit/s and 3 Mbit/s of blob download per node. With (c), the consensus layer could not reuse blobs that its own execution client already holds (Section 11.6), and every blob would cross the ...
- *Status.* Mainnet since Dencun (2024-03-13). eth/72 (Section 11.7) keeps the rule and goes further: blobs are no longer fetched in full by most nodes.

**80. The sender computes the cell proofs and ships them in the pool** ([Chapter 11](11-transactions-and-blobs-in-the-pool.md))

- *Question.* Who computes the 128 KZG cell proofs per blob that PeerDAS needs, and when? Decided for Fusaka (EIP-7594; proposed as the "mempool change" in February 2025, mainnet 3 December 2025).
- *Choice.* (b). Proof computation is expensive and verification cheap; option (a) would put the expensive step on the builder's critical path for every blob of every block, while (b) spreads it over many senders, ahead of time.
- *Otherwise.* With (a), a builder with 21 blobs would compute 21 × 128 = 2,688 proofs inside the slot, and the cost would grow with every blob-count increase; the pool would stay 6,144 bytes per blob smaller (128 × 48 bytes, about 4.7 % of a blob). With (b), every pool node verifies proofs it did not compute (a measurement from February 2025: about 600 ms on one thread or 56 ms on 16 threads for 64 blobs), and transactions signed ...
- *Status.* Mainnet since Fusaka (2025-12-03).

**81. Sample blobs in the pool instead of replicating them fully** ([Chapter 11](11-transactions-and-blobs-in-the-pool.md))

- *Question.* How can the execution-layer pool keep up with blob-count increases, now that it uses 4-5 times the bandwidth of the consensus layer on devnets? Proposed October 2025 (EIP-8070), Last Call until 2026-11-01.
- *Choice.* (d). It "preserves the unstructured, stochastic nature of the current blobpool rather than introducing complex sharding architectures", and "preserves the CL's ability to satisfy its own sampling needs with the pre-propagated data in the EL blobpool" (EIP-8070).
- *Otherwise.* With (a), the home node would need about 1.8 Mbit/s of blob download at 21 blobs per block and about 6.3 Mbit/s at 72 (our arithmetic above), before duplicates, competing with block and attestation traffic. With (b), each node would hold a deterministic share; sharding can save more than 4 times, but an attacker who knows the assignment can target the few holders of a shard, and the shards would not match the ...
- *Status.* Devnet (Glamsterdam devnets; optional on devnet 7). devp2p text merged 2026-07-02, Geth implementation merged 2026-07-15. On 23 December 2026 Nethermind offers eth/72 on its main branch when its blob pool is enabled, reth only behind the flag `--eth.v72`, Besu serves and fetches cells without advertising eth/72, and Erigon has no eth/72. EIP-8070 is in Last Call (its deadline, 2026-11-01, has passed) and listed among Glamsterdam's networking EIPs, not scheduled as a fork requirement. Glamsterdam is scheduled on mainnet for 26 January 2027. On the consensus side, a search of the main branches on 23 December finds `getBlobsV4` in Lighthouse, Nimbus and Lodestar, and not in Prysm; for Teku and Grandine the search gave no clear answer. Open: the effect of replace-by-fee and the split on the request-ID layout of `GetCells` (Chapter 10).


### Chapter 12. Synchronisation and history: full, fast, snap, expiry, Portal

**82. Trust a recent state root instead of executing from genesis** ([Chapter 12](12-sync-and-history.md))

- *Question.* Must every new node re-execute the whole chain, or may it accept a recent state that it cannot check by execution? Decided by Geth with fast sync (2016); the other major clients followed with their own variants.
- *Choice.* (b). The state root in a header is committed to by the same mining work that secures the chain, so accepting it adds little trust beyond what a node already gives the heaviest chain, while it removes all of the execution work.
- *Otherwise.* With (a) only, a new node in 2021 needed 8-10 days, and by our estimate about a month today; few people would run a node, and every client upgrade that requires a resync would take a node offline for weeks. With (c), the data comes from one publisher and cannot be checked piece by piece (Section 12.3.3).
- *Status.* The principle is used by every sync mode except full sync, on mainnet since 2016. The trust anchor changed at the Merge from proof-of-work to the consensus client (Section 12.6).

**83. Snap sync instead of fast sync** ([Chapter 12](12-sync-and-history.md))

- *Question.* How should a node download a recent state, once node-by-node download had become latency-bound and tied to hash-keyed storage? Prototype in Geth in October 2017, shelved; snap/1 specified in November 2020; default in Geth from 2021; `GetNodeData` removed from `eth` in eth/67 (2022).
- *Choice.* (f). It removes the three bottlenecks at once: few round trips, sequential reads on the server, and almost no upload.
- *Otherwise.* With (a), sync time would grow with the number of trie nodes; already in 2020 one sync cost 15.68 TB of serving reads, so a few hundred syncing nodes would keep the serving disks of the network busy with random reads. With (c), a node would download 20+ GB, and today hundreds of GB, before it could detect a bad chunk.
- *Status.* snap/1 on mainnet since 2021 ("SNAP has been fully deployed", a Trinity developer wrote in May 2021). Being replaced by snap/2 (Section 12.5).

**84. Snap/2 replaces trie healing with block access lists** ([Chapter 12](12-sync-and-history.md))

- *Question.* How should a syncing node repair the patchwork state, once BALs exist? Debated from February to March 2026 in the `#el-networking` channel and on ethresear.ch; EIP-8189 created 2026-03-06.
- *Choice.* (c) with (c3), and a restart when orphaned BALs are missing. EIP-8189: "The set of blocks to catch up is known upfront, eliminating iterative discovery." Against (b), Gary Rong (Geth): it is "really really painful to deal with the trie data update along with a moving sync target".
- *Otherwise.* With (a), healing time keeps growing with every gas limit increase, and slow machines may never finish (Section 12.4.5). With (c1), every snap/2 client would keep the most complex code path of snap/1 alive for a case that has never happened on mainnet.
- *Status.* Specified: text merged 2026-07-01; EIP-8189 still marked Last Call (deadline 2026-11-01) on 23 December 2026. Implemented in Geth (PR #34626, merged 2026-06-11), Besu, Nethermind and Reth. Amsterdam runs on Sepolia since 2026-10-06 and on Hoodi since 2026-12-15, and is scheduled on mainnet for 26 January 2027. snap/2 needs BALs, so no mainnet node can use it before that.

**85. The consensus client drives execution-layer sync, with optimistic import** ([Chapter 12](12-sync-and-history.md))

- *Question.* After the Merge, how does an execution client learn which head to sync to, and what does the consensus client do meanwhile? Decided in 2021-2022 with EIP-3675, the Engine API and the Bellatrix optimistic sync specification.
- *Choice.* (c). (a) is impossible: only the beacon chain can tell a valid head from an invalid one.
- *Otherwise.* With (b), the consensus client would stop at its checkpoint for the whole duration of a snap sync (about 11 hours in the 2022 measurement), while the execution client chases a target that never moves forward; the pivot would fall out of the 128-state window of the servers, and state sync could not finish. The honest cost of (c): for hours, the node follows a chain it has not verified, and an attacker who controls ...
- *Status.* Mainnet since the Merge (2022-09-15; the rules shipped with the Bellatrix fork of 2022-09-06). The rules are in `specs/bellatrix/optimistic-sync.md` of the consensus specifications; `specs/gloas/optimistic-sync.md` adds what Glamsterdam changes, where the payload arrives apart from the block and optimistic status is kept per payload.

**86. Drop pre-Merge history from the peer-to-peer network** ([Chapter 12](12-sync-and-history.md))

- *Question.* Must every full node keep and serve all history since genesis? Proposed 2021 (EIP-4444); decided for pre-Merge data in November 2024, effective 2025-05-01.
- *Choice.* (c), by date, signalled by eth/69's range. Pre-Merge data is fixed and verifiable against the pre-Merge accumulator, era1 archives of it existed, and the saving was large (about 490 GiB per node for Besu).
- *Otherwise.* With (a), every node keeps growing by the history of every future gas limit increase, and a 2 TB disk would soon not be enough for a home node. With (b), clients would have had to agree at once on how to verify post-Merge history outside the network, which they had not done (the `ere` format appeared only in 2026).
- *Status.* Mainnet policy since 2025-05-01. eth/69 (EIP-7642) Final and required since Fusaka. EIP-7639 Stagnant. EIP-7927 (the meta EIP listing pre-Merge expiry) Stagnant.

**87. A rolling window equal to the consensus layer's block retention** ([Chapter 12](12-sync-and-history.md))

- *Question.* For how long must execution clients keep and serve bodies and receipts? Debated 2021-2026; converging in 2026.
- *Choice.* (c). It is the shortest window that does not break consensus clients that rely on the execution client for payloads, and a rolling window needs no further decisions: "rolling window makes the most sense.
- *Otherwise.* With (a), a consensus client without its own payload store could not serve beacon blocks older than about 15.7 days, although the consensus specifications require 33,024 epochs today; checkpoint syncing peers would find holes. With (d), every node stores 365 / 146.8 ≈ 2.5 times more history than with 33,024 epochs, for a use that most nodes never have.
- *Status.* Shipped in some clients, being implemented in others (December 2026). EIP-4444 is still a Draft and says 14,299 epochs; until Gloas activates on mainnet (scheduled for 26 January 2027) the consensus-layer window there is 33,024 epochs.

**88. Content stored at its location, not advertised** ([Chapter 12](12-sync-and-history.md))

- *Question.* Should a Portal node announce which content it holds, or should content live at a place determined by its id? Decided in September 2020, confirmed in March 2021.
- *Choice.* (b). Piper Merriam (March 2021): "The advertisement mechanic turned out to be flawed (massive bottleneck with little upside)".
- *Otherwise.* With (a), large "supernodes" could hold all data and be found through the index, which some developers wanted, and a node could store what its users need instead of what the hash assigns it. But every store and every lookup would cost an extra index operation, and the index nodes would be a target.
- *Status.* Used by all Portal sub-networks from 2021.

**89. Out-of-band history archives versus a dedicated DHT** ([Chapter 12](12-sync-and-history.md))

- *Question.* Once nodes may drop history, what serves it? Debated 2020-2025; the agreed fallback changed in June 2025.
- *Choice.* (b) as the agreed fallback, with (a) in its reduced form and (c) as optional additions. Era files are simple, need no new network code in execution clients, and a sync from genesis wants bulk download from one fast source, where HTTP wins (Section 12.8.2).
- *Otherwise.* With (a) as the mandated path, every client would embed a uTP-over-discv5 stack and a DHT, and bulk sync would be, by the one reported experiment, about ten times slower than devp2p. But the network would answer single-block lookups for old data without trusting anyone, which (b) cannot do.
- *Status.* Era files: shipped and hosted. The Execution History Network: specified (portal-network-specs PR #407); one developer reported in October 2025 that "some EL clients" were integrating it. Which clients ship it, Geth included, is not confirmed in our sources (December 2026). The Portal R&D channels were archived for inactivity on 2026-07-20; every other Portal sub-network is marked "legacy" in the wire specification.


### Chapter 13. The Merge and the Engine API

**90. Keep the execution clients and their network, and add an engine interface** ([Chapter 13](13-the-merge-and-the-engine-api.md))

- *Question.* In 2021-2022, how should the running proof-of-work chain, with five execution clients and a devp2p network of thousands of nodes, be joined to the beacon chain, which had its own clients and its own libp2p network since December 2020?
- *Choice.* Option (b). The EIP's rationale names the goal: "a minimal requisite set of consensus and client software modifications to safely replace the existing proof-of-work consensus algorithm", designed "to minimize the complexity of hot-swapping the live consensus", with "both the safety of the operation and time to production" in mind.
- *Otherwise.* (a) would have required each team to write the other half, or new teams to merge. That is ten or more large rewrites before the Merge, and the client diversity of Chapter 1 would have shrunk to the few teams able to do both.
- *Status.* Mainnet since the Merge, 15 September 2022. Unification is on the strawmap for L* (Section 13.8).

**91. An authenticated local RPC between the two clients** ([Chapter 13](13-the-merge-and-the-engine-api.md))

- *Question.* In 2021-2022, how should the consensus client and the execution client of one node exchange payloads, verdicts and head updates?
- *Choice.* (c), with WebSocket and IPC as permitted variants. Every execution client had a mature JSON-RPC server, and every consensus client already spoke JSON-RPC to an execution node, because before the Merge it read deposit logs from one.
- *Otherwise.* (a) removes the serialisation cost and the failure modes of Section 13.7, but ties one consensus client to one execution client inside one team's code. (b) would bring node keys, a handshake and encryption to a link that has one trusted counterpart: complexity with no gain on one machine, though it would give remote setups confidentiality for free.
- *Status.* Mainnet since the Merge (2022-09-15). A binary transport is a draft (Section 13.7.5).

**92. Start the build early, fetch the result immediately** ([Chapter 13](13-the-merge-and-the-engine-api.md))

- *Question.* How does the consensus client obtain a block from its execution client, in a slot where every second before the block leaves counts?
- *Choice.* (c). A build means executing transactions, which takes time; with (a) that time would sit on the proposer's critical path at the start of the slot.
- *Otherwise.* With (a), every block would leave later by the build time, which adds to the 1.8 s that the median node already waits. With (b), a one-bit difference in how two clients encoded the attributes would have made the proposer ask for a build that does not exist, error `-38001: Unknown payload`, and a missed slot.
- *Status.* Mainnet since the Merge (2022-09-15).

**93. Optimistic import instead of lockstep verification** ([Chapter 13](13-the-merge-and-the-engine-api.md))

- *Question.* In 2021-2022: what should the consensus client do with blocks while its execution client cannot yet verify them?
- *Choice.* (b). The Engine API "is attempted to be designed to be agnostic to how an EL node is managed/optimized during sync and failure recovery", as a consensus-spec editor wrote in the interop channel in 2021: the consensus client keeps giving head information, and the execution client decides how to reach it.
- *Otherwise.* With (a), a node with a syncing execution client would stall, because the execution client would never receive the head it should sync to; recovery would need a second, out-of-band channel for the head. With (c), a node could attest to blocks that later turn out invalid, and many such nodes after a client bug could finalise an invalid chain.
- *Status.* Mainnet since the Merge (2022-09-15).

**94. Text encoding on the seam, and the move to binary** ([Chapter 13](13-the-merge-and-the-engine-api.md))

- *Question.* Should the Engine API keep JSON-RPC with hexadecimal text, chosen in 2021, now that payloads and blob bundles reach megabytes?
- *Choice.* Open. JSON-RPC was the natural choice in 2021: every execution client served it, every consensus client spoke it, and payloads were small.
- *Otherwise.* With SSZ from the start, the 72-blob payload of the benchmark would have been 10 MB smaller per slot on the link, and the proposer's encoding time an order of magnitude shorter. The honest case for (a): small calls such as `forkchoiceUpdated` gain almost nothing (100-200 bytes in SSZ, 300-600 bytes in JSON, below 1 µs to encode either way), and a text protocol is easy to debug with `curl`.
- *Status.* JSON-RPC: Mainnet since the Merge. Binary transport: **Specified**, not scheduled. EIP-8178 is a Draft, created 2026-03-01. `refactor.md` is merged in execution-apis as a "Draft / discussion document" whose text targets Amsterdam, and `refactor-ssz.md` calls itself a "Sketch" with placeholder constants. The SSZ breakout calls (machine-made summaries) discussed opt-in, experimental use in Glamsterdam and possibly a mandatory switch in Hegotá; on 23 December 2026 the list of Hegotá's EIPs (EIP-8081) does not contain EIP-8178. The Amsterdam specification in the same repository still defines the JSON-RPC methods. Implementation pull requests exist for seven clients (Geth, Erigon, Nethermind, Prysm, Lighthouse, Teku, Lodestar). Re-check this status.


## Part III - Consensus: what the network carries


### Chapter 14. Gasper I: slots, committees, votes, LMD-GHOST

**95. 12-second slots** ([Chapter 14](14-gasper-1-lmd-ghost.md))

- *Question.* How long should a slot be? Fixed before genesis (2020); earlier designs used other values.
- *Choice.* 12 seconds. Ben Edgington's annotated specification gives the reason: "Network delays are the main limiting factor in shortening the slot length." Three network steps must fit into one slot, and the design supposes that about four seconds is enough for most nodes to complete each: the block spreads, the committee's attestations spread and are collected by aggregators, and the aggregates reach the next proposer. 3 × ...
- *Otherwise.* With 6-second slots each step would have 2 seconds. Measurements from June 2024 found that 98 % of blocks arrive before the 4-second mark (ethresear.ch topic 19982, Chapter 16); a 2-second mark would leave a large share of committee members voting before they see the block, and their head votes would support the parent instead (section 14.9.2 shows what that does).
- *Status.* Mainnet since genesis (2020-12-01). EIP-8198 (10-second slots) is declined for the Hegotá fork since the consensus-layer call of 12 November 2026, at the request of its champion. Its main sponsor, Ethlabs, puts its resources into post-quantum consensus instead, because post-quantum signatures compete for the same time budget (Chapter 16).

**96. Epochs of 32 slots** ([Chapter 14](14-gasper-1-lmd-ghost.md))

- *Question.* How many slots should an epoch have, given that every validator votes once per epoch and finality needs two epochs? Fixed before genesis.
- *Choice.* 32 slots. When slots grew from 6 to 12 seconds, the epoch went from 64 to 32 slots so that its length in time stayed the same.
- *Otherwise.* The epoch length also fixes the network load, because the validator set is spread over its slots. With 786,795 validators: 16-slot epochs give 786,795 / 16 ≈ 49,175 attestations per slot, twice today's load, for a best-case finality of 2 × 16 × 12 s = 384 s instead of 768 s. 64-slot epochs give 786,795 / 64 ≈ 12,294 attestations per slot, half the load, but finality of at least 2 × 64 × 12 s = 1,536 s, 25.6 minutes.
- *Status.* Mainnet since genesis (2020-12-01); unchanged.

**97. Random committees, reshuffled every epoch, known one epoch ahead** ([Chapter 14](14-gasper-1-lmd-ghost.md))

- *Question.* How should validators be assigned to the slots and committees in which they vote? Fixed before genesis.
- *Choice.* (b), with a one-epoch lookahead (`MIN_SEED_LOOKAHEAD` = 1) and committees of at least 128. Randomness stops a minority from concentrating its validators in some committees; the annotated specification warns that with non-random or long-predictable assignments an attacker "might organise them so that they became a supermajority in some committees", for example by timing entries and exits.
- *Otherwise.* With (a), Mallory could activate validators until their indices fill chosen slots, and every observer would know years in advance which validator votes when. With (c), nobody could target a committee member in advance, but the network could not route votes to subnets by committee, and every vote would need extra bytes to prove membership.
- *Status.* Mainnet since genesis (2020-12-01). Fulu (2025-12-03) extended a one-epoch lookahead to proposers (EIP-7917).

**98. Every validator votes once per epoch, instead of a small committee per slot** ([Chapter 14](14-gasper-1-lmd-ghost.md))

- *Question.* Should the whole validator set vote, and how often? Fixed before genesis.
- *Choice.* (c). Casper FFG needs two thirds of all stake to justify a checkpoint (Chapter 15), so every validator must be heard once per round of finality.
- *Otherwise.* (a) means 786,795 votes per slot, about 189 MB of single votes per slot network-wide, 32 times today; this is the single-slot-finality research line, which stalled on exactly this number (Chapter 31). (b) with a committee of 512 makes head votes cheap: 512 votes per slot instead of 24,587.
- *Status.* Mainnet since genesis (2020-12-01). The Izar fork (Scheduled, no date) replaces it with PQ Orbit: the large validators vote once per epoch, and the others only when they are drawn (Section 14.12). Decoupled consensus is a draft EIP and not scheduled (Chapter 31).

**99. One attestation carries both the head vote and the finality vote** ([Chapter 14](14-gasper-1-lmd-ghost.md))

- *Question.* Should the fork choice and the finality gadget have their own votes? Fixed in the Gasper design (2018-2020).
- *Choice.* (b). With one BLS signature per validator per epoch, the protocol gets a fork choice from 1/32 of the stake in every slot and a finality vote from all of the stake in every epoch, at the price of one message.
- *Otherwise.* (a) with today's set would mean two signed messages per validator per epoch, 2 × 24,587 = 49,174 messages per slot instead of 24,587, and twice the signatures to check and aggregate. The costs of (b) appeared later.
- *Status.* Mainnet since genesis (2020-12-01), and PQ Orbit keeps it in the Izar fork. Decoupled consensus (EIP-8453, draft, not scheduled) would separate head votes and finality votes (Chapter 31).

**100. GHOST instead of the longest chain** ([Chapter 14](14-gasper-1-lmd-ghost.md))

- *Question.* Which rule should pick the head from a tree of blocks? Decided in the beacon chain design, 2018; the "mini-spec" of November 2018 already has the rule used today.
- *Choice.* (b). It uses all the information that the votes carry: "Votes for two different children of the same parent block should be taken as confirmation that all those validators favour the parent block's branch, even if there is disagreement about the child blocks" (annotated specification).
- *Otherwise.* (a) can let a branch win with a minority of the stake: 3 of 8 votes in the first tree above. It also wastes the votes that Gasper collects anyway.
- *Status.* Mainnet since genesis (2020-12-01), with repairs (Chapter 15). PQ Orbit keeps the walk and counts only the votes of the large validators (Section 14.12). Decoupled consensus, not scheduled, would keep a GHOST-style walk but let votes expire (Chapter 31).

**101. Count only each validator's latest message** ([Chapter 14](14-gasper-1-lmd-ghost.md))

- *Question.* Which of a validator's votes should the fork choice count? Decided in November 2018.
- *Choice.* (b). Each validator weighs exactly its effective balance, a change of view takes full effect at once, and the store needs one 40-byte entry per validator.
- *Otherwise.* (a) double-counts validators that change their view (9 votes from 7 validators in Table 14.2) and lets weight grow with time instead of stake. (c) with one-slot expiry rests the head on 1/32 of the stake per slot and is, in Francesco D'Amato's words about Goldfish, "vulnerable to temporary asynchrony: if the network experiences delays and honest votes arrive late, the fork-choice becomes devoid of honest ...
- *Status.* Mainnet since genesis (2020-12-01), and kept by PQ Orbit. Vote expiry with view-merge is part of decoupled consensus (EIP-8453, draft, not scheduled; Chapter 31).


### Chapter 15. Gasper II: Casper FFG, finality, attacks and repairs

**102. A finality gadget on top of an available chain** ([Chapter 15](15-gasper-2-casper-ffg.md))

- *Question.* Should the beacon chain be a classical Byzantine fault tolerant (BFT) protocol, in which every block is final when it is produced, or a chain that always grows plus a separate gadget that finalizes it? Decided in the Casper and Gasper research of 2017-2020.
- *Choice.* Option (c). A BFT chain stops when more than one third of the stake is offline or cut off; a chain of hundreds of thousands of home validators must expect that.
- *Otherwise.* With option (a) the chain would have stopped in every incident in which more than one third of validators went offline. Zanolini (ethresear.ch, March 2026), citing a measurement study (IACR ePrint 2023/1211), notes that real-world outages "have pushed participation down to around 33%".
- *Status.* Mainnet since 1 December 2020. PQ Orbit, the design Scheduled for the Izar fork, keeps both layers and their shared vote. Decoupled consensus, not scheduled, would separate the votes of the two layers (Chapter 31).

**103. No attester slashings until Izar** ([Chapter 15](15-gasper-2-casper-ffg.md))

- *Question.* How should the protocol treat evidence against voters while BLS signatures may become forgeable? Agreed in principle at ACDC #193 (10 December 2026) and scheduled at ACDC #194 (22 December 2026); the date was set the day after.
- *Choice.* Option (c). It is one check on the length of a list, and no recovered BLS key can slash a set of voters.
- *Otherwise.* With (a) an attack on finality would keep its automatic price, which is better as long as nobody can recover a BLS key. With (b) most mistakes would still be punished: for 98 of 110 validators slashed in this way on mainnet (slots 12,523,627 to 15,038,051), both conflicting votes had been seen one by one.
- *Status.* Scheduled: part of the Fulu specification since v1.7.3 (24 December 2026), on mainnet from epoch 501,248, 7 January 2027, and within five minutes on Sepolia and Hoodi. The EIP is in Last Call until 6 January. The rule ends at the Izar fork, which has no date.

**104. A quadratic inactivity leak instead of waiting for a quorum** ([Chapter 15](15-gasper-2-casper-ffg.md))

- *Question.* What should the protocol do when more than one third of the stake stops voting for a long time? Decided for phase 0 (2020), changed in Altair and Bellatrix.
- *Choice.* Option (c). The phase0 quotient (2^26) was set so that offline validators keep about 1/√e ≈ 60.6 % after 2^13 epochs, with the note that it "will be upgraded to `2**24` after Phase 0 mainnet stabilizes to provide a faster recovery in the event of an inactivity leak".
- *Otherwise.* With (a) a single large outage, or a coordinated refusal by one third of the stake, would stop finality indefinitely, and bridges and exchanges that wait for finality would stop with it. With (b) a fixed cut-off would punish a validator offline for 25 hours as hard as one gone for a month.
- *Status.* Mainnet since 1 December 2020; score-based form since Altair; current quotient since Bellatrix.

**105. About 13 minutes to finality in exchange for a very large validator set** ([Chapter 15](15-gasper-2-casper-ffg.md))

- *Question.* How long may finality take? Decided with the choice of 32-slot epochs and a 32 ETH minimum stake for the beacon chain launch of December 2020.
- *Choice.* Option (b). The low 32 ETH stake lets home validators take part (Chapter 1's home-node constraint), and the price is paid in time, not in exclusion.
- *Otherwise.* With (a) finality would take seconds, and Bob would not need the Fast Confirmation Rule of Section 15.7.7. But the set would be closed to most home stakers, or the minimum stake would be in the thousands of ETH; Vitalik Buterin later argued for exactly such a cap ("Sticking to 8192 signatures per slot post-SSF", December 2023).
- *Status.* Mainnet since 1 December 2020. EIP-7251 (Electra, May 2025) lets operators consolidate up to 2,048 ETH per validator, which would allow faster finality if many did. Edgington (May 2026): "consolidation progress is slow". Glamsterdam doubles the rate limit (Chapter 14). The Izar fork (Scheduled, no date) lets only 8,192 validators vote per epoch (Section 15.9), but it keeps the epoch of 32 slots, so the time to finality stays.

**106. Proposer boost, and how heavy it is** ([Chapter 15](15-gasper-2-casper-ffg.md))

- *Question.* How can honest validators of a slot converge on one block when an attacker times votes to split them, and how much weight should that convergence tool have? Decided in November 2021 and revised in May 2022.
- *Choice.* A boost, first 70 %, then 40 %. It was a small change to the fork choice that clients could ship without a hard fork, and it stopped the published balancing attack and cheap ex-ante re-orgs.
- *Otherwise.* With (a) an attacker with about 1 % of stake could have stalled finality after waiting about 100 epochs, according to the balancing-attack authors. With a larger boost, ex-post re-orgs by any proposer become cheaper; with a smaller one, ex-ante re-orgs do.
- *Status.* Mainnet; `PROPOSER_SCORE_BOOST = 40` in `specs/phase0/fork-choice.md` since May 2022. Gloas (mainnet on 26 January 2027) measures timeliness against its earlier 3-second attestation deadline. It also withholds the boost in one case: the block builds on a weak block of the previous slot whose proposer published a second block early (`should_apply_proposer_boost`).

**107. Unrealized justification instead of the bouncing fix** ([Chapter 15](15-gasper-2-casper-ffg.md))

- *Question.* How should the fork choice react to justification that is visible in blocks but not yet processed by the state? Decided in the fork-choice upgrade of March 2023.
- *Choice.* Option (b). The pull request says that the old mitigation "still allow[s] for an attacker to split views around the `SAFE_SLOTS_TO_UPDATE_JUSTIFIED` mark", and that removing it leads "to a massive simplification of the fork choice spec".
- *Otherwise.* With (a) the cut-off slot remained a timing target where an attacker with good network position could split honest nodes. With (c) the fork choice and the state would agree by construction, but every client would pay for epoch-style justification work in every block, and the change would have needed to wait for a hard fork.
- *Status.* Mainnet; in `specs/phase0/fork-choice.md` since March 2023.

**108. One attestation carries both votes** ([Chapter 15](15-gasper-2-casper-ffg.md))

- *Question.* Should the head vote for LMD-GHOST and the finality vote for Casper FFG be separate messages, or one message? Decided in the Gasper design (2018-2020).
- *Choice.* Option (a). With BLS aggregation and about 30,000 votes per slot at one million validators (the design assumption; about 24,600 today), one signed message per validator per epoch was the cheapest way to get both a fork choice and finality from the whole validator set.
- *Otherwise.* With (b) at today's count, a separate finality message would double the signed messages per validator per epoch, to about 49,200 per slot, unless the head committee were small. The gain would have been independence: Francesco D'Amato (ethresear.ch, March 2026) explains that under coupling a smaller committee "would enable faster slots, but it would slow down finality", and a larger one does the reverse.
- *Status.* Mainnet since 1 December 2020, and PQ Orbit keeps option (a) in the Izar fork. Decoupled consensus (EIP-8453, draft, not scheduled) adopts option (b); Chapter 31. Chapter 14 describes the attestation and its two votes.


### Chapter 16. The slot as a schedule: deadlines, timing games, ePBS, FOCIL, shorter slots

**109. A 12-second slot cut into thirds** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* How long should a slot be, and how should it be divided? Decided for the beacon chain launch in December 2020.
- *Choice.* 12 seconds with deadlines at 1/3 and 2/3: equal phases for block propagation and validation, for attestation collection and aggregation, and for aggregate propagation. Attesters vote on receipt or at 4 s, so that a fast network gives early votes and a slow network still gives votes.
- *Otherwise.* Equal thirds assume that the three jobs cost the same, which is not true: a researcher later summarised the problem on the client developers' Discord as "the times don't really scale proportionally". After the Merge the first third also had to hold execution of the payload, and after Deneb the blobs, so the first third is the tight one while the last third is mostly waiting.
- *Status.* Mainnet since 1 December 2020. Gloas replaces the thirds with 25 %, 50 % and 75 % (Section 16.6).

**110. Bound bytes per block before raising the gas limit** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* From 2024 the community wanted higher gas limits. Should the byte size of blocks be bounded first, and how?
- *Choice.* All three bounding steps, in sequence: the calldata floor in Pectra, the 8 MiB RLP cap in Fulu, the higher floor in Glamsterdam. The worst case, not the average, decides whether a block fits the first phase of the slot, and an attacker chooses the worst case.
- *Otherwise.* Without the calldata floor, a 60M block could have carried about 14 MB of zero bytes (7.15 MB at 30M, doubled): more than the 10 MiB gossip cap, so such a block would never propagate, and the chain could split between nodes that received it by other paths and nodes that did not. Without the RLP cap, a block between 8 and 10 MiB would be accepted by execution but might not fit the gossip message with its wrapper.
- *Status.* EIP-7623 mainnet since Pectra (7 May 2025); EIP-7934 mainnet since Fulu (3 December 2025); EIP-7976 and the 200M schedule: Scheduled with Glamsterdam, on mainnet from 26 January 2027.

**111. Timing games - tolerate, mitigate or redesign** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* Proposers delay blocks to earn more. Should the protocol stop them? Debated since 2022.
- *Choice.* No single choice. Schwarz-Schilling and Neuder (ethresear.ch 17612, December 2023) argued that timing games are "individually rational to play and cause negative externalities": they take value from the next proposer and cause missed slots and wrong head votes, while "the equilibrium where everyone maximally plays timing games is not more favorable to any one validator than if everyone follows the protocol ...
- *Otherwise.* A strict timeliness deadline at, say, 1 s would cut the slack, but every honest block delayed by the network (98 % arrive by 4 s, far fewer by 1 s) would lose its boost, and reorgs would rise for home stakers far from the relays. Tolerating the games also has a measurement cost: they "obfuscated block arrival timing data", so when the blob count was raised the decision had to rely on data from home stakers only ...
- *Status.* Under debate. Common mainnet behaviour; under ePBS it becomes a builder reveal timing game.

**112. Enshrine proposer-builder separation** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* By 2024 most blocks were built outside the protocol and published by trusted relays. Should the protocol take over the role of the relay? EIP-7732 was created in June 2024.
- *Choice.* Block auctions with staked builders, bids on public gossip, and a PTC. The EIP-7732 Motivation argues for the trust-free exchange, for "faster network propagation on the critical path", for moving execution and data availability off the critical path, and for removing "the increased reorg likeliness of including blob transactions": the builder can broadcast column sidecars "even before attestations for the beacon ...
- *Otherwise.* With (a), the 4 s critical path would keep both the payload transfer and its execution; at a 200M gas limit, with payloads of 0.5-2 MB, that path would be much tighter (Section 16.8), and relays would remain unpaid trusted parties. With (c), the builder could change the payload after the block, which gives more freedom to the builder and less information to the proposer.
- *Status.* Scheduled for mainnet on 26 January 2027, epoch 505,600 (EIP-7732, Last Call). On Sepolia since 6 October 2026 and on Hoodi since 15 December 2026, epoch 143,616. The Hoodi fork came later than planned for reasons unrelated to ePBS (gas-repricing EIPs broke contract assumptions).

**113. Gloas deadlines at 25 %, 50 %, 50 % and 75 %** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* With the payload out of the block, how should the slot be divided?
- *Choice.* `ATTESTATION_DUE_BPS_GLOAS` 2500 (3 s), `AGGREGATE_DUE_BPS_GLOAS` 5000 (6 s), `PAYLOAD_DUE_BPS` 5000 (6 s), `PAYLOAD_ATTESTATION_DUE_BPS` 7500 (9 s). The block now needs only a consensus state transition before the vote, so 3 s is enough; the time saved goes to the payload reveal and the PTC vote, and gives execution half or three quarters of a slot.
- *Otherwise.* With the old 4 s and 8 s deadlines, the payload would be due at 8 s and the PTC at about 10 s, leaving the next proposer about 2 s to execute the parent before building on it. With 3 s, the block itself has 1 s less: 98 % of blocks arrived within 4 s in 2024, and the share within 3 s is lower.
- *Status.* Scheduled with Gloas for mainnet on 26 January 2027; on Sepolia and Hoodi since their forks.

**114. Forward only the highest bid** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* Builders may send many bids per slot, and bids are public gossip. How does the network avoid being flooded?
- *Choice.* The specification forwards a bid only if it is the highest seen per `(slot, parent_block_hash, parent_block_root)`, caps bids per builder at its balance in whole ETH, and says that implementations "SHOULD include DoS prevention measures". A proposer, however, "SHOULD consider higher-value bids from a builder for its block regardless of how many bids it has already seen from that builder for the same slot and ...
- *Otherwise.* Forwarding every bid would multiply bid traffic by the number of bids per slot; one relay alone received more than 800 bids per slot in 2023, and 800 × about 330 bytes is about 264 KB per node per slot, more than the average payload today. A minimum increment of 3 % limits spam, but a bid that is better by less than 3 % is not forwarded, so the proposer may never see the best offer.
- *Status.* Scheduled with Gloas. The specification names possible measures against spam and leaves the choice to the clients.

**115. FOCIL timing on top of ePBS** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* EIP-7805 was written in November 2024 for the slot without ePBS. Where do inclusion lists go in the Gloas slot, and how large may they be?
- *Choice.* The specification's schedule. On 28 November 2026 the EIP itself was rebased onto ePBS with the same shape (commit `fbc43ec`).
- *Otherwise.* A larger committee or larger lists would raise censorship resistance and the load: 64 members with 32 KiB each would be 2 MiB per slot on a global topic that every node receives, about 16 times the 128 KiB of today's design. A deadline later than 9 s would leave builders less than 3 s to update the payload for slot N+1.
- *Status.* Specified, but in no scheduled fork (EIP-7805, Draft; consensus feature `eip7805`). It was Scheduled for Hegotá as the consensus-layer headliner, and "contested" at ACDC #191 (12 November 2026) because its interaction with post-quantum signatures and with decoupled consensus was unclear. Declined for Hegotá on 10 December 2026 (ACDC #193).

**116. Chunk the payload now, or wait for data** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* Should Hegotá change how the payload crosses the network, before payload propagation has been shown to be a bottleneck? Debated from September 2026.
- *Choice.* The EIP authors and their supporters argue from simulation: about 800-900 ms for about 200 KB blocks today, about 4 s to reach 95 % of nodes for 300-500 KB payloads with EIP-7870-class bandwidth, and a "3-4x latency decrease if we send individual chunks" (Discord, 1 October 2026; the simulation itself was not located). The ACDC #190 summary records "3× propagation improvement".
- *Otherwise.* With (a), the envelope keeps paying a full transfer per hop, which is harmless at 171 KiB and painful at 2 MB (Section 16.8). The opposing side's case for waiting is serious: "we have 0 data so far that shows that payload propagation will be the bottleneck"; "the bottleneck has by far been execution time"; the change "feels like a premature optimization", after the large effort of moving from blobs to columns; and ...
- *Status.* Specified as a draft EIP; declined for Hegotá on 10 December 2026, so (a) is what ships with Glamsterdam. Better broadcast is now discussed for the large blocks of Izar too (Section 31.6.4).

**117. Deadlines in basis points, pinned to the fork** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* Should deadlines be written in seconds, in fractions of the slot, or per fork?
- *Choice.* Deadlines moved from presets to `config.yaml` because, as a testing engineer put it, "otherwise testing is gonna be very difficult", and then to basis points. EIP-8198 adds the pinning: the fractions belong to a fork, because "propagation, aggregation, and block building carry fixed overheads, so each deadline may need individual tuning when the duration changes".
- *Otherwise.* With seconds, every slot-length experiment would need new client builds. With fractions that scale automatically, a 6 s slot would cut the aggregation window of Gloas from 3 s to 1.5 s, while the hop latency of 0.5 s per broadcast and the aggregation work stay the same; the fixed costs would take a larger share of each window.
- *Status.* Basis points in the specifications (mainnet configuration); pinning only in the EIP-8198 feature specification, merged on 25 September 2026.

**118. How far the slot can shrink, and when** ([Chapter 16](16-the-slot-as-a-schedule.md))

- *Question.* Should Hegotá shorten the slot, and to what?
- *Choice.* (e). On 26 October 2026 the core developers found "no consensus to merge shorter-slots machinery into Heze main spec"; on 12 November 2026 EIP-8198 was declined for Hegotá.
- *Otherwise.* With (b), every window in Table 16.4 would be 1/6 shorter: the payload window would end at 5 s, the PTC at 7.5 s, and aggregation would have 2.5 s instead of 3 s. That is probably fine for BLS and probably not for post-quantum aggregation.
- *Status.* EIP-8198: Declined for Hegotá (12 November 2026); its feature specification remains. EIP-7782: not in any fork list. The strawmap of 14 December 2026 places quick slots in the fork K* (late 2028) and further "slot duration decreases" from L* on, towards a north star of "fast L1: finality in seconds". Six weeks earlier it had quick slots one fork sooner, in J*.


## Part IV - The consensus-layer network


### Chapter 17. libp2p as Ethereum uses it

**119. Libp2p instead of extending devp2p or writing a new stack** ([Chapter 17](17-libp2p.md))

- *Question.* In 2018-2019 the beacon-chain designers needed a network stack. Should the new chain re-use the execution layer's devp2p (RLPx plus the `eth` wire protocol), adopt libp2p, or build something new?
- *Choice.* libp2p, with Ethereum's own discv5 for discovery (Chapter 18). The choice is older than the public Discord record: the first libp2p standardisation document for the beacon chain was merged in May 2019 (consensus-specs PR #935), and the unified networking specification in August 2019 (PR #1328).
- *Otherwise.* (a) With devp2p, the consensus layer would have one transport (TCP), an ECIES handshake whose cryptography has not changed since Frontier in 2015 (Chapter 9), RLP framing, and no gossip router: the teams would have had to design and specify gossipsub's mesh, scoring and IHAVE/IWANT themselves. On the other hand, one stack for both layers would have meant one identity system, one handshake to make post-quantum, and ...
- *Status.* Mainnet since beacon-chain genesis, 1 December 2020.

**120. The discv5 secp256k1 key is also the libp2p identity** ([Chapter 17](17-libp2p.md))

- *Question.* libp2p's default identity is Ed25519. Ethereum's discovery (discv5, Chapter 8) uses secp256k1. Should a consensus node have one key or two?
- *Choice.* One key. The phase0 specification requires the 33-byte `secp256k1` ENR entry and Noise "with `secp256k1` identities".
- *Otherwise.* With two keys, the ENR would need an extra field for the libp2p key (32 bytes of Ed25519 plus a key-type marker) inside the 300-byte ENR limit, and every client would have to keep two private keys and check that they belong together. Ed25519 would have been the libp2p default, supported by every implementation; secp256k1 is only a MAY in libp2p, and each of the five libraries had to support it.
- *Status.* Mainnet since genesis (December 2020).

**121. Multistream-select 1.0, waiting for a successor that never came** ([Chapter 17](17-libp2p.md))

- *Question.* How should peers agree on protocols, at connection level and per stream, given that multistream-select 1.0 costs a round trip each time? Decided in 2019 (consensus-specs PR #1281 and #1328).
- *Choice.* (a) now, with (b) allowed later: "Clients MUST support multistream-select 1.0 and MAY support multiselect 2.0 when the specification solidifies." A libp2p developer warned in July 2019 that multistream-select 1.0 is "chatty and stateless" and that multiselect 2.0 "will introduce 0-RTT negotiation"; the specification authors "opted for a forward-looking design, where we assume that multistream-select2 is adopted". ...
- *Otherwise.* multiselect 2.0 never shipped. At networking call #6 (9 September 2020) the participants judged that it "has limited benefits for Eth2, since we can optimistically open streams with the assumed protocol", and agreed to remove it from the specification; the text was never removed.
- *Status.* multistream-select 1.0: Mainnet since genesis. multiselect 2.0: Abandoned in practice (still named as MAY in the specification, never specified). Successors: Proposed (libp2p PRs #701, #721, open as of December 2026).

**122. Noise XX on TCP, instead of SecIO or TLS** ([Chapter 17](17-libp2p.md))

- *Question.* Which handshake secures TCP connections? Decided in 2019-2020, before the beacon chain launched.
- *Choice.* (c), Noise XX. The phase0 rationale rejects SecIO because "it requires several round trips to be sound, and doesn't support early data (0-RTT data)", and states that "SecIO is not considered secure for the purposes of this specification".
- *Otherwise.* (a) SecIO would have needed a replacement later anyway: libp2p removed it, and a libp2p developer reported in September 2020 that Filecoin "is now running on Noise as the primary handshake ... and SecIO has been removed entirely". (b) TLS 1.3 on TCP would have given Ethereum *one* handshake for both transports once QUIC arrived, with cipher-suite negotiation built in.
- *Status.* Mainnet since genesis (December 2020). Since 6 July 2026 it is the security layer of the TCP *fallback* only. The retirement of that fallback is planned for the fork after Glamsterdam (Section 17.2.1).

**123. Mplex as the required muxer, yamux as an option, and the long exit** ([Chapter 17](17-libp2p.md))

- *Question.* Which multiplexer must every client support on TCP? Decided in 2019 for genesis; reopened from 2023 to 2026.
- *Choice.* (a) as MUST and (b) as MAY, with yamux preferred when both peers have it. The 2019 reason is in the rationale: yamux is "not a trivial piece to develop", mplex is "simple, minimal".
- *Otherwise.* With (b) as MUST in 2019, the TCP path would have had per-stream flow control from genesis, and the mplex deprecation would never have collided with a specification MUST. But it would have forced every team to write or fix a yamux implementation before launch, and some teams still argue in 2026 that yamux is "a way more complex than mplex, provides not that many benefits (if any at all in our use case)" and that "if ...
- *Status.* Mainnet: mplex MUST and yamux MAY on the TCP fallback (phase0 text at 2026-11-17). Removal of mplex: Proposed (consensus-specs PR #3866, still open on 23 December 2026), with an agreement to merge it after Glamsterdam reaches mainnet. That activation is set for 26 January 2027 (the Hoodi testnet forked on 15 December 2026). On 16 December the plan was reported as wider: retire mplex together with TCP and Noise in the fork after Glamsterdam.

**124. TCP first, QUIC primary later** ([Chapter 17](17-libp2p.md))

- *Question.* Which transport is the baseline that every client must support? Decided in 2019 for genesis; changed on 6 July 2026.
- *Choice.* In 2019, (b): the genesis rationale says "The QUIC standard is still not finalized (at working draft 22 at the time of writing), and not all mainstream runtimes/languages have mature ... QUIC support.
- *Otherwise.* QUIC as primary from genesis was not possible in practice: the RFC appeared in 2021 and one client's runtime (Node.js) had no usable QUIC. TCP only would have left Ethereum with the mplex problem and no exit.
- *Status.* Specification text: Mainnet rule since 2026-07-06 (both transports MUST, QUIC preferred). Client adoption differs: Nimbus did not yet enable QUIC by default in June 2026, and Teku added QUIC in September 2026 (Discord record). Note that the description of PR #5330 says TCP becomes SHOULD and mplex MAY, but the merged text says both transports MUST and mplex MUST for TCP; the merged text is what counts. Since 16 December 2026 the plan is option (d): TCP with Noise is to be retired in the fork after Glamsterdam (planned, not yet specified).

**125. No libp2p signatures on gossip messages (`StrictNoSign`)** ([Chapter 17](17-libp2p.md))

- *Question.* libp2p pubsub, by default, lets the author of every message sign it: the message carries `from` (the author's peer ID), `seqno` (a sequence number), `signature` and optionally `key`. Should Ethereum keep this? Decided in 2020, before genesis (issue #1981, PR #2060).
- *Choice.* (c). The rationale says the fields would "Expose origin of sender (`from`), type of sender (based on `seqno`)", "Add extra unused data to the gossip, since message IDs are based on `data`", and "Introduce more message validation than necessary".
- *Otherwise.* With (a), every gossip message would name the peer ID of the node that first published it. For a validator's attestation, that is the node that runs the validator: the network would hand out the mapping from validators to IP addresses for free (Chapter 24 shows that timing already leaks much of it).
- *Status.* Mainnet since genesis (December 2020).


### Chapter 18. Discovery and peer management on the consensus layer

**126. Discv5 instead of the libp2p Kademlia DHT** ([Chapter 18](18-cl-discovery-and-peers.md))

- *Question.* Which protocol should beacon nodes use to find each other? Decided in 2019, before the unified networking specification was merged (consensus-specs PR #1328, 5 August 2019).
- *Choice.* (c). The phase0 rationale says that discv5 is "meant for peer and service discovery only" and supports "self-certified, flexible peer records (ENRs) and topic-based advertisement", while the libp2p DHT is "a fully-fledged DHT protocol/implementations with content routing and storage capabilities, both of which are irrelevant in this context".
- *Otherwise.* With (a), every beacon node would also store and serve provider records and values for others (Chapter 4, section 4.7), and capability data such as subnets would need a separate mechanism, because a multiaddress has no place for it. In its favour, (a) would have saved each client team a second protocol implementation, and libp2p's content routing (announcing that a peer provides a key) is in principle a way to look ...
- *Status.* Mainnet since genesis (1 December 2020), upgraded from discv5.0 to v5.1 before genesis (October 2020). The execution layer was still migrating from discv4 to discv5 in 2026 (Chapter 8).

**127. `Ping` and `MetaData` for live peer information, instead of the ENR or `Status`** ([Chapter 18](18-cl-discovery-and-peers.md))

- *Question.* How does a connected peer learn that the other side changed its subnets? Decided in March 2020 (issue #1637, PR #1673).
- *Choice.* (d). A specification author argued that "there might be other items in the future that we want to exchange on a regular interval.
- *Otherwise.* With (a) or (b), `Status`, a sync message (Chapter 22), would have carried unrelated data and grown with every new subnet type: `syncnets` in 2021 and the custody count in 2025 would each have changed the handshake. With (c), a connected node would depend on a separate UDP protocol, with records that can lag by minutes, to learn facts that the peer could tell it directly.
- *Status.* Mainnet since genesis (`MetaData` v1), v2 in Altair (adds `syncnets`), v3 in Fulu (adds `custody_group_count`). The specification of Izar, the post-quantum fork, defines `MetaData` v4 without `syncnets` (Section 18.5.4); mainnet still uses v3.

**128. The fork digest in the record and in every topic (and the next digest since Fulu)** ([Chapter 18](18-cl-discovery-and-peers.md))

- *Question.* How do nodes avoid peers of other chains and other forks, and how do they keep gossip of two forks apart? Decided in 2019-2020 (ENR `eth2` entry proposed on 2019-12-17; fork digest in topics through PR #1652, March 2020); extended for BPO forks in 2025 (PR #4354).
- *Choice.* (d), with the blob-parameter tweak and `nfd` for BPO forks. A client developer argued in February 2020 that broadcast messages become incompatible at forks and "it would be nice to be able to subscribe to a specific eth2 network without having to listen to all of them".
- *Otherwise.* With (a), every network that reuses version `00000000` (every testnet does) would share topics with mainnet; filtering would need a second field. With (b), the record would identify the history but the topic names would need a separate identifier.
- *Status.* Mainnet since genesis (`eth2`, topic digests). Blob-parameter mask and `nfd`: mainnet since Fulu (3 December 2025), used at BPO 1 and BPO 2.

**129. Advertise subnets in the ENR instead of using topic discovery** ([Chapter 18](18-cl-discovery-and-peers.md))

- *Question.* How does a node find peers that serve a particular subnet? Decided in December 2019 (PR #1534, `attnets` bitfield, merged 2019-12-18) for phase0; extended by `syncnets` (Altair, 2021) and `cgc` (Fulu, 2025).
- *Choice.* (b), as a stopgap that became permanent. Topic advertisement did not work: its author wrote in August 2020, "The algo in the spec doesn't really work, which is why we're not using it (in eth2)"; it was removed from the draft in 2023 as "not ready yet", and a Lighthouse developer called it "harder than you might think".
- *Otherwise.* With working topics (a), a node could ask directly for subnet 17 instead of filtering random records, and records would not need to change when subscriptions rotate. But topic registries are themselves a target: the discv5 author's view is that "there is no general solution to the sybil problem", and an attacker who fills the registrations for one topic controls whom searchers meet.
- *Status.* ENR bitfields: mainnet since genesis (`attnets`), Altair (`syncnets`), Fulu (`cgc`). Topic discovery: a new design (TopDisc, with `REGTOPIC`, `TOPICQUERY` and related messages) was merged into the discv5 specification on 15 June 2026; it is **specified**, not deployed by any consensus client as of December 2026.

**130. Custody advertisement as a count in the record, never lowered** ([Chapter 18](18-cl-discovery-and-peers.md))

- *Question.* For Fulu (specified 2024-2025): given that custody is a public function of the node ID (Chapter 23 explains that choice), what exactly does a node advertise, and may the value go down?
- *Choice.* (b), and the count never falls. The count costs 1 byte of value for every count up to 127 (5 bytes in the record with its key) and 2 bytes for 128; a list would cost 16 bytes of value (21 in the record), a large share of the 66 bytes left in a full record.
- *Otherwise.* With (a), validators' extra custody would be invisible, and a node would need extra round trips to find holders. With (c), nothing would check that a node's columns are not chosen strategically, and an attacker could claim exactly the columns it wants to withhold from a victim; the record would also be 16 bytes larger.
- *Status.* Mainnet since Fulu (3 December 2025).

**131. Leave peer limits, scoring and pruning to the clients** ([Chapter 18](18-cl-discovery-and-peers.md))

- *Question.* Should the specification define peer targets, scoring weights and pruning order, as it defines messages? Open since 2020: the phase0 text says scoring parameters are "currently under investigation and will be specified and released to mainnet when they are ready".
- *Choice.* (b), by default rather than by a single decision: the promised scoring specification never came. A developer answered a new client team in June 2026 that "the peer scoring is mostly up to implementation ... kind of self-regulating".
- *Otherwise.* With (a), behaviour would be uniform and testable: a node could predict how a peer will treat it, and a cross-client test suite could check it (developers asked for networking conformance tests in 2026). But one wrong parameter would hit every client at once, and an attacker would know the exact thresholds to stay under.
- *Status.* Unchanged since genesis (December 2020): peer management is client-specific; Fulu adds only the permission to downscore peers that fail custody requests.

**132. Publicly dialable endpoints required, not enforced, and no relays** ([Chapter 18](18-cl-discovery-and-peers.md))

- *Question.* What should the protocol do about nodes that cannot accept connections? Set in the genesis specification (2020); revisited in 2021 and 2023.
- *Choice.* (c). On enforcement, a client developer explained in 2021 that because of ISPs and VPNs "we can't make this a hard requirement without cutting off a non trivial amount of node operators", and another was "a bit wary of making it a hard requirement".
- *Otherwise.* With (a), roughly half of today's nodes (by the 2024 count) would be refused, many of them home stakers: the network would be more reachable but smaller and more concentrated in data centres (constraint 2 of Chapter 1). With (b), unreachable nodes could accept connections, which would spread the inbound load, but relayed traffic adds a hop to every message of the slot's time budget, and the relays become central ...
- *Status.* Mainnet since genesis (December 2020), unchanged. discv5 hole punching: **proposed** (v5.2 branch).


### Chapter 19. Gossipsub I: the mesh

**133. One topic per message type and subnet** ([Chapter 19](19-gossipsub-1-the-mesh.md))

- *Question.* How should the network separate message types, encodings and forks (2019-2020)?
- *Choice.* Option (b). With one topic per type, a node subscribes only to what it needs, and the router can apply per-topic rules (validation, scoring weights, mesh).
- *Otherwise.* With (a), every node would receive all 64 subnets of attestations, about 24,600 votes per slot instead of a few hundred; Chapter 21 computes that this alone needs about 19.5 Mbit/s. With (d), one client with a different encoding would split the network into groups that cannot read each other.
- *Status.* Mainnet since genesis (2020-12-01). Plain SSZ without Snappy was removed before genesis (issue #1931, July 2020) after a client's security audit called two encodings "a security risk that can result in a network partition".

**134. A mesh of degree D = 8 (bounds 6 and 12)** ([Chapter 19](19-gossipsub-1-the-mesh.md))

- *Question.* How many peers should receive the full message from each node, and how far may this number drift before the node repairs it (2019-2020)?
- *Choice.* A random mesh with `D` = 8, `D_low` = 6, `D_high` = 12. The rationale in the phase0 specification says only that these are "recommended defaults", although the libp2p defaults are 6 and 4; the specification does not record where 8 and 6 came from.
- *Otherwise.* Flooding (a) costs about 100 copies per node (section 19.1). The √(peers) rule (b) does not survive attacks: in the same evaluation it needed more than 11 s, with a p99 of 8 s, under a network-wide eclipse attack, while gossipsub v1.1 kept a p99 of 141 ms.
- *Status.* Mainnet since genesis (2020-12-01); unchanged since. One `D` serves every topic, from 144-byte sync committee messages to blocks; this single compromise is a theme of Chapter 20.

**135. Heartbeat 0.7 s and a 3-of-6 message cache** ([Chapter 19](19-gossipsub-1-the-mesh.md))

- *Question.* How often should a node repair its mesh and announce what it has, and how long should it keep full messages for requests (2020)?
- *Choice.* Option (b): `heartbeat_interval` 0.7 s, "recommended for the beacon chain in the GossipSub evaluation report by Protocol Labs", and `mcache_len` raised from 5 to 6 "to ensure that mcache is around for long enough for `IWANT`s to respond to `IHAVE`s in the context of the shorter `heartbeat_interval`" (phase0 rationale). The idea: a 12-second slot with a 4-second deadline needs repair within a fraction of a second, ...
- *Otherwise.* A faster heartbeat has a price that was measured later. ProbeLab found on Holesky that sent IHAVE messages used 23.4 % of a node's total bandwidth, and that for `beacon_block` only about one IHAVE in 100 led to an IWANT (ethresear.ch 19952 and 19686, 2024; a node with about 250 peers).
- *Status.* Mainnet since genesis (2020-12-01); unchanged as of December 2026, despite the 2024 recommendation.

**136. Full messages in the mesh, not announcements** ([Chapter 19](19-gossipsub-1-the-mesh.md))

- *Question.* Should mesh peers push full messages, or announce IDs and let each receiver pull (2019)?
- *Choice.* Option (a). The phase0 rationale: "Entire objects should be sent to get the greatest propagation speeds.
- *Otherwise.* Pulling costs three link delays per hop (announce, request, body) instead of one. In the simulator of section 19.12, announce-and-pull sends exactly one copy per node but needs 0.84 s to reach all nodes with a 1 kB message, against 0.31 s for the mesh: 2.7 times slower.
- *Status.* Mainnet since genesis (2020-12-01). A lazy-push mode for gossipsub (v2.0 draft, `IANNOUNCE`/`INEED`) is a draft that was not merged (Chapter 20).

**137. Content-based 20-byte message IDs and no origin fields** ([Chapter 19](19-gossipsub-1-the-mesh.md))

- *Question.* How should gossipsub decide that two messages are the same (2020)?
- *Choice.* Option (c), 20 bytes. Content addressing lets the network "filter unnecessary duplicates before hitting the application layer" (phase0 rationale).
- *Otherwise.* With (a), a staking operator who runs two beacon nodes for one validator would double that validator's traffic everywhere, and the origin peer of every message would be visible. With (b), one block could travel under several IDs.
- *Status.* Mainnet since genesis (2020-12-01); the topic is included since Altair (2021-10-27). In Electra "the derivation of the `message-id` remains stable". The ID is also the unit of IDONTWANT (Chapter 20). Chapter 17 has the full decision box on `StrictNoSign`, the policy that removes the origin fields.

**138. Validate before forwarding, with three results** ([Chapter 19](19-gossipsub-1-the-mesh.md))

- *Question.* Should a node forward a message before, during or after it checks it, and what should happen to the sender of a bad or unverifiable message (2019-2020)?
- *Choice.* Option (c). Without validation, an invalid message is amplified by every relay.
- *Otherwise.* With (a), one invalid 150 KiB block would cost every one of about 8,000 nodes a download and about 8 uploads before the first REJECT, and a peer could not be blamed for it. With (b), each hop would add the full processing time of the block, including the execution of its payload, and five to seven hops would pay it five to seven times in a row.
- *Status.* Mainnet since genesis (2020-12-01); extended validators came with gossipsub v1.1 (spec PR #1796, May 2020). The executable form of the conditions is a change of format, not of behaviour.

**139. Flood publishing for one's own messages** ([Chapter 19](19-gossipsub-1-the-mesh.md))

- *Question.* Should a node publish its own messages only to its mesh, or to all its peers (2020, revisited 2024)?
- *Choice.* In 2020 clients chose (b). A client developer found flood publish "handy to push own validator attestations and blocks for better propagation time", and a specification author wrote: "I think in general that we should use it across the board on our topics".
- *Otherwise.* Flood publish everywhere costs Alice 6.1 s of upload per 150 KiB block on a 20 Mbit/s line, against 8 × 0.061 = 0.49 s for 8 mesh peers. The extra 5.6 s delay everything else she sends, including her blob data.
- *Status.* A client choice, not specified by Ethereum (November 2026). Large-message publishing is now handled by other means: blobs come from the local mempool through `engine_getBlobs` and data columns are published by many nodes (Chapter 23).

**140. The maximum message size** ([Chapter 19](19-gossipsub-1-the-mesh.md))

- *Question.* How large may one gossip message be (2019, revised 2022 and 2025)?
- *Choice.* 1 MiB at genesis, 10 MiB since Bellatrix (2022-09-06), unified as `MAX_PAYLOAD_SIZE` in 2025. Bellatrix raised it because execution payloads "can validly exceed the `GOSSIP_MAX_SIZE` limit (1 MiB)": a block of about 30 million gas "filled entirely with data at a cost of 16 gas per byte can create a valid `ExecutionPayload` of ~2 MiB".
- *Otherwise.* With 1 MiB, valid blocks would have been unpublishable after the Merge. Without a global limit (d), one signed block of hundreds of megabytes, valid in signature and invalid in content, would be forwarded by every node before anyone executed it.
- *Status.* Mainnet: 10 MiB since Bellatrix (2022-09-06), current form since January 2025. Gloas (mainnet 26 January 2027) keeps it and gives each new SSZ list type a `LIMIT`.


### Chapter 20. Gossipsub II: scoring, attacks and evolution

**141. Behavioural scoring instead of identity-based admission** ([Chapter 20](20-gossipsub-2-scoring-and-evolution.md))

- *Question.* How should a gossip mesh keep attackers from taking it over, in a network where anyone may join (2019-2020, when gossipsub v1.1 was adopted)?
- *Choice.* Option (d), gossipsub v1.1, made mandatory in May 2020 (consensus-specs PR #1796). Ethereum's nodes are mostly not validators, validators do not want their IP address linked to their key, and about a million keys cannot form a mesh; "scoring needs no identity" (research notes on the alternatives).
- *Otherwise.* With (a), the 2020 testbed shows message loss and delays of 10-17 s under cold boot and covert flash attacks: missed attestations for the whole network. With (b), silent or slow peers, which break no rule, would stay in the mesh forever.
- *Status.* Mainnet since beacon chain genesis (2020-12-01), protocol ID `/meshsub/1.1.0`. The score parameters themselves were never specified (Section 20.5).

**142. Leave the scoring parameters to each client** ([Chapter 20](20-gossipsub-2-scoring-and-evolution.md))

- *Question.* Should the consensus specification fix the v1.1 score weights, thresholds and decay factors, or leave them to client teams (2020, revisited in 2021 and 2025)?
- *Choice.* Option (c), by default rather than by a recorded decision. In 2019 a Nimbus developer argued that scoring "is a client implementation detail that has no network-level implications".
- *Otherwise.* With (a), all clients would punish the same behaviour in the same way, and an honest client's bug, such as GRAFTs inside the backoff, would be detected the same way everywhere; but one wrong constant would then be wrong in every node at once, and a change of message rates (Electra's `SingleAttestation`, Fulu's 128 column topics) would need a coordinated update. With (c), what we have, a node's protection depends on ...
- *Status.* Mainnet since genesis (2020-12-01); scoring parameters are client-specific as of December 2026. Issue #2009 was closed in 2025 without values.

**143. IDONTWANT instead of announce-first** ([Chapter 20](20-gossipsub-2-scoring-and-evolution.md))

- *Question.* How should gossipsub reduce duplicates of large messages, without a new fork and without slowing small messages (2023-2024)?
- *Choice.* Option (d), libp2p PR #548, merged 2024-05-15. It is optional on both sides, so it needed no coordination; it costs nothing for small messages because it is not used for them; and it never delays a first copy.
- *Otherwise.* Option (b) removes almost all duplicates but adds a round trip per hop: 2.7 times slower for 1 kB in our simulator; in a 2025 study of the v2.0 draft, pure push needed "roughly a fourth of the time to reach the whole network" with 1 kB messages, compared with the fully lazy setting. Option (c) needs a policy for which peers to choke, and its 2022 draft never left draft status.
- *Status.* Specified in libp2p (v1.2, working draft r2 of 2026-08-30); implemented in all five consensus-layer libp2p stacks and in use on mainnet since late 2024, negotiated as `/meshsub/1.2.0`; not mandated by any consensus-layer fork as of 23 December 2026.

**144. Extensions to gossipsub instead of a gossipsub v2** ([Chapter 20](20-gossipsub-2-scoring-and-evolution.md))

- *Question.* How should gossipsub evolve for Ethereum's large and numerous messages: by a new major version that changes how the mesh pushes, or by small optional extensions (2024-2026)?
- *Choice.* Option (f). Lazy push "adds an RTT" per hop and is "strictly worse" when the network is not congested (a Lighthouse developer on PR #653, March 2025).
- *Otherwise.* With (a), the 2025 simulation suggests twice the blob throughput in a congested network, but blocks and votes would pay a round trip per lazy hop, and a small-message test took about four times as long with all links lazy. With (d) or (e), every client stack would need a large new implementation before any gain.
- *Status.* v1.3 and partial messages specified in libp2p (merged 2025-08-15 and 2026-02-26) and in the consensus specification for columns (PR #4558, merged 2026-03-25); partial messages on by default on mainnet in Lighthouse since about October 2026 (reported on the peer-to-peer call of 2026-10-21), not yet in all clients; the other proposals are open drafts, and Generalised Gossipsub was closed on 2025-11-26. Option (e) did not go away: by 27 November 2026 the Waggle draft had four implementations, and open drafts of EIP-8411 and EIP-8334 bind payload chunks and votes onto it (Chapter 34). EIP-8334 had itself moved from partial messages to Waggle on 29 October 2026. A rewritten Waggle specification was merged into `ethereum/network-specs` on 11 December 2026, with the status experimental.

**145. How a gossipsub node forwards a large message** ([Chapter 20](20-gossipsub-2-scoring-and-evolution.md))

- *Question.* Should a node keep pushing every message to its whole mesh when messages grow to a megabyte? Opened for Ethereum by network-specs #345 and #346, December 2026.
- *Choice.* Not decided. The proposals form a ladder.
- *Otherwise.* If clients keep (a), the runs say that most votes miss the block of a home proposer under PQ Orbit. With (d), pushes and announcements would be mixed at random, whether the message has just started or almost finished.
- *Status.* (b) and (c): Proposed, open pull requests with the status experimental and no review yet. A go-libp2p branch implements (b). No consensus specification asks for either.

**146. Extend gossipsub or replace it** ([Chapter 20](20-gossipsub-2-scoring-and-evolution.md))

- *Question.* For the loads of 2027 and later (megabyte payloads, hundreds of kilobytes of post-quantum votes per slot under PQ Orbit, and with later aggregation megabytes of votes and large proofs), should Ethereum keep gossipsub and extend it, or move to a purpose-built broadcast layer such as ethp2p? Debated in libp2p PRs and the peer-to-peer calls since 2025.
- *Choice.* Not decided. In practice the network moves along (a): v1.3, partial messages and EIP-8411 are the steps that are specified or drafted (Hegotá declined EIP-8411 on 10 December 2026).
- *Otherwise.* If Ethereum commits to (c) early, client teams carry two stacks for years and lose the security record of v1.1 for a design measured only in simulation. If it stays with (a) too long, the post-quantum votes and proofs meet a protocol that pays duplicates, announcements and full store-and-forward per hop: in our simulator the all-home 2 MB case takes 17.0 s with the mesh and 2.3-3.1 s with coded broadcast, and the ...
- *Status.* Under debate as of 28 December 2026. Izar, the post-quantum fork after Hegotá, needs no new protocol: gossipsub as today is its base case (All Core Devs consensus call #194, 22 December). Consensus specifications mandate `/meshsub/1.1.0`; leanSpec (last changed 2026-09-02; archived on 29 November 2026 in favour of EthLib, so it stays a record of the lean devnets) uses libp2p QUIC and gossipsub; two lean clients carry experimental, off-by-default ethp2p paths beside gossipsub; ethp2p has no EIP and no fork assignment; the strawmap of 2026-12-14 places "p2p unification" in the fork L*. Two more candidates sit between (a) and (c): Waggle, a new pubsub draft that runs beside gossipsub on the same libp2p connections (Chapter 34), and SEACAST, a dissemination schedule with bindings onto gossipsub, Waggle and its own libp2p stream (Chapter 35). In one simulator SEACAST was faster and lighter than both gossipsub and ethp2p's coded broadcast for a 1 MiB payload (Chapter 35, Section 35.10). For votes, a simulation of November 2026 found that gossipsub cannot carry one PQ-Gasper subnet to home nodes (Chapter 36).


### Chapter 21. Attestations on the wire: subnets and BLS aggregation

**147. BLS aggregation as the foundation of attestation traffic** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* Which signature scheme should validators use, given that every validator votes every epoch? Decided during the beacon chain design, 2018-2019; shipped at genesis on 1 December 2020.
- *Choice.* BLS (c). With aggregation, one message per validator per epoch gives both a fork choice and finality from the whole validator set, and the cost on chain stays one signature per group of equal votes.
- *Otherwise.* With (a), a block would carry 24,587 separate signatures for one slot, about 24,587 × 64 = 1.57 MB with Ed25519, and every node would check 24,587 signatures per slot to follow the chain. With (b), the chain would have had to cap or rotate validators from the start.
- *Status.* Mainnet since genesis (2020-12-01). Its replacement, PQ Orbit (EIP-8558), is Scheduled for the fork Izar since 22 December 2026; Izar has no date (Chapter 31, section 31.6).

**148. Subnets plus aggregators, instead of one global topic or direct delivery** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* How should about 24,600 votes per slot (30,000 at the design assumption of one million validators) reach the next proposer and every node's fork choice? Decided in 2019 with the phase 0 networking specification.
- *Choice.* (c), a two-stage pipeline. Each node pays full price only for the votes of the subnets it serves, and everybody pays a small price for about 1,024 aggregates.
- *Otherwise.* (a) costs every node about 19.5 Mbit/s and 2,050 signature checks per second at today's validator count (section 21.3), more than the home node's upload. (b) needs a public map from validators to nodes and gives other nodes no fork-choice input.
- *Status.* Mainnet since genesis (2020-12-01); unchanged apart from the message types (Electra, 2025).

**149. 64 attestation subnets** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* Into how many topics should the unaggregated votes be split? Fixed in the phase 0 specification (2019) and unchanged since.
- *Choice.* 64, equal to `MAX_COMMITTEES_PER_SLOT`. The specification's own rationale is modest: grouping "might provide better stability", and the value is "currently set to be equal to `MAX_COMMITTEES_PER_SLOT` if/until network tests indicate otherwise".
- *Otherwise.* The load on a node that serves two subnets is 2 × 24,587 / S votes per slot for S subnets. With S = 16: 3,073 votes per slot per node, four times today's 768, and four committees would share each subnet.
- *Status.* Mainnet since genesis (2020-12-01).

**150. A separate network type for one vote (`SingleAttestation`)** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* EIP-7549 (Electra) moved the committee index out of the signed `AttestationData`, so that votes of different committees with equal data can be aggregated on chain (section 21.9). How should a single vote travel after that change? Decided in October 2024 (consensus-specs PR #3900), shipped in Electra.
- *Choice.* (b). The pull request argued that "placing the validator index directly in the attestation allows verifying the signature without computing a shuffling - this closes a loophole where clients either must drop attestations or risk being overwhelmed by shuffling computations".
- *Otherwise.* With (a) the message would be 4 + 128 + 96 + 8 + 49 = 285 bytes instead of 240, about 1.1 MB more unique bytes per slot network-wide (24,587 × 45 bytes), and every node would need the committee shuffling before it could find the signer's public key. An attacker could send votes for a rarely used state and force that work.
- *Status.* Mainnet since Electra (2025-05-07). A specification fix in October 2026 (PR #5768) made the text compute the subnet from `committee_index`.

**151. A deterministic per-node backbone instead of random per-validator subscriptions** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* Who keeps every subnet populated, and how is that checked? Changed in 2023 (PR #3312), after two and a half years of the genesis rule.
- *Choice.* (b). The pull request argued that "there currently is no way to enforce validators to subscribe to long-lived subnets"; a node-ID rule can be checked by anybody, is tunable through one constant, removes the extra load on nodes with many validators, and could one day let the `attnets` field go.
- *Otherwise.* Under (a) the backbone depended on honest reporting: nearly half of the nodes served nothing, and a node with 1,000 validators served all 64 subnets and carried 32 times the load of a node with 2. Under (c), reviewers worried that pure prefixes make it easier to grind node IDs that capture one subnet.
- *Status.* Mainnet since 2023 (client releases after the spec merge of 2023-05-10). Down-scoring of nodes that do not follow the rule was deferred to "a subsequent hard fork" and is not specified.

**152. Secret self-selection of aggregators** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* How are the aggregators of a committee chosen, so that the global topic is not flooded and the aggregators cannot be attacked in advance? Decided in the phase 0 design (2019).
- *Choice.* (c). The specification gives two reasons.
- *Otherwise.* (a) puts up to 24,587 aggregates of about 555 bytes on the global topic per slot, about 54.6 MB per node with four copies, and gives Mallory unlimited valid-looking traffic. (b) is cheap to verify and needs no signature in the message, but Mallory learns the aggregators of every committee an epoch in advance and can flood their nodes during their slot.
- *Status.* Mainnet since genesis (2020-12-01). Note: the text of EIP-7251 (Electra) says that it "changes the VRF lottery to consider weight", but the Electra specification does not modify `is_aggregator`; the lottery still counts validators, not balance.

**153. About 16 aggregators per committee** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* How many aggregators should each committee expect? Set in phase 0 as `TARGET_AGGREGATORS_PER_COMMITTEE` = 16.
- *Choice.* 16, for redundancy against offline and malicious aggregators. The specification gives no derivation.
- *Otherwise.* Table 21.1 - Aggregator target versus risk and load (384-member committees, all members online) | Target | Modulo | P(no aggregator) | Committees lost per epoch | Aggregates per slot | |---|---|---|---|---| | 1 | 384 | 0.37 | 752 | 64 | | 4 | 96 | 0.018 | 37 | 256 | | 16 | 24 | 8.0 × 10⁻⁸ | 0.00016 | 1,024 | | 64 | 6 | 3.9 × 10⁻³¹ | ≈ 0 | 4,096 | With a target of 4, about 37 of 2,048 committees per epoch would lose ...
- *Status.* Mainnet since genesis (2020-12-01); the role ends at Izar. PQ-Gasper, which is not scheduled, uses 4 sampled aggregators per committee (Chapter 28).

**154. Gossip complete signed votes, not the data and the signatures separately** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* All honest votes of a committee carry the same 128-byte `AttestationData`. Should the network send it once and then only signatures? Proposed on ethresear.ch (post 19157) and discussed in March-April 2024.
- *Choice.* (a), no change. Client developers objected that a signature without its data cannot be checked, so the node must wait for the second message: "Need a DA layer for the signed messages ...
- *Otherwise.* With (b), each subnet would carry one 128-byte data message plus about 384 messages of a 96-byte signature, an 8-byte validator index and a short reference to the data, so roughly half the payload bytes per vote, as the proposal said. But every vote whose data message arrived late would wait, or be dropped, and an attacker could send signatures that refer to data nobody has.
- *Status.* Rejected for the BLS design (2024). Two related ideas came back in 2026. "Bundled Attestation Propagation" removes duplicate bytes on the subnets (EIPs pull request #11905, open on 23 December 2026). In EIP-8243, one operator sends one batch for several of its validators (Draft, declined for Hegotá). PQ Orbit with its 256 votes per slot makes both less urgent.

**155. Aggregate across committees only in the block (EIP-7549)** ([Chapter 21](21-attestations-and-bls-aggregation.md))

- *Question.* Votes of 64 committees in one slot are mostly identical except for the committee index. Where should they be combined? Decided for Electra; mainnet since 7 May 2025.
- *Choice.* (b). EIP-7549's goal was fewer signature verifications for consensus rules and proofs, and moving the index out of the signed data was enough for that.
- *Otherwise.* With (a), the block spends 17,728 bytes instead of 3,310 on one slot's votes, and a verifier needs 64 pairing checks instead of 1. With (c), the network would need one more gossip round inside a 12-second slot that has no free time (section 21.11).
- *Status.* Mainnet since Electra (2025-05-07).


### Chapter 22. Request/response, sync and light clients

**156. Request/response over libp2p streams instead of gossip or a DHT** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* How should a beacon node obtain data that gossip no longer carries: missed blocks, the peer's view of the chain, peer metadata? Settled in 2019 for the phase0 networking specification (consensus-specs PRs #935, #1281 and #1328, merged 2019-08-05).
- *Choice.* (c). Every honest peer already has the recent chain, so there is nothing to look up; the libp2p connection is already authenticated and encrypted (Chapter 17); a stream per request gives natural back-pressure and a clear end.
- *Otherwise.* (a) costs about 10,000 times more traffic per repair, as computed above. (b) adds several lookup hops to every block request and gives each hop a chance to censor; it would help only for data that few nodes hold, which is exactly why Portal-style designs were discussed for *expired* history (Chapter 12) and not for recent blocks.
- *Status.* Mainnet since genesis (1 December 2020).

**157. One protocol ID per message type, versioned with ordinals** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* Should all requests share one long-lived protocol with method IDs and request IDs in the payload, as devp2p does (Chapter 9), or should each message type be its own libp2p protocol? Decided in consensus-specs PR #1281 (July 2019).
- *Choice.* (b). The phase0 rationale gives seven reasons: libp2p routes each stream to a self-contained handler, "like HTTP handlers"; each request is versioned on its own; clients may support a subset of requests; clients signal exactly which requests and versions they support; backward compatibility is chosen per request; specification changes can be deployed independently, without "the cartesian product of RFCs in-flight, ...
- *Otherwise.* With (a), every request would save one multistream-select round trip and about 128 bytes of negotiation (Chapter 17), which matters on high-latency links. But every fork that changed one message would have forced a new version of the whole protocol.
- *Status.* Mainnet since genesis.

**158. The header is the uncompressed SSZ length, and Snappy uses frames** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* What should the length prefix measure, and which Snappy format should req/resp use? Debated in February 2020, settled by consensus-specs PR #1606 (merged 2020-03-09).
- *Choice.* (B) with frames. With (A) a writer must compress the whole object before it can write the first byte, which the same developer described as "3 copies ... of the chunk in memory.
- *Otherwise.* With (A), a 10 MiB block would be held in memory in compressed and uncompressed form on both sides, and a reader could not check the announced size against the SSZ type before decompressing. Without any prefix, a reader would learn the size only by decompressing, which is exactly the "decompression bomb" the size rules exist to stop.
- *Status.* Mainnet since genesis; the same framing carries blob sidecars and data columns (Chapter 23).

**159. `Ping` and `MetaData` beside `Status`, and no `hello` message** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* How should connected peers exchange information that changes during a connection (subnet subscriptions) and check liveness? And should there be a greeting message with the client name and version? Debated December 2019 to March 2020 (issues #1531 and #1637, PR #1673).
- *Choice.* (c). A specification author argued on 2020-03-20 that "there might be other items in the future that we want to exchange on a regular interval.
- *Otherwise.* With (a), every ping would carry 92 bytes of chain view that rarely changes, and every new field (custody count in Fulu) would have forced a new `Status` version. With (b), a subnet change would take a discovery round trip to become visible.
- *Status.* Mainnet since genesis; `MetaData` is at version 3 since Fulu. Version 4 without `syncnets` is Scheduled with the fork Izar, which has no date.

**160. Rate limiting by withholding chunks, without an error code and without timeouts** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* What should a server do when a client asks too much, and what should a client do when a server is slow? Debated from 2020 (PR #1577) and 2021 (PR #2690); settled by PR #3767 (merged 2024-10-31), which also deprecated the timeouts; PR #4532 (2025-08-27) removed them from the configuration.
- *Choice.* (d). A Nimbus developer argued in 2020: "if a rate limiting error is added to the spec, then it's expected that clients will implement back-offs - that in consequence means that hammering small requests until rate limited is an expected behaviour".
- *Otherwise.* The best argument for (a) came from a Lighthouse developer: a slow response looks like a timeout, and the slow server gets penalised; "Having an RPC rate limit message distinguishes the two". With (d) a client cannot tell a rate-limiting server from a congested one, which the specification accepts because the client must handle slow peers anyway.
- *Status.* Mainnet (specification text since PR #3767, October 2024). Clients still use internal timeouts; a Lighthouse developer said in August 2025 that Lighthouse uses 10 s.

**161. The server picks the branch, and an empty response is just the end of the stream** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* What should a block response contain when slots are empty, when the server lacks blocks, or when the chain has forks? Debated in December 2019; written into the phase0 specification.
- *Choice.* Option 0 and option (ii). A missing block is not an error, so option 2 is "unnatural".
- *Otherwise.* With `null` markers (option 1) a client might *trust* a claim that a slot is empty and import a chain with a hole that is really a withheld block; the protocol would carry a signal that cannot be believed. With requester-chosen branches (i), a request for a pruned branch would fail, and the client would need another round trip to learn the new head.
- *Status.* Mainnet since genesis.

**162. Checkpoint sync as the normal path (social trust in a recent checkpoint)** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* How should a new beacon node start? Proof-of-stake security already required some recent trusted input; the question was what form it takes and whether a full sync from genesis remains the norm. Discussed in the phase0 specification (2019-2020) and in the beacon API channel in 2022.
- *Choice.* (c). The specification expected the full state to be "the dominant UX strategy".
- *Otherwise.* With (a), a fresh node can be captured by a long-range attack, and the attack gets easier every year as more old keys belong to exited validators. With (b), the safety is the same as (c) but a node must download about 15.7 million slots, around 122,500 requests of 128 blocks, from the few peers that still keep all blocks (Section 22.8), which takes hours to days.
- *Status.* Mainnet practice: client teams compared their checkpoint-sync implementations in 2022, and the beacon API download of the finalised state is the common path (first release dates per client not verified here). The procedure for distributing and checking checkpoints is not specified.

**163. Fixed retention windows for blocks, blobs and columns** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* How much history must every node serve to peers, and on what basis? Blocks: settled for phase0 (issue #2116, "BlocksByRange under WS sync"); blobs: EIP-4844 (Deneb, 2024); columns: EIP-7594 (Fulu, 2025).
- *Choice.* (c) for blocks and (d) for blobs and columns. For blocks, the window follows from the security argument: a checkpoint must lie within the period, so nobody needs older blocks to sync, and the worst case covers any validator set size and any `SAFETY_DECAY` a user might choose.
- *Otherwise.* With (a), every node would store the full history: at 80 KiB per block, five years of blocks are far more than the 80 GiB of the window, and the network would still have no rule for who must keep it. With (b), the window would move whenever the formula changes (as it does in Electra and Gloas), and a node with a slightly old checkpoint could find no peer to backfill from.
- *Status.* Blocks: Mainnet since genesis; the Gloas formula gives 14,299 epochs from 26 January 2027 (Scheduled). EIP-8383, "Reduce CL Block Retention Window", was declined for Hegotá. Blobs: Mainnet since Deneb (13 March 2024). Columns: Mainnet since Fulu (3 December 2025).

**164. Optimistic block import while the execution client syncs** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* How should a consensus client sync when its execution client cannot yet validate payloads? Settled for Bellatrix (the Merge, 2022).
- *Choice.* (c), "opt-in and backwards compatible", and "a stop-gap measure ... until future Ethereum roadmap items are implemented (e.g., statelessness)". The rationale: (a) "would keep user in limbo for several hours and would increase time of the sync process as batch sync has more opportunities for optimisation than the lock step"; (b) brings "their own set of complexities" and "may also restrict nodes from syncing from ...
- *Otherwise.* With (a), a new node would wait for snap sync with nothing to show and then do a second, slower pass. With (b), every beacon node would depend on the light-client data being served, which, as Section 22.10 shows, is optional and patchy.
- *Status.* Mainnet since the Merge (15 September 2022; the rules shipped with the Bellatrix fork of 6 September 2022). The version per payload is Scheduled with Gloas (26 January 2027). Chapter 12 (Section 12.6) gives the execution client's side of the same deadlock, and Chapter 13 the Engine API calls involved.

**165. Light-client data over libp2p gossip and req/resp** ([Chapter 22](22-reqresp-sync-light-clients.md))

- *Question.* How should light clients get sync-committee updates? Debated in December 2021, implemented first by Nimbus (May 2022) and specified in consensus-specs PR #2802 and its successors.
- *Choice.* (b), in addition to a REST API in the beacon API. A participant noted that "the middle approach has had the most mindshare ...
- *Otherwise.* (a) is simpler, since "client asks for what they need, all servers respond", and in practice many wallets do rely on HTTP providers; but it puts trust and availability in a few operators. (c) needed a separate network that had to be kept alive: the Portal beacon network channel was archived in July 2026.
- *Status.* Gossip topics and req/resp protocols: Mainnet since Altair (27 October 2021), optional to serve. They end with the sync committees at the fork Izar (Scheduled, no date; Section 22.11). Portal beacon network: Abandoned.


### Chapter 23. Blobs and data availability: from sidecars to PeerDAS and beyond

**166. Blobs as sidecars, not inside the block** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* In 2023, for Deneb: should blob data be part of the beacon block, or travel as separate messages that the block only commits to?
- *Choice.* Sidecars. The Deneb networking FAQ gives the main reason: "forward compatibility for further data increases by black-boxing `is_data_available()`: with full sharding `is_data_available()` can be replaced by data-availability-sampling (DAS) thus avoiding all blobs being downloaded by all beacon nodes".
- *Otherwise.* With blobs inside the block, a 6-blob block would have been about 0.8 MB larger, and every hop of block gossip would have had to receive the whole message before validating and forwarding it. PeerDAS would have needed a change of the block structure instead of a new implementation of one function.
- *Status.* Mainnet since Deneb (2024-03-13) as blob sidecars, since Fulu (2025-12-03) as column sidecars. Gloas (Scheduled for mainnet on 2027-01-26, section 23.10.4) drops the header and the inclusion proof again, because a node then checks a column against the bid in the block.

**167. Sender-computed cell proofs and the 6-blob cap per transaction** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* For Osaka (2025): who computes the 128 cell proofs of each blob?
- *Choice.* The sender. EIP-7594: "computing the cell proofs for a blob is an expensive operation, which a block producer would have to repeat for many blobs.
- *Otherwise.* With builder-side proofs, a block with 21 blobs would need 21 × 128 = 2,688 proofs computed between the moment the builder picks the transactions and the moment it publishes the block, in the most time-critical seconds of the slot. Sender-side proofs move this work out of the slot, but they broke something: transactions signed in the old EIP-4844 wrapper format stopped propagating after Osaka (a Discord report of ...
- *Status.* Mainnet since Osaka (2025-12-03).

**168. Custody as a public function of the node ID, scaled by stake** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* For Fulu: how does each node learn what to store, and how do others learn what it stores?
- *Choice.* (b), with a count that grows with stake. A public function lets every peer check custody without extra messages, and lets discovery find peers for every column by filtering ENRs.
- *Otherwise.* With private random custody, a node would need an extra round trip per peer to learn what the peer holds, and scoring a peer for not serving a column would be impossible: the peer could always say "not mine". The price of the public function is privacy: an attacker knows exactly which columns each node samples and can target one node by publishing exactly its columns (section 23.5.3).
- *Status.* Mainnet since Fulu (2025-12-03).

**169. Subnet sampling only; peer sampling dropped from Fulu** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* In July 2024, while PeerDAS devnets struggled: should the fork choice depend on random peer sampling by request/response, or only on the columns a node gets from its subnets?
- *Choice.* (c). D'Amato argued on the research Discord (2024-07-31) that "the current protocol minus peer sampling is precisely SubnetDAS, where custody = subnet sampling", and proposed raising full-node sampling to 8: "with 8 out of 128 we still get an 8x bandwidth reduction".
- *Otherwise.* With peer sampling, a node could download fewer bytes and its samples could be secret per slot, so an attacker could not target one node by publishing only its columns. But every slot would depend on dozens of request/response round trips to random peers finishing before the attestation deadline, and on those peers holding the right columns.
- *Status.* Mainnet since Fulu as subnet sampling. Peer sampling remains a possible later optimisation that clients could adopt one by one (Idea).

**170. Rely on the execution-layer pool for blob data** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* From 2024 (Deneb `getBlobsV1`) to 2025 (Fulu distributed publishing): should the consensus layer get blob data only from its own gossip, or also from the execution-layer pool, which already holds most of it?
- *Choice.* (c) in Fulu. The measurements above show that the data has usually crossed the network already; sending it again on the critical path wastes the slot's scarcest resource, the proposer's uplink.
- *Otherwise.* With gossip only, the 2.3 s minimum upload of the example above would sit on every home proposer's critical path at 21 blobs, and more at higher counts. The reliance has costs too.
- *Status.* `getBlobsV1` mainnet since Deneb; `getBlobsV2` and distributed publishing mainnet since Fulu (2025-12-03). `getBlobsV3` is specified in the Osaka Engine API document and partly implemented; `getBlobsV4` belongs to the sparse blobpool (section 23.10.2).

**171. Subnets of gossip for dispersal, not a distributed hash table** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* Before PeerDAS (2023-2024): how do samples get from the builder to the nodes that must hold them, and how does a node find a sample?
- *Choice.* (b). Simulations by the Codex team, calibrated on the IPFS DHT (ethresear.ch topic 18732 and arXiv 2402.09993, February 2024), found that looking up 70-80 samples took "a couple of seconds", but seeding a 256 × 256 block of about 262,000 samples from one builder "was problematic in the timeline of one slot"; "just seeding tens of thousands of samples ... already took several minutes".
- *Otherwise.* A DHT would have given random, cheap lookups and fine-grained samples, which suits peer sampling. It would also have put a multi-round lookup protocol with known eclipse problems (Chapter 4) on the critical path, and by the Codex numbers the builder could not have seeded a block within a slot.
- *Status.* Mainnet since Fulu (2025-12-03). The DHT approach is abandoned for Ethereum's DAS.

**172. Blob-parameter-only forks** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* For Fulu (2025): how should blob capacity be raised once PeerDAS is live?
- *Choice.* (c). EIP-7892: "a typical hard fork implementation requires thousands of lines of boilerplate"; BPO parameters can be tested without code changes; on-chain voting is too slow (the "gas limit increase to 36M took nearly a year").
- *Otherwise.* With regular forks, each capacity step would wait for a fork slot on the roadmap, months apart. With on-chain voting, capacity could drift up faster than client networking can carry, without coordination; it would also give no clean network partition at the change.
- *Status.* Mainnet since Fulu; used twice (2025-12-09, 2026-01-07). On 23 December 2026 the schedule in `configs/mainnet.yaml` has no third entry.

**173. One dimension before two** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* For the first DAS fork (decided 2024): extend blobs in one dimension or two?
- *Choice.* (c). The staged path reduces "the complexity and risk of each upgrade" (D'Amato, topic 18046).
- *Otherwise.* 2D would sample better: Wagner and D'Amato (topic 22762) find that "the 2D approach or 1D with small cell sizes offer the best sampling properties", and D'Amato estimated 2D about 3 times more sample-efficient at 32 field elements per cell, but "only ~50% worse" for 1D once custody is counted (Discord, 2025-08-04). It would also distribute repair.
- *Status.* 1D column sampling on mainnet since Fulu. 2D remains research (Proposed); RowDAS (section 23.10.3) was the first FullDAS-derived step proposed for a fork; it was Declined for Inclusion in Hegotá (EIP-8081).

**174. Cell-level deltas inside gossipsub, not new topics or new requests** ([Chapter 23](23-blobs-and-data-availability.md))

- *Question.* In 2025-2026: how can nodes exchange only the cells their peers miss?
- *Choice.* (e). The EIP-8136 alternatives section explains the others: per-cell messages need a 20-byte message ID per cell, and IDONTWANT "would always race against the peers pushing the same cells"; a new request method risks "only increasing network and compute load rather than reducing it"; a new protocol is "too big a change...
- *Otherwise.* Per-cell messages would multiply message counts by up to 21 at today's limit, and FullDASv2 already identified per-message overhead as the main cost. The chosen design has its own costs: an extra request round trip at the first hop when nothing is pushed, and a scoring problem found on devnets.
- *Status.* Mainnet in the clients that enable it; it needs no fork. EIP-8136 is in Last Call and listed among the networking EIPs of Glamsterdam (EIP-7773). Lighthouse made it default on Hoodi and Sepolia in June 2026 and turned it on by default on mainnet in October 2026 (reported in a call summary, not confirmed in release notes). Prysm merged default-on for Fulu and Gloas to its development branch on 2026-09-29. Teku was behind in September 2026. On 22 December 2026 Mikhail Kalinin called partial messages "already battle-tested and used on the mainnet today" (ACDC #194, 01:21:39).


### Chapter 24. Attacks, privacy and measurement

**175. Keep DNS node lists after the 2026 poisoning** ([Chapter 24](24-attacks-privacy-measurement.md))

- *Question.* After a published attack used the DNS list as an entry point, should clients keep using it? Discussed by execution-client developers in July and August 2026.
- *Choice.* (b), with work on (c) left open. Developers argued that the list adds resilience when the DHT is unhealthy; one said, "I would argue the DNS is part of our resilience".
- *Otherwise.* Under (a), a new node would depend on a handful of bootnodes and on a DHT that Table 24.2 shows is itself attackable; a DHT outage or a bootnode failure would leave new nodes with no fallback. Under (b) without hardening, the list stays a single trusted crawler: whoever fools it reaches every node that starts from it, which is exactly the population (fresh installs, restarted nodes) that eclipse attacks prefer.
- *Status.* Mainnet (geth, Besu); the 2026 decision keeps it as a fallback. No hardening is specified as of November 2026.

**176. No stake-weighted peering** ([Chapter 24](24-attacks-privacy-measurement.md))

- *Question.* Should a node give network capacity to peers in proportion to their stake, as a defence against Sybils and spam? Implicit in the design of both networks; argued again whenever another chain adopts it.
- *Choice.* (a). Most Ethereum nodes are not validators; about 790,000 validator keys cannot form a membership mesh; and, above all, stake-weighted networking needs to know which node holds which stake.
- *Otherwise.* Under (b) or (d), spam resistance on the leader path would be strong: a Sybil without stake would get nothing. But every node would have to prove its stake on the network layer, so every validating node would announce itself; with Ethereum's public proposer schedule, an attacker would then have a list of addresses to flood, slot by slot.
- *Status.* Mainnet design since 2015 (execution layer) and 2020 (consensus layer). The only stake-derived gate on the network is in message validation, for example the aggregator selection proof.

**177. A public proposer schedule instead of a secret leader election** ([Chapter 24](24-attacks-privacy-measurement.md))

- *Question.* Should the protocol hide who proposes each slot until the block appears? Open since before genesis; Whisk was the concrete proposal from 2022 until its specification was removed in March 2026.
- *Choice.* (a), by default rather than by a recorded vote. EIP-7441 itself names the costs of (b): significant though constant data and computation, a dependence on RANDAO that keeps its biasing problems, builders that "will not know the next proposer validator index" for a pre-registered fee recipient, and block explorers that can no longer attribute missed slots.
- *Otherwise.* With (b), Mallory's chain of section 24.1 would lose its first link for proposals: she could still locate validators by their votes, but not know which one proposes at slot N. Every block would carry shuffle proofs and an opening proof, and the state would carry a tracker and a commitment per validator.
- *Status.* Whisk: **Abandoned** - EIP-7441 Stagnant; feature specification removed from consensus-specs on 2026-03-06 (PR #4977) because no upgrade was likely to include it; the last research work in the sources is the benchmark of July 2024. Public proposer lookahead: mainnet since Fulu (3 December 2025).

**178. No network-level anonymity in the base protocol** ([Chapter 24](24-attacks-privacy-measurement.md))

- *Question.* Should Ethereum's networks hide who sends a message, as a property of the protocol rather than of the operator's setup? Raised before genesis (2020) and repeatedly since.
- *Choice.* (a). The consensus layer runs on deadlines of a few seconds, and every studied anonymity layer either adds seconds (b, c, d) or gives weak guarantees (e).
- *Otherwise.* With (b), each vote would gain the multi-second delay the PSE study estimated; against a 4 s attestation deadline that means missed votes, which costs validators more than the attacks it prevents. With (c), the eclipse defences of section 24.2 would weaken, because onion addresses are nearly free.
- *Status.* Mainnet design (no anonymity layer). SPREAD: experimental libp2p extension since 2026-10-09, not in any Ethereum specification. The ethp2p effort lists privacy as one of its layers (Chapter 32).


## Part V - The post-quantum era


### Chapter 25. The quantum threat and Ethereum's exposure

**179. 160 bits as the long-term security level** ([Chapter 25](25-the-quantum-threat.md))

- *Question.* How much work should an attack on Ethereum's new signatures cost, and so how wide should their hash values be? Decided between 7 and 14 December 2026.
- *Choice.* 160 bits. Vitalik Buterin's post of 14 December 2026 gives the basic reason to go above 128: "the need to be really sure about security for a long period of time, in the face of great uncertainty about AI cryptanalysis capabilities on hashes".
- *Otherwise.* At 128 bits a validator signature would be about a third smaller, and no known attack would break it. But a better attack on Keccak would have less distance to cover, and a second migration would be needed.
- *Status.* Specified in both signature schemes; an audit of each is running. For the rest of Ethereum it is a long-term goal, "not soon, but eventually". On the testing call ACDT #107 of 14 December, Kevaundray Wedderburn of the EF said: "we're moving from 144 to 160 bits of security, and this will sort of be the new standard for the Ethereum protocol".

**180. Hash-based signatures as the long-term base, not lattices** ([Chapter 25](25-the-quantum-threat.md))

- *Question.* Which family of post-quantum signatures should Ethereum build on: for validators first (2024-2026) and then for accounts (2026)?
- *Choice.* Hash-based, for both layers. The EF researchers who designed the validator key registry (ethresear.ch 25040, June 2026) wrote that hash-based signatures "stand out due to their conceptual simplicity, ease of implementation, and reliance on highly conservative ... assumptions", while lattice parameter selection "is highly complex".
- *Otherwise.* Lattices would give smaller objects. A Falcon-512 signature is 666 bytes against 2,264 for leanXMSS and 6,772 for leanSPHINCS.
- *Status.* Chosen direction: leanXMSS in the lean devnets, and Scheduled for Izar (EIP-8530). leanSPHINCS is part of frame transactions (EIP-8141), Scheduled for Hegotá. Both schemes are specified and under audit (Section 26.9). In the discussion of the registry post, a lean specification maintainer wrote that "even the signature scheme itself is not 100% confirmed".

**181. A stateful scheme for validators, a stateless scheme for accounts** ([Chapter 25](25-the-quantum-threat.md))

- *Question.* Should consensus and execution use the same hash-based scheme? Decided on the transaction-signature call of 2026-05-13.
- *Choice.* Split. A validator signs few messages per slot from one client, and signing two conflicting ones would be slashable anyway, so keeping track of used one-time keys is cheap.
- *Otherwise.* Stateless signatures for validators would cost about 3 times the bytes (6,772 against 2,264) and about 7 times the hashing to verify (920 against 126 Keccak-f permutations). Both costs multiply with every vote in every slot.
- *Status.* Scheduled: leanSPHINCS for Hegotá, leanXMSS for Izar. Both schemes are under audit; neither runs on mainnet.

**182. Start now rather than wait for a clear quantum signal** ([Chapter 25](25-the-quantum-threat.md))

- *Question.* When should Ethereum begin an expensive, multi-year migration whose deadline is unknown? Debated since 2024; sharpened in November 2026 by the pqai27 proposal and the ACDC call of 12 November, and again in December 2026 by the claims of a classical attack on elliptic curves (Section 25.9.3).
- *Choice.* (c), with strong pressure towards (d), and (b) as insurance. The EF post-quantum team argues from lead time: "Upgrading decentralized global infrastructure takes many years.
- *Otherwise.* With (a), the time between the signal and the attack could be shorter than one fork cycle, let alone the several forks that Part V describes. Every account and validator key would be exposed at once.
- *Status.* Agreed as a direction (ACDC #191, 12 November 2026); accelerated since 3 December 2026 (ACDE #250). The post-quantum changes are Scheduled for Hegotá and Izar. Neither fork has a date.

**183. Hegotá as a minimal post-quantum fork** ([Chapter 25](25-the-quantum-threat.md))

- *Question.* What should Hegotá, the fork after Glamsterdam, contain once the threat looked nearer? Raised by the pqai27 proposal in November 2026; decided on four calls between 3 and 22 December 2026.
- *Choice.* (c). FOCIL's champions, Thomas Thiery and Jihoon Song, withdrew it on ACDE #250: "Today we have decided to withdraw our support for FOCIL as a headliner for Hegota." The reason given was the threat: "given the recent announcements ... from, you know, the NSA and sort of, like, the joint statement for… from major U.S. companies", and "there are some more concrete threats and classical attacks to cryptography from the ...
- *Otherwise.* With (a), Ethereum would gain censorship resistance from inclusion lists in 2027, and work that was nearly ready would ship: EIP-7805 had been rebased onto ePBS on 28 November. The price would be a larger cross-layer fork, built by the same engineers as the post-quantum work, at a time when developers spoke of a fork within months.
- *Status.* Decided. FOCIL is Declined for Hegotá (EIP-8081) and stays as a feature draft in `specs/_features/eip7805/`. No later fork is named for it. About 20 more proposals were declined to keep the fork small.

**184. A clean-slate lean consensus instead of patching the beacon chain - and the turn back** ([Chapter 25](25-the-quantum-threat.md))

- *Question.* Should the post-quantum consensus layer be a new design shipped in one large fork, or a sequence of changes to the beacon chain? Asked in November 2024; answered differently in November 2026.
- *Choice.* First (b): the lean programme argued that batching avoids "living for many years with an increasingly complex intermediate design", and a new chain has no legacy; one client team said of 4-second slots, "We don't have any baggage". In 2026 the plan moved to (c).
- *Otherwise.* Pursuing (b) to mainnet would have meant waiting for a chain that, in its September 2026 specification, still had no execution payload, deposits, slashing or rewards; the strawmap's FAQ tied "the bigger lean consensus fork" to L* (mid 2029). Pursuing (a) from the start would have saved two years of parallel work.
- *Status.* Lean consensus: Devnet (pq-devnet-0 to 5, October 2025 to July 2026), specification frozen since 2026-09-02, repository archived on 2026-11-29. Mainnet path: the beacon chain, changed step by step. Hegotá and Izar are Scheduled; the steps after them are open.


### Chapter 26. Hash-based signatures, from zero to leanSig

**185. Target-sum encoding instead of the Winternitz checksum** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How to stop forward-walking forgeries in the one-time signature; chosen for leanSig in 2025 and kept in leanXMSS and leanSPHINCS in 2026.
- *Choice.* (c). The encodings come from ePrint 2025/055 (Drake, Khovratovich, Kudinov, Wagner).
- *Otherwise.* With (a), a base-16 key over a 256-bit digest needs 3 extra chains (96 bytes) and a verifier cost that varies by message (422 to 587 hash calls in the experiment), so a circuit must be sized for the worst case. With (b), signing is cheapest (about 93 tries in the experiment's base-16 set) but the verifier walks the mean: 120 steps instead of 80 in leanXMSS.
- *Status.* Specified in leanSpec (the KoalaBear/Poseidon parameter set run on the pq-devnets), in leanXMSS (T = 160) and in leanSPHINCS (T = 375), state of 22 December 2026; both are under audit.

**186. LeanXMSS with 80 chains of 4 positions, not 40 chains of 16** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Which base the one-time keys of leanXMSS use. It was set with the 160-bit parameters on 14 December 2026 (lean-xmss commit `5856693`; the 18-byte drafts before it had 72 chains of 4).
- *Choice.* (a). The repository gives no comparison and no reason.
- *Otherwise.* (b) saves 40 chain values: 4 + 20 + 40 × 20 + 640 = 1,464 bytes instead of 2,264, 35 % less, or about 19.7 MB less per slot at 24,600 votes (24,600 × 800 bytes). That is the honest case for (b).
- *Status.* Specified (ethereum/lean-xmss, 22 December 2026), under audit.

**187. The leaf index comes from the protocol clock** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How does a validator choose the leaf for each signature, so that no leaf signs two messages? Discussed on Discord in August 2025 for lean consensus. The beacon-chain draft took the same answer in November 2026 and gave it up in December 2026 (the box at the end of Section 26.6.4).
- *Choice.* (b), for lean consensus. The argument, from the August 2025 discussion and the registry post: the protocol already forces a validator to sign at most once per slot or epoch, so the clock is a counter that every honest validator keeps anyway, and "this strict timeline allows us to bypass the significant verification overhead of fully stateless schemes" (ethresear.ch 25040).
- *Otherwise.* With (a), every signer would need a crash-safe counter that never goes back, and a counter stored in the beacon state would need a state write for every signature: about 24,600 extra updates per slot at today's validator count. Nothing would stop a restored backup from reusing a leaf.
- *Status.* Specified for lean consensus: leanSpec (leaf = slot, pq-devnets). The beacon-chain drafts followed it until 4 December 2026. Since 5 December they use option (a), and so does Izar (Scheduled).

**188. Two keys or one key with leaf ranges** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* A validator must sign several message types in one slot. How do they get distinct leaves?
- *Choice.* Lean consensus chose (a) from pq-devnet-4 onwards; the call notes called it the long-term "dual key system with independent lifetimes". The beacon chain needs only one registered key per validator: EIP-8483, Scheduled for Hegotá, registers one leanXMSS key for each BLS key.
- *Otherwise.* With (a) on the beacon chain, each validator would register two or more 40-byte keys. That doubles the key part of the state (786,795 × 40 bytes, about 31.5 MB more) and key generation.
- *Status.* (a) Devnet (pq-devnet-4 and pq-devnet-5). (d) Scheduled for Izar (`specs/izar/validator.md`). (b) Replaced.

**189. A leaf counter in the validator client instead of slot-derived leaves** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Who chooses the leaf of a beacon-chain signature, and does the verifier check the choice? Decided on the PQ consensus-layer breakout call #7 on 4 December 2026.
- *Choice.* (c), first in the `pq` branch (commit `60f3e77`, 5 December 2026) and then in Izar. The call's transcript gives the argument.
- *Otherwise.* With (a), a broken leaf could sign only for its own slot ("kind of a security countermeasure", in the words of the call), a validator client would need no record beyond its slashing-protection database, and a verifier could reject a misplaced signature early. But every key would hold 21,038,400 leaves per year against about 82,700 that a validator uses, about 250 times more key generation for a distributed validator.
- *Status.* Scheduled for Izar (`specs/izar/validator.md`). The guide's counter is "a minimal example". A format to move the record between clients, EIP-8559, is a draft of 14 December 2026 (Section 26.7.1). EIP-8530 still describes fixed leaves (read on 23 December 2026). Lean consensus keeps leaf = slot.

**190. LeanXMSS keys pruned to the first 2^b leaves** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How may a signer build a key with fewer than 2^32 leaves, and should the verifier know? Changed on 17 December 2026 (lean-xmss commit `9e648aa`, "Pruned keys: leaf indices [0, 2^b)").
- *Choice.* (c). The commit gives no reason in words.
- *Otherwise.* With (a), every validator would pay about 2^40 permutations before its first signature, even one that needs 250,000 leaves. With (b), a signer could start a new key where an old range ended, but the proofs did not cover such keys and a range needs two numbers in P.
- *Status.* Specified (ethereum/lean-xmss, 22 December 2026), under audit.

**191. Lifetime 2^32 with a top-bottom split** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How many leaves should a validator key have, and how can a signer handle them? Decided in August 2025 (`LOG_LIFETIME = 32` in leanSpec). leanXMSS kept 2^32 leaves in all its drafts: as two layers of height 16 in November 2026, and as one tree of height 32 since 5 December 2026.
- *Choice.* 2^32. The path length is fixed whatever window a validator prepares, so "Keys and signatures with different activation times look the same to an outsider" (a leanSig author on Discord); one format fits all validators; and the split keeps memory at O(√lifetime), a few megabytes.
- *Otherwise.* With 2^20 leaves and one leaf per slot, a key would last 146 days at 12-second slots and 49 days at 4 seconds (experiment table), so every validator would re-register a key several times per year, each time through cold storage and an on-chain operation; but the path would be 12 hashes shorter (384 bytes with 32-byte hashes, 240 bytes with the 20-byte hashes of leanXMSS) and key generation about 4,000 times cheaper. ...
- *Status.* Specified: leanSpec `LOG_LIFETIME = 32`; leanXMSS one tree of h = 32 (ethereum/lean-xmss, 22 December 2026; under audit, Section 26.1).

**192. The Lean code as the normative specification** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Which text defines leanXMSS (and leanSPHINCS): the one a client implements and an auditor checks. Settled when the schemes moved to their own repositories, 7 and 8 December 2026; a stub text specification was removed on 11 December (lean-xmss commit `64eb0f6`, "formal/Scheme/Spec.lean is normative").
- *Choice.* (c). The repositories state the choice ("normative", "authoritative") but give no reason in words.
- *Otherwise.* With (a), a reader without Lean would have an easier text, but every difference between the text and the proved code would be a possible bug; the leanVM drafts had such a split. With (b), many more engineers could run the specification, but a proof would be about another text.
- *Status.* Specified (both repositories, 22 December 2026); both schemes under audit.

**193. The leaf index inside the signature** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Does the leaf index travel in the signature, or does the verifier get it from elsewhere? Taken out on 11 December 2026 (lean-xmss commit `8bb05c9`, "verify: take leaf index explicitly") and put back on 14 December (commit `54eee48`).
- *Choice.* (a). The commits give no reason in words; the second calls itself a revert of the first "on top of the current parameters".
- *Otherwise.* With (b), a signature would be 4 bytes shorter, 2,260 bytes, and a protocol with leaf = slot, like lean consensus, would not send the index twice. But every protocol that chooses leaves freely would have to define its own field for the index, and a signature alone would not say where it belongs.
- *Status.* Specified (ethereum/lean-xmss, 22 December 2026); big-endian since 17 December (commit `f84fd87`).

**194. FIPS 205 addresses and byte order** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How the tweak of each hash call is encoded, and in which byte order numbers are written. Changed on 9 December 2026 (commit `9cf6c9e`, "Move to FIPS 205 addresses, SHAKE256 keys and secrets, a framed digest ..."), completed on 16 and 17 December (key P ‖ root, "FIPS 205 order"; leaf index big-endian, "to align with FIPS 205").
- *Choice.* (b). The commit titles give the reason: alignment with FIPS 205. leanSPHINCS follows FIPS 205 as well, so both schemes now share one address format, one frame and one byte order, and a reviewer who knows SLH-DSA recognises every field.
- *Otherwise.* (a) would save 6 bytes in each hash input, which here changes no permutation count (our arithmetic: a chain step stays far below 136 bytes, and a leaf of 1,636 instead of 1,642 bytes still costs 13). The real cost of (a) is a second convention to implement and review, next to leanSPHINCS.
- *Status.* Specified (both repositories, 22 December 2026).

**195. The hash function inside the signature** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Which hash should the validator signature use? Revisited three times between 2025 and October 2026.
- *Choice.* First Poseidon2, for proving speed. Then Poseidon1, after the attacks of ePrint 2026/306.
- *Otherwise.* Staying on Poseidon2 would have kept the 52-byte keys and the leanSpec devnet code, but rested the safety of every validator key on a hash whose analysis was moving in 2026. Choosing Keccak in 2025, with the prime-field prover of the time, would have made aggregation much slower when devnets already missed their 0.8 s aggregation window (Chapter 30).
- *Status.* leanVM main and the specification of Izar use the Keccak leanXMSS (Scheduled), and the Ethereum Foundation has recommended Keccak-256 since 24 November 2026. leanSpec specified Poseidon1 until its last change (2026-09-02) and was archived in that state on 29 November 2026. No fork has activated the choice yet.

**196. Signature size against proving and verification cost** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How many layers and how long the chains, given the width of a value? Settled for a first leanXMSS draft in November 2026, settled differently on 4 December 2026, and carried over to 20-byte values on 14 December 2026.
- *Choice.* Base 4, one tree, Keccak: 1,556 bytes and 100 permutations at 16-byte values (leanVM commit `2af6d8f4`, 5 December 2026), 2,264 bytes and 126 permutations at 20-byte values (ethereum/lean-xmss). The driver is the aggregation proof, which pays for every hash.
- *Otherwise.* Two layers, the choice of November: at 16-byte values 2,404 bytes and 186 permutations, 848 bytes and 86 permutations more per signature; at 20-byte values 3,884 bytes and 220 permutations (our arithmetic). In return a key would be ready after seconds, nobody would choose a lifetime in advance, and a distributed validator would build one bottom tree at a time.
- *Status.* Scheduled for Izar (ethereum/lean-xmss at `d0c79c5`; `specs/izar/` of consensus-specs). Under audit, not final (Section 26.1).

**197. A few-time signature under each leaf instead of a taller tree** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How can random leaf selection be safe without a tree of height 256? Answered by the SPHINCS design of 2015 and kept in every stateless hash-based scheme since.
- *Choice.* (c). The SPHINCS paper: "SPHINCS replaces the leaf OTS with a hash-based few-time signature scheme ... this allows a few index collisions, which in turn allows a smaller tree height for the same security level", and "SPHINCS-256 reduces the total tree height from 256 to just 60".
- *Otherwise.* With (a), a signature above 1 MB (SPHINCS paper). With (b), the paper's own example: height 128 instead of 256 halves the size and the signing time, with "roughly 2^-30" chance of reusing a one-time key within 2^50 signatures (the experiment: 2^-29.0, table 1a), and a reuse "presumably" breaks the system.
- *Status.* Standard: FIPS 205 (13 August 2024); used by every stateless scheme in this chapter.

**198. FORS instead of HORST** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Which few-time signature sits under each leaf? Decided for SPHINCS+; FORS was introduced, together with tweakable hashes, in the SPHINCS+ paper at CCS 2019 (ePrint 2019/1086).
- *Choice.* FORS. It removes weak messages, because every index has its own tree.
- *Otherwise.* With HORST and the same k and t, FORS would be the larger and slower one: "k trees of height log t have to be computed instead of one". But FORS's stronger security allows other values of k and t, which "in the end leads to smaller signatures than for HORST" (same section).
- *Status.* Standard (FIPS 205); successors proposed (Section 26.11.2).

**199. A hypertree instead of one tree** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How can 2^63 to 2^68 FORS keys share one public key that a signer can use without building them all? Introduced by SPHINCS (2015), kept in SPHINCS+ and FIPS 205.
- *Choice.* (c). The SPHINCS paper: "SPHINCS views Goldreich's construction as a hyper-tree construction with h layers of trees of height 1, and generalizes to a hyper-tree with d layers of trees of height h/d.
- *Otherwise.* (a) gives signatures above 1 MB. (b) for 128s would save six of the seven WOTS+ signatures, 6 × 560 = 3,360 bytes (4,496 instead of 7,856, our arithmetic), but signing would need a tree of 2^63 leaves.
- *Status.* Standard (FIPS 205); the one-layer sets are a draft (SP 800-230 ipd, April 2026).

**200. A random, verifiable index instead of a counter** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How does a stateless signer choose its FORS key, and how does the verifier learn which one? Changed between SPHINCS (2015) and SPHINCS+.
- *Choice.* (c), with R from a PRF. With (b), "the index appeared random to a verifier and it was impossible to verify that the index was indeed generated that way.
- *Otherwise.* (a) brings back the state and the rollback forgery of Section 26.5.5. (b) would let Mallory choose among all FORS keys that have signed: after 2^64 signatures a typical key has signed about twice, and she needs only one whose revealed leaves cover her digest; (b) also costs an index field (the SPHINCS paper: "one h bit index", 60 bits in SPHINCS-256; 8 bytes of its 41,000, by our arithmetic).
- *Status.* Standard (FIPS 205), with hedged signing as the default. leanSPHINCS signs deterministically only.

**201. The limit of 2^64 signatures per key** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Up to how many signatures per key must a stateless parameter set keep its security? Fixed at 2^64 for SPHINCS+ and in FIPS 205 (2024); lower limits drafted and proposed since.
- *Choice.* FIPS 205 chose 2^64. Its sets "were designed to meet certain security strength categories defined by NIST in its original Call for Proposals ... when each key pair is used to sign at most 2^64 messages", a number that no real signer reaches (footnote 22, above).
- *Otherwise.* At 2^24, category 1 needs 3,856 bytes instead of 7,856 (49%), but signing costs 1.45 billion hash calls unless the hypertree is cached (Section 26.11.2). With new few-time and one-time parts, Kudinov and Nick report 3,440 bytes at 2^30 at 128 bits; leanSPHINCS gives 6,772 bytes at 160 bits.
- *Status.* 2^64: standard (FIPS 205). 2^24: draft (SP 800-230 ipd; still a draft on 2 December 2026). 2^30: the leanSPHINCS draft in the leanVM repository until early December 2026; since then the two profiles of ethereum/lean-sphincs (under audit). 2^40: proposed (Bitcoin).

**202. Why NIST approved both a stateful and a stateless family** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Should a standard body approve hash-based signatures that need state, ones that do not, or both? NIST answered in two steps: SP 800-208 (October 2020) and FIPS 205 (August 2024).
- *Choice.* (c). SP 800-208 approves the stateful schemes for a narrow profile, needed soon, long-lived, not replaceable, "the authentication of firmware updates for constrained devices", and says they "are not suitable for general use".
- *Otherwise.* With (b) alone, a firmware signer that signs a few thousand images in its life would carry 7,856-byte signatures where 1,776 bytes suffice (LMS, h = 20, W8), about 4.4 times more, in boot code that may verify them on every start. With (a) alone, every general signer would carry the state problem of Section 26.5.5.
- *Status.* Both standard: SP 800-208 (2020), FIPS 205 (2024). Ethereum makes the same split for its own reasons: stateful leanXMSS for validators, stateless leanSPHINCS for accounts (Section 26.12, Chapter 39).

**203. LeanSPHINCS moves from a WOTS forest to the FIPS 205 shape** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Which structure should Ethereum's stateless account signature have? Changed in leanVM between 29 October and 8 November 2026.
- *Choice.* (b). The commit titles say "new sphincs parameters" and "leanSphincs closer to FIPS205"; the sources read for this book give no further reason.
- *Otherwise.* At 16-byte values, (a) was 4,276 bytes and 267 permutations and (b) 7,740 bytes and 515 permutations, 81% larger and about twice the verification work, for a similar lifetime of about a billion signatures. What (b) gains, in our reading, is the structure that FIPS 205's analysis and twelve standard sets already cover; the later 160-bit scheme kept it.
- *Status.* The FIPS 205 shape is specified in ethereum/lean-sphincs (6,772 bytes, 920 permutations; under audit) and pinned by EIP-8141 as `LEANSPHINCS_VERIFIER` (23,500 gas).

**204. 17 FORS trees and the hypertree 20 + 5 + 5** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* How many FORS trees, and how the 30 levels of the hypertree are split. Set on 14 December 2026 (commit `b8baf1b`); questioned on 15 and 16 December and open on 22 December.
- *Choice.* (a). Buterin's post names it as a choice for size: "17 FORS trees, instead of 18 ... the latter decreases lifetime"; and "compute is cheapest, data bandwidth is medium and permanent storage is most expensive, so we make more tradeoffs to save data at the expense of compute than Zcash does".
- *Otherwise.* A forum reply proposed (b) for "-75% keygen permutations and -75% top tree storage size in exchange for +2.7% signature size". The post r26451 measured (c) on an Apple M2 Pro, with its own implementation checked against the official vectors.
- *Status.* Specified as (a) in ethereum/lean-sphincs and pinned by EIP-8141; under audit; the alternative is under discussion.

**205. Two pruning profiles** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Should a key build its whole top tree, and how many choices should a signer have? Settled in the repository between 8 and 14 December 2026; the limits entered the audit scope on 14 December (commit `27c690a`).
- *Choice.* (c). The specification credits the pruning to "an idea from Conduition", with the paper "hypertree pruning".
- *Otherwise.* With (a) only, a hardware wallet at 5,800 permutations a second would compute for about 31 hours before its first signature, and would need 40 MiB for its cache. With (b) only, a custodian or a bot that signs 70,000 times a day would need a new key every two days.
- *Status.* Specified (both profiles) and named in EIP-8141: "The profile is fixed at key generation."

**206. Stateful hash-based signatures for validators** ([Chapter 26](26-hash-based-signatures.md))

- *Question.* Which signature family replaces BLS in consensus? The direction was set in 2025 (ePrint 2025/055), reaffirmed in the registry post and EIP-8292 (June 2026), and stated again when EIP-8530 was discussed in December 2026.
- *Choice.* (a). Hash-based signatures "stand out due to their conceptual simplicity, ease of implementation, and reliance on highly conservative ... assumptions", while for lattices "selecting secure parameters ... is highly complex, and their security proofs often rely on techniques with uncertain implications in a post-quantum setting" (registry post).
- *Otherwise.* With (b), no validator could ever break its key by equivocating, and key management would be as simple as with BLS; but raw gossip would be about 3 times larger (6,772 / 2,264) and every aggregation proof about 7.3 times more expensive in hashing (920 / 126). Even the draft 2^24 set, 3,856 bytes at 128 bits, is 1.7 times leanXMSS, and its signing costs about 1.45 billion hash calls without a cached tree (Section ...
- *Status.* Scheduled for the fork Izar (EIP-8530, 22 December 2026); Devnet in lean consensus. The Ethereum Foundation's post "PQAI #0" (23 November 2026) states the direction: "we are advocating for hash-based cryptography to replace elliptic curves". A lead researcher of the project wrote in the registry discussion that "even the signature scheme itself is not 100% confirmed because if someone comes up with a magical PQ signature scheme with much better aggregation properties, this is certainly something we have to consider". Transactions take the stateless road (leanSPHINCS in EIP-8141, Scheduled for Hegotá; in-mempool aggregation is a separate draft, EIP-8288), because users have no slot clock (Chapter 39).


### Chapter 27. Aggregation without BLS: proofs of many signatures

**207. The aggregate statement names no leaf** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* Must all signatures in one aggregate statement come from the same one-time leaf, so that the leaf is public input? Decided in the `pq` branch on 4 December 2026 (commit `9e6a7e4`) and discussed on the PQ-CL breakout call of the same day.
- *Choice.* (b). On the call, a participant said: "for attestation, I believe we shouldn't enforce the index", and the answer was "I think then we should just remove it" (the call's machine-made transcript).
- *Otherwise.* With (a), a leaf that leaked by a double signature could forge only messages of its own slot or epoch, an argument also made on the call. The one-time rule of the key and the slashing rule of the protocol would forbid the same act.
- *Status.* Specified in branch `pq` (`specs/_features/pq/` and `specs/_features/eip8453/`) since 4 December 2026, in no fork. The rule that a signature carries its own leaf and that any leaf is valid holds for Izar too (Scheduled).

**208. Signers named by a bitfield and the registry, not inside the proof** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* How does a verifier learn whose signatures a proof covers? Decided in leanSpec's devnet line (2025-2026) and kept in the PQ-Gasper branch (November 2026).
- *Choice.* (b). Consensus needs exact participation anyway, for rewards, fork choice and slashing, and the registry is already in every node's state.
- *Otherwise.* With (a), a proof over 1,300 signers would carry 1,300 × 40 = 52,000 bytes of keys (about 51 KiB, a fifth of the proof) that every node already holds. With (c), 1,300 indices of 8 bytes cost 10,400 bytes against 163 bytes for a 1,300-bit field.
- *Status.* Devnet (pq-devnet-3 onward, `AggregationBits`); Specified in the PQ-Gasper and PQ-DC drafts. Izar uses a bitfield too, next to the list of signatures (Scheduled).

**209. Aggregate by proof rather than send every signature** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* With signatures that cannot be added, how do the votes of a slot reach every node? The lean research programme took a direction in 2025, written down in EIP-8292 (June 2026). For the first fork of the beacon chain it was answered differently on 22 December 2026.
- *Choice.* (d) for the first fork, and (b) for the time after it. (d) needs no new proof system, so Izar does not wait for leanVM (Section 31.6.1).
- *Otherwise.* With (a), slot N would carry about 56 MB of signatures and cost every node about 10 s of single-core verification (section 27.1); devnet-1 already failed at 256 nodes. With (b) at once, the fork would have to wait until the prover is audited and fast enough.
- *Status.* Devnet (lean devnets pq-devnet-2 to pq-devnet-5, generation-1); (d): Scheduled for Izar (PQ Orbit, EIP-8558). (b): Specified as an aggregator role in EIP-8292 (Draft) and for the beacon chain in the PQ-Gasper and PQ-DC drafts, in no fork.

**210. A minimal purpose-built zkVM** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* What machine proves the aggregation? Chosen when the leanMultisig repository started (created 16 July 2025; code copied from the Whirlaway zkVM on 29 August 2025, first "XMSS aggregation pass" on 2 September 2025).
- *Choice.* (c). A fixed circuit for "verify a proof inside a proof" is too complex to build and audit by hand (23639).
- *Otherwise.* With (a), every change to the signature scheme or the hash (and there were three hash changes in 2026, section 27.3.3) would mean a new hand-built circuit, and recursion would need yet another one. With (b), Ethereum would reuse the tooling of the zkEVM world, but the sources contain no measurement of a general-purpose zkVM on this workload, so its cost cannot be stated; the design study only says the VM overhead ...
- *Status.* leanVM is used by all lean devnets since pq-devnet-2 (January 2026); its README says "leanVM is not (yet) production ready" (22 December 2026).

**211. The hash and the field inside the prover** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* Which hash should the signatures and the proof system use, and over which field should the prover compute? Revisited three times in 2026.
- *Choice.* (a) first, because an algebraic hash is cheap to prove: it uses the field's own operations. Then (b).
- *Otherwise.* Staying with Poseidon would have kept leanSpec, the devnets and the test keys valid, but would have rested the safety of every vote on a young hash family under active attack. KoalaBear also carried hard caps ("capping leanVM at roughly 16M cycles and 2M Poseidons", registry post) that limit how many signatures one proof may hold.
- *Status.* Keccak and binary fields in leanVM main (since autumn 2026); leanSpec and the devnets still on generation 1; the final choice is open.

**212. A 192-bit field and 128-bit soundness for aggregate proofs** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* How strong should an aggregate proof be when the signatures under it become stronger? Decided in leanVM on 13 December 2026 (commit `c2ca69cb`), during the move of the signatures from 128 to 160 bits.
- *Choice.* (b). The post on the 160-bit level names leanVM as the first other component that must follow, "because the higher security level requires it to bump up to a larger field size".
- *Otherwise.* (a) would have kept proofs about 15 % smaller and proving about 5 % faster. (c) would remove the difference to the signatures, but it would make every proof on the network up to 1.56 times larger, and it would need wider Merkle hashes.
- *Status.* Implemented in leanVM main, not production ready. The same post sees 160 bits as the goal for all of Ethereum "over the next few years", so (c) may come later.

**213. Recursion depth and who merges** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* How many levels of proofs between raw votes and the block, and which role proves each level? Worked out through the lean devnets (December 2025 to June 2026) and written down in EIP-8292 (June 2026).
- *Choice.* (c). Each level adds one proving step (0.16-1.9 s in December 2026) and one gossip hop to the critical path, so the tree should be as shallow as the work allows.
- *Otherwise.* (a) For the 20,800 signatures of the December website scenario (16 × 1,300), one AX42 at about 1,291 signatures per second would need about 16 s, longer than a slot. leanVM does not even allow it: one proof takes at most 12,500 raw signatures (section 27.5.1). That one node would also have to receive 20,800 × 2,264 bytes ≈ 47.1 MB first.
- *Status.* Devnet (pq-devnet-5, generation 1); Specified as levels in EIP-8292 (Draft); the PQ-Gasper draft uses per-committee aggregates plus one `MergeProofs` by the proposer (Specified, in no fork). The aggregates of one committee ran in the devnets of 8 to 12 December (Section 27.8).

**214. A dedicated proving role** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* Who turns raw signatures into proofs? Debated from the first devnets; drafted in EIP-8292 (7 June 2026); answered differently by the PQ-Gasper draft (17 November 2026); avoided by PQ Orbit (22 December 2026).
- *Choice.* (f) for Izar, because it can ship without a prover. For a chain in which everybody votes: (c) in the lean line, (d) in PQ-Gasper.
- *Otherwise.* (a) A home node with 2 cores would need about 9.9 s for 1,000 generation-1 signatures (June 2026), far beyond any aggregation window; random duties would land on such machines and slots would miss. (b) The proposer would receive every raw signature (about 56 MB in slot N) and prove for tens of seconds; the devnet-2 plan called it a "good stepping stone", not a goal.
- *Status.* Specified as a role in EIP-8292 (Draft); devnet (static flag); Specified in the PQ-Gasper draft, in no fork; open for head votes in EIP-8453. (f) is Scheduled for Izar. Incentives, selection details and failure handling are in Chapter 28.

**215. Full-verifier recursion rather than folding** ([Chapter 27](27-aggregation-without-bls.md))

- *Question.* How should a merge combine child proofs? Framed in December 2025 (23639), measured in November 2026 (26227).
- *Choice.* (a). It is general: the same program verifies leanXMSS, leanSPHINCS, blob encodings and any child proof.
- *Otherwise.* With (c), every merge across the network would need the children's witnesses: about 1 GiB for a 1,500-signature leaf instead of a 265 KiB proof, which no gossip network can move within a slot. Folding would at best be an optimisation between proofs that one machine already holds.
- *Status.* Path A in use (devnets, leanVM); Path B Proposed and, as of November 2026, disfavoured by measurement.


### Chapter 28. The attestation pipeline, redesigned

**216. What goes on chain - bitfield plus one proof, or signatures** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* In which form are a slot's votes kept in the block? Decided for the lean devnets in devnet-5 (spring 2026), for PQ-Gasper in November 2026 and for Izar in December 2026; still open for PQ-DC head votes.
- *Choice.* (c) wherever many signatures are involved. One merged proof keeps the block small and gives every node exactly one proof to verify; the bitfields stay outside the proof because consensus needs exact participation for rewards and fork choice, and the keys are already in the state (Chapter 27).
- *Otherwise.* With (a), a PQ-Gasper block would carry 24,587 × 2,264 bytes ≈ 56 MB of signatures, which is impossible. With (b), 16 proofs of 252 KiB are 3.9 MiB per block instead of about 358 KiB.
- *Status.* (a): Scheduled for Izar (PQ Orbit). (c): Devnet (pq-devnet-5) and Specified in branch `pq`, for PQ-Gasper and for PQ-DC (EIP-8453). Head votes in PQ-DC: open; the TODO above is unchanged at commit `4aa9b2e`.

**217. Subnet count and committee size** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* Into how many committees and subnets should the voters of a slot be split, when every committee needs its own proof? Changed in the `pq` branch on 17 November 2026 by the commit "Reduce attestation committees per slot from 64 to 16".
- *Choice.* (b). The subnet count had already been cut from 64 to 16 earlier; this commit made the committees match, one per subnet.
- *Otherwise.* The numbers below come from the calculator (`--subnets`), with 4 aggregators per committee, 252 KiB proofs and 2,408-byte votes. The proving column uses the 8-core desktop of the December 2026 benchmark (8 threads, about 1,291 signatures per second). | Subnets | Votes per subnet | Bytes per subnet per slot | Proofs per slot | Proof bytes made per slot | Leaf proving | |---:|---:|---:|---:|---:|---:| | 64 | 384 | ...
- *Status.* 16: Specified in branch `pq` for PQ-Gasper and PQ-DC (EIP-8453). Izar has one subnet for its 256 votes. PQ devnets 2 to 4 rotated the committee count between 1 and 16 to measure this trade-off (`X_COMMITTEE_COUNTS`; Section 36.8.9). Lean: 1 in the specification, 8 in pq-devnet-4, which "fail[ed] with >2 subnets".

**218. When an aggregator starts proving - at a fixed time or at a threshold** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* An aggregator that proves too early misses votes; one that proves too late misses its deadline. What triggers the proof? Debated in the lean devnets (January to July 2026) and settled for the `pq` branch on 19 November 2026. The question does not exist in Izar, which has no aggregators.
- *Choice.* The lean specification uses (a), because it is simple and the same for every client; its clients moved toward (b) and (c) after devnet-3 showed aggregates with a median of 2 signatures. The `pq` branch uses (d) (commit `4595f0f`).
- *Otherwise.* With (a) alone, an aggregator wastes the time between the last vote's arrival and the deadline, and on a slow network it proves a nearly empty set. All four aggregators also see the same votes at the same moment.
- *Status.* (d) with fixed times: Specified in the `pq` branch, and run on PQ devnets 2 to 4 (8 to 12 December 2026, Section 36.8.9); in no fork. (a): leanSpec. (b), (c): client behaviour in the lean devnets.

**219. Four aggregators per committee** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* How much redundancy should each committee have, when every extra aggregator adds a 261 kB message to the global topic? Chapter 21 showed that today's target of 16 was chosen for redundancy against offline and malicious aggregators. The `pq` branch set `AGGREGATORS_PER_COMMITTEE = 4` on 17 November 2026.
- *Choice.* (b). The summary of the specification changes (pm issue 2310) describes it as "*exactly* four aggregators, rather than a random number that is some[times zero]".
- *Otherwise.* Suppose each aggregator is offline with probability p, independently. The probability that all four of a committee are offline is p⁴.
- *Status.* (b) Specified in the `pq` branch and run on PQ devnets 2 to 4; in no fork. The breakout call of 24 November 2026 discussed a separate aggregator role (and adding it to EIP-7870) and postponed it: "We're gonna postpone the separate aggregator role" (Kevaundray Wedderburn).

**220. How aggregators are rewarded** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* Proving costs real hardware and seconds of CPU per slot. Should the protocol pay for it, and whom? Open in EIP-8292 (June 2026), discussed at Cambridge (October 2026) and in the call of 17 November 2026.
- *Choice.* None yet. PQ-Gasper samples aggregators from the validators, who are already paid for attesting and lose rewards if their committee's votes miss the block; this is an implicit incentive.
- *Otherwise.* With (a), a validator that is chosen once every 41 hours has little reason to buy a 32-core server; it will prove on whatever it has. Of the four aggregators only the fastest needs to be fast enough, but if all four happen to be small machines, none is.
- *Status.* Under debate. No specification has a reward. Izar needs none, because its proposer does the packing and is paid for including votes.

**221. An attestation aggregation timeliness committee (AATC)** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* How can the protocol hold a proposer responsible for including the aggregated votes? Raised as an open question in the "PQ Networking" talk at the Cambridge workshop (October 2026). It concerns only designs with aggregation.
- *Choice.* None yet. The talk states the trade: without an AATC "a proposer can withhold the proof and delay finality"; with it, "a proposer that omits the proof is slashed".
- *Otherwise.* (a) is today's situation, and it is acceptable today because the 1,024 small aggregates of a slot reach almost every node, so many later proposers can include them. With 64 proofs of 261 kB and one merge per block, a single withholding proposer costs a whole slot of votes and its successor must redo the merge.
- *Status.* Idea (an open question on a workshop slide). No specification contains it. In Izar there is no global proof to withhold; a proposer can leave out signatures, and the next proposer can include them.

**222. Forward only the best aggregate during the slot** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* With aggregates of about 261 kB, which of them should a node pass on? Specified in the `pq` branch on 17 November 2026 and removed on 18 November 2026.
- *Choice.* At the time, (b). The commit of 17 November observed that the aggregators of a committee "overlap heavily but rarely cover one another, and nearly all of them reached every node".
- *Otherwise.* With (a) alone, four aggregates of one committee with slightly different bitfields all spread: 4 × 260,663 bytes per committee, 66.7 MB per node per slot with 4 copies, against 34.8 MB on average for (b). But (b) bought that saving with lost votes, as above.
- *Status.* **Abandoned.** In the `pq` branch from commit `2c5edd4` (17 November 2026) to commit `98814e4` (18 November 2026), about 19 hours; never run on any network. Removed after developers objected on the breakout call of 18 November that a dominant aggregate would keep other votes off the chain (the commit itself states no reason). Replaced by (a) at all times, plus the sender-side rule of the next box (commit `4595f0f`, 19 November 2026).

**223. An aggregator skips a redundant aggregate** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* If every aggregate that adds a vote spreads, what stops four nearly identical 261 kB aggregates per committee? Decided in the `pq` branch on 19 November 2026 (commit `4595f0f`).
- *Choice.* (c). The commit message says: "Aggregates are large and costly to verify, so this avoids sending ones that would not be propagated anyway".
- *Otherwise.* With (a), a node uploads 66.7 MB of aggregates per slot with 4 copies, every slot. With (c) it uploads 16.7 MB when all votes reach the first aggregator in time, and up to the same 66.7 MB when each later aggregator adds a late vote.
- *Status.* Specified in the `pq` branch, together with the stagger of Section 28.5.3; in no fork. Measured on PQ devnets 2 to 4: with 16 committees of 128 members, 1.2 aggregates per committee were sent over gossipsub, and about 2 over the slower coded protocols, where the earlier aggregate often arrived too late (Section 36.8.9).

**224. Votes as QUIC datagrams** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* Should individual votes travel as unreliable single-packet datagrams instead of on reliable streams? Raised in the Cambridge "PQ Networking" talk (October 2026); the sub-MTU signature question was raised on ethresear.ch in June 2026 ("whether signatures fit in one MTU").
- *Choice.* None yet. The simulation favours datagrams under loss; the 2,264-byte signature rules them out for now.
- *Otherwise.* With (b) and a 2,408-byte vote, every vote would need application-level fragmentation, and losing either half loses the vote, which doubles the loss rate per message. With a signature of at most about 1,070-1,100 bytes, the vote fits (Kiraly's budget above), and the simulated p95 under 1 % loss improves from 2.9 s to about 1.7 s.
- *Status.* Idea. Sub-MTU signatures: held back pending a security proof (lean call notes, July 2026) and not chosen by the beacon-chain drafts. No client uses QUIC datagrams.

**225. Validator-set size and voting frequency** ([Chapter 28](28-the-pq-attestation-pipeline.md))

- *Question.* How many post-quantum signatures must the network carry before each deadline? This is the parameter behind every other number in this chapter. Debated since the "8,192 signatures" proposal of 2023; decided for the first post-quantum fork on 22 December 2026.
- *Choice.* (e) for Izar, because 256 votes per slot need no aggregation, so the fork does not have to wait for a proof system (Section 31.6.1). The number is the one of 2023: 8,192 signatures per epoch.
- *Otherwise.* With (a), the load of this chapter would arrive with the first fork. The PQ-DC commit judged it so: "The aggregation load of PQ-Gasper looks infeasible within a slot." (b) at today's validator count would put 1.89 GB of votes into each 12-second slot (Table 28.7), about 1.26 Gbit/s for the unique bytes alone; Chapter 29 computed the same wall for 4-second slots.
- *Status.* (e) Scheduled for Izar. (a) and (c) are Specified, in no fork, and are candidates for the step after it. Consolidation: Mainnet since Electra (May 2025).


### Chapter 29. Lean consensus: 3SF-mini and the lean chain

**226. A new consensus layer, tested in its own devnet series** ([Chapter 29](29-lean-consensus.md))

- *Question.* In 2024-2025: should post-quantum signatures and faster finality reach Ethereum through incremental beacon-chain forks, or through a redesigned consensus layer built and tested separately?
- *Choice.* Option (b) was the stated goal: batch the changes to avoid "living for many years with an increasingly complex intermediate design" (`lean_consensus.pdf`, ch. 1.3.1). The client teams accepted that (c) might be the outcome.
- *Otherwise.* With option (a) alone, the teams would have measured post-quantum aggregation only inside the full beacon-chain machinery (32-slot epochs, 64 subnets, execution payloads, about 790,000 validators). Every experiment would have cost far more.
- *Status.* Devnet only. As of December 2026 the outcome is option (c): lean components are being moved into the beacon-chain specification (section 29.10).

**227. Devnet simplifications** ([Chapter 29](29-lean-consensus.md))

- *Question.* In mid-2025, before pq-devnet-0: how much of a real consensus layer must the first devnets contain?
- *Choice.* (b). The devnets existed to measure post-quantum signatures and aggregation on a real network.
- *Otherwise.* With (a), every team would first have had to build an execution-layer connection and a validator lifecycle; ethlambda did demonstrate an Engine API integration, but outside the specification. With (c), the devnets would have shown aggregation numbers without the effect Saltini described.
- *Status.* Specified in leanSpec; devnet only.

**228. 4-second slots** ([Chapter 29](29-lean-consensus.md))

- *Question.* How long should a lean slot be? Decided in the first interop calls of July 2025, and reopened in June 2026.
- *Choice.* 4 s. The specification's companion gives three reasons (`lean_consensus.pdf`, ch. 3.5): faster confirmation for layer-2 settlement; less loss-versus-rebalancing for automated market makers, because prices go stale for a shorter time; and "resource smoothing", since for the same gas per second smaller blocks more often avoid bandwidth peaks.
- *Otherwise.* With 12-second slots the 800 ms intervals would have been 2.4 s, which is about the measured aggregation time (3-4 s at the 95th percentile) and close to the block proof time (2.5-2.8 s). Interop calls #47 and #49 named delayed aggregates as a root cause of the devnet finality gaps, so a longer slot would probably have given more stable finality; the price would have been slower confirmation, which lean consensus ...
- *Status.* In the `lstar` specification (4 s). Interop call #45 (24 June 2026) decided to raise the devnet-5 slot time "exact value TBD"; Zeam proposed 8 intervals of 0.8 s = 6.4 s (call #46). By call #48 (22 July 2026) no team had implemented a longer slot, and `config.py` still says 4 s. On the beacon-chain side, quick slots were declined for Hegotá on 12 November 2026 because of post-quantum signatures (Chapter 16).

**229. Fixed intervals instead of acting on arrival** ([Chapter 29](29-lean-consensus.md))

- *Question.* Should a node let each vote change its fork choice as soon as the vote arrives, or only at fixed points of the slot?
- *Choice.* (b). Votes wait in `latest_new_aggregated_payloads` and move to the counted pool at interval 4, or at interval 0 if a block arrived.
- *Otherwise.* With (a), two honest nodes that received the same votes 100 ms apart could choose different heads at the moment they vote, and their votes could not share one aggregate proof. The cost of (b) is a delay: a vote counts up to one interval (800 ms) later than it could.
- *Status.* In the `lstar` specification; devnets since pq-devnet-0 (4 intervals) and pq-devnet-3 (5 intervals).

**230. 3SF-mini as the finality gadget** ([Chapter 29](29-lean-consensus.md))

- *Question.* Which finality mechanism should the lean devnets run? Discussed in interop calls #2-#5 (July-August 2025) and again in April-May 2026.
- *Choice.* (c). Reference code existed and was short, it gave per-slot finality to measure, and two teams had ported it from Python by 8 August 2025.
- *Otherwise.* With (a), finality would have needed two epochs of votes; with 32-slot epochs of 4 s that is at least 64 × 4 s = 256 s, and the devnets would not have tested fast finality at all. With (b), each team would have implemented fast confirmation and the extended rule, with no reference code.
- *Status.* In the `lstar` specification; devnets pq-devnet-0 to pq-devnet-5. On the beacon-chain side, the scheduled PQ Orbit keeps Gasper's Casper FFG, counted over a core of the validators (Chapter 31, Section 31.6); the decoupled design, PQ-DC, is closer to option (d) and remains a research line. The strawmap of 14 December 2026 shows "1-round finality" in L*.

**231. The justifiability ladder (δ ≤ 5, squares, pronics)** ([Chapter 29](29-lean-consensus.md))

- *Question.* Which slots may become justified after the finalized slot?
- *Choice.* (c), taken from Buterin's 3sf-mini code: a "backoff technique" that "ensures finality keeps progressing even under high latency". The companion adds two reasons: it "limits the number of candidate links that nodes must track" and it "constrains long-range attacks by preventing validators from forming arbitrary justification paths far into the future" (`lean_consensus.pdf`, ch. 6.5.3.2).
- *Otherwise.* With (a), honest validators whose heads differ by a few slots vote for different targets and split their votes (Example 29.4 shows this with numbers), and a node must keep one tally per recent slot. With (b), the stride is a fixed latency tolerance: a stride of 4 slots tolerates views that differ by up to about 16 s, no more, and it slows finality in the normal case.
- *Status.* In the `lstar` specification. leanSpec issue #1211 (open since September 2026) asks whether the rule should change.

**232. Vote for a target behind the head** ([Chapter 29](29-lean-consensus.md))

- *Question.* Which block should a validator name as its finality target in slot N?
- *Choice.* (c), from Buterin's 3sf-mini simulation, where the comment reads "If there is no very recent safe target, then vote for the k'th ancestor". The safe target is the block that two thirds have already named as head, so most honest validators will name the same target block.
- *Otherwise.* With (a), each validator targets the newest block it has seen. A block published late, or seen by only half of the validators, splits the votes between it and its parent, and neither may reach two thirds.
- *Status.* In the `lstar` specification; devnets.

**233. Two keys per validator** ([Chapter 29](29-lean-consensus.md))

- *Question.* A proposer must sign both its vote and its block in the same slot. With leaf index = slot, one key would sign two messages with one leaf. Discussed from August 2025, agreed in interop call #29 (4 March 2026) and confirmed in call #30 (11 March 2026), specified for pq-devnet-4.
- *Choice.* (b) as a short-term fix, then (c): "Short-term: use even/odd XMSS indices; long-term: dual key system with independent lifetimes" (call #29). Option (a) was rejected because the proofs are "succinct but not zero-knowledge"; the call notes say "Do not assume zero-knowledge properties for consensus layer design".
- *Otherwise.* With (b), one key covers both duties, so it must have twice as many leaves for the same lifetime, and every client must agree on the index mapping. With (a), a security property that the proof system does not provide would sit under consensus.
- *Status.* In the `lstar` specification (`Validator` has two `Bytes52` keys); devnets since pq-devnet-4. leanSpec issues #1203 and #1204 note that the specification still has "no durable guard against signing two different messages in one slot".


### Chapter 30. Lean networking: specification and devnets

**234. QUIC as the only transport** ([Chapter 30](30-lean-networking.md))

- *Question.* At the first interop breakout (18 July 2025), before pq-devnet-0: which transport should lean clients implement?
- *Choice.* (b). The Ream team argued from the direction of the beacon chain: the decision was "based on assumption Beacon clients moving to QUIC (68-70% support, TCP/Yamux deprecated soon).
- *Otherwise.* With (a), every new connection would cost about 3 more round trips (300-600 ms in the reference network), and a lost packet of a 250 KB proof would delay every vote on the same connection. The Qlean argument was not wrong, though: measurements over QUIC are optimistic for a mainnet where some nodes cannot use UDP, and the BEAMSIM simulator later modelled TCP for its realistic backend.
- *Status.* Devnet (leanSpec `lstar`). The beacon chain moved in the same direction later: consensus-specs PR #5330 (merged 6 July 2026) made QUIC the primary transport there, with TCP kept as a fallback.

**235. Static peers, no discovery** ([Chapter 30](30-lean-networking.md))

- *Question.* At interop breakout #2 (23 July 2025): do lean clients need peer discovery for the first devnets?
- *Choice.* (c). The breakout recorded "Peer discovery: Static peers, no discv5" and "whitelisted peers, no full Discv5".
- *Otherwise.* With (a) or (b), each of the ten teams would have needed a discv5 implementation before the first block, and some had to write libp2p itself first (section 30.10). Several teams did write discv5 code anyway (Ream, Grandine's lean client, axiom), so it was possible, but it would have delayed the first interop.
- *Status.* Devnet. The specification says nothing about discovery for a public network; that question is open.

**236. Gossipsub without peer scoring, first v1.0, then v1.2** ([Chapter 30](30-lean-networking.md))

- *Question.* In August 2025, for devnet-0, and again during the stabilisation of 2026: which gossipsub version, and with or without the v1.1 peer score?
- *Choice.* (c) for devnet-0, because v1.0 "doesn't require peer scoring yet" (interop call #6, 20 August 2025). Later (d): the specification moved to `/meshsub/1.2.0` for the bandwidth saving of IDONTWANT, which matters when every message is larger than 1 KB.
- *Otherwise.* With (a), the beacon-chain weights would have been wrong for the lean topics. They are tuned for 12 s slots, 64 attestation subnets and an expected message rate per topic.
- *Status.* Devnet (leanSpec `lstar`: gossipsub v1.2, no scoring).

**237. Topic layout for votes and aggregates** ([Chapter 30](30-lean-networking.md))

- *Question.* In January and February 2026, for pq-devnet-3: how should individual votes and their proofs travel, now that votes are 2.7 KB and proofs about 200 KB?
- *Choice.* (b), by PR #282 and the devnet-3 plan, to "decouple aggregation from block production" and to "establish protocol for propagating aggregated signatures". Option (e) failed on cost: EIP-8292 says proving is too heavy for randomly chosen validators.
- *Otherwise.* With (a) at 4,096 validators, every node receives about 21.9 Mbit/s of votes before duplicates (section 30.6.2), and the proposer must prove all signatures within its interval. With (c), the global topic would carry one proof per slot instead of one per subnet, but every slot would need a second proving step.
- *Status.* Devnet (pq-devnet-3 to pq-devnet-5, leanSpec `lstar`). Multi-subnet devnets never ran stably (section 30.9).

**238. A minimal request/response set** ([Chapter 30](30-lean-networking.md))

- *Question.* For devnet-0 and later: which beacon-chain req/resp protocols does a lean node need?
- *Choice.* (b). The sources give no explicit reason; the set matches the needs listed above.
- *Otherwise.* Option (c) is close to what devnet-1 lived through: without working sync, a client that dropped out needed a full restart, and req/resp bugs made it "impossible for some nodes to fetch blocks from peers". Every crash then cost a network restart.
- *Status.* Devnet (leanSpec `lstar`).

**239. Reuse the beacon-chain wire formats** ([Chapter 30](30-lean-networking.md))

- *Question.* From devnet-0 on: should the lean network define its own encodings and framing, or reuse those of the beacon chain?
- *Choice.* (b). It was the easiest path for teams that forked beacon networking code.
- *Otherwise.* With (a), no team could have reused its beacon code or libraries, and every framing detail would have been a new chance to disagree. The response-code bug shows that even reuse needs a complete text: the specification copied the idea of a response chunk but not its definition, and two groups of clients were wire-incompatible for weeks.
- *Status.* Devnet (leanSpec `lstar`).

**240. Signatures as fixed-size opaque bytes** ([Chapter 30](30-lean-networking.md))

- *Question.* Between autumn 2025 and March 2026: how should the SSZ containers carry an XMSS signature?
- *Choice.* (c). The consensus layer should "treat as black-box bytes in spec" (call minutes, November 2025), and a fixed size "is cheaper and matches all client implementations" (call minutes, February 2026).
- *Otherwise.* With (b), every `SignedAttestation` would carry SSZ offsets and a length that must be checked, and containers holding signatures would be variable-size. Devnet-2 did meet exactly this class of bug: "Missing SSZ offsets in gossip payloads" and "Variable vs fixed signature serialization" appear in its problem list.
- *Status.* Devnet (leanSpec `lstar`, March 2026 onward).

**241. Stay on libp2p and gossipsub, or move to ethp2p** ([Chapter 30](30-lean-networking.md))

- *Question.* From the first devnets to July 2026: should the lean network keep the beacon-chain stack, or move proofs and blocks to a purpose-built stack with coded broadcast?
- *Choice.* (a) in the specification, with (c) as an experiment in two clients. The reason for (a) was readiness: teams could "adopt something off the shelf" while the ethp2p and "minp2p" research ran in parallel, and the EF peer-to-peer researcher called those efforts ones that "cross feed into lean network choices".
- *Otherwise.* With (d) from the start, ten teams would have waited for a specification that did not exist; ethp2p had one Go implementation in 2025. With (b), the topology would have needed complete address knowledge and public aggregators.
- *Status.* libp2p/gossipsub: Devnet (leanSpec `lstar`). ethp2p in Zeam and ethlambda: experimental, off by default, not in leanSpec. On the strawmap of 14 December 2026, "p2p unification" appears in fork L* (Proposed).


### Chapter 31. Roads to post-quantum finality: PQ-Gasper, PQ-DC and PQ Orbit

**242. A public head-vote committee or a private ticket lottery** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* How are the few validators chosen that vote on the head in a slot, and who may know them in advance? Decided for the post-quantum text in the `pq` branch on 29 November 2026 (commit `241e84f`).
- *Choice.* (b). The commit gives no reason, and the specification explains only its numbers: the fast-lock threshold is "sized against the upper tail of the total ticket count", and the lock thresholds use "a 10× seed-grinding buffer".
- *Otherwise.* With (a) the voters can be computed from the state before the slot, and an attacker who silences enough of them blocks fast locks. But (a) needs no proof in each vote.
- *Status.* Specified in the `pq` branch (EIP-8453 in `specs/_features/eip8453/`, commit `4aa9b2e`, 15 December 2026); in no fork. The BLS branch `decoupled-consensus` keeps (a).

**243. One coupled vote or two decoupled votes** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* Should a validator's vote for the head of the chain and its vote for finality be one message with one schedule, or two messages with two schedules?
- *Choice.* Gasper chose (a) in 2020. With BLS aggregation, one message per validator per epoch was the cheapest way to obtain a fork choice and finality from the whole validator set.
- *Otherwise.* Option (b) has the best finality on paper, and all of the research from 2022 to 2024 went there. It needs the whole validator set to be aggregated within each slot.
- *Status.* (a): mainnet since December 2020. (c): specified as a draft (EIP-8453, 21 October 2026), with specification branches, a prototype in the Prysm client and a formal verification effort in progress. Since 29 November 2026 it is also written in the `pq` branch, as a fork on top of PQ-Gasper (Section 31.5). It is in no fork. The first post-quantum fork, Izar, keeps (a) for the validators that vote (PQ Orbit, Section 31.6), and (c) is a candidate for a later fork. Chapter 14 describes today's coupled attestation.

**244. Sampled aggregation committees instead of self-selected aggregators** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* Who turns the signatures of a committee into one proof, and how are those validators chosen?
- *Choice.* The `pq` branch chose (b) on 17 November 2026. Option (a) is not available: a hash-based signature is not unique, so a validator could search for a signature that makes it an aggregator.
- *Otherwise.* With (a), had it been possible, aggregators would stay unknown until they publish, which protects them from targeted attacks. In (b) they are public in advance.
- *Status.* Specified in the `pq` branch (a feature branch, in no fork). PQ Orbit in Izar has no aggregators at all, so the question returns only with a later fork. EIP-8453 in the `pq` branch keeps aggregation committees of 4 for finality votes, and its text still says "*TODO*: Specify aggregator selection for head votes." EIP-8292 is a draft. The breakout call of 24 November 2026 discussed a separate aggregator role and postponed it.

**245. Remove sync committees in the post-quantum fork** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* Should the light-client protocol of Altair, in which 512 validators sign every block header, survive the change of signatures?
- *Choice.* (b), in every design of this chapter. With BLS the 512 signatures cost 160 bytes in each block (a 64-byte bitfield and one 96-byte aggregate signature).
- *Otherwise.* Keeping it would add 512 × 2,264 = 1,159,168 bytes, about 1.2 MB, of signatures per slot, or one more proof to produce and carry. In Izar these signatures alone would be twice as large as those of all attestations of a slot (Section 31.6.4).
- *Status.* Scheduled for Izar (EIP-8390) and specified in `specs/izar/`; also removed in the `pq` branch. The `syncnets` field disappears from `MetaData` and from the node record, with a new `GetMetaData` version 4. No replacement is part of Izar; Section 31.6.6 names the proposal.

**246. Decoupled consensus inside the post-quantum fork, or as a fork after it** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* When decoupled consensus is written with post-quantum signatures, is it one fork with them, or a step after them?
- *Choice.* (b). The repository had this order since 29 November, and the decision of 22 December confirmed it: Izar changes the signatures and limits the voters, but it keeps the coupled vote of Gasper.
- *Otherwise.* With (a), the first post-quantum fork would wait for the least mature parts of decoupled consensus: the proof of head votes, multi-slot aggregation and the aggregate topics, all still TODO on 15 December. In return clients would build only one new protocol.
- *Status.* The first step is Scheduled (Izar with PQ Orbit). The step to decoupled consensus is specified as a feature of the `pq` branch, with TODOs, and is in no fork.

**247. PQ Orbit instead of PQ-Gasper for the first post-quantum fork** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* Should the first fork with post-quantum signatures wait for aggregation by proofs, or limit the number of voters so that it needs none?
- *Choice.* (b), at ACDC #194 on 22 December 2026. Nobody on the call objected in principle.
- *Otherwise.* With (a), the whole stake would stay behind finality. But the fork would wait until a new proof system is fast, audited and built into every client, and until the network can carry the load of Section 31.4.5.
- *Status.* Scheduled for Izar. The EIP calls itself "an interim design that can ship before proof aggregation is ready and is to be replaced once it is". No later fork is chosen (Section 31.6.6).

**248. An orbit that votes but does not count** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* The orbit signs, sends and is paid. Should its votes also count for the fork choice and finality?
- *Choice.* (b). Counting is complicated, and it would add little.
- *Otherwise.* With (a), small validators would have a voice in every decision, but a tiny one, and the safety argument of finality would need new rules. With (b), critics see a vote without meaning.
- *Status.* Scheduled for Izar as (b).

**249. A maximum effective balance of 8,192 ETH** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* Larger validators bring more stake into the 7,168 seats of the core. How large may a validator be?
- *Choice.* (b). With (a) the core can hold at most 7,168 × 2,048 = 14.7 million ETH, a third of the stake.
- *Otherwise.* With (a), two thirds of the stake would be outside the core, and the cost of reverting finality would fall below 5 million ETH (14.7 / 3). With (c), more stake would fit into fewer seats, but a large staker could "cause a reorg for free" (Potuz, 00:51:59).
- *Status.* Scheduled for Izar (EIP-8561, Draft). The higher maximum is voluntary: a validator keeps 2,048 ETH until its owner chooses more.

**250. PQ-Gasper or PQ-DC for the first post-quantum fork** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* Which consensus protocol should the first post-quantum fork of the beacon chain carry?
- *Choice.* (d), on 22 December 2026, because it removes the dependency on the proof system from the first fork. Section 31.6.1 has the reasons in full.
- *Status.* Decided for the first fork: PQ Orbit, Scheduled for Izar. PQ-Gasper and PQ-DC are Specified and in no fork.

**251. Shorter slots or post-quantum signatures first** ([Chapter 31](31-roads-to-pq-finality.md))

- *Question.* Hegotá had a candidate proposal to shorten slots from 12 to 10 seconds (EIP-8198, "quick slots"). Can it share a fork with post-quantum consensus?
- *Choice.* (b). On 12 November 2026 quick slots were moved from "considered" to "declined" for Hegotá, at the request of the proposal's own champion.
- *Otherwise.* With (a), users would get faster blocks earlier and a post-quantum consensus layer later; the cost is exposure if a quantum computer arrives early. Option (c) is what one reply in the forum thread demanded: "Ethereum cannot win with 12-second slots, and it cannot win unless it's post-quantum.
- *Status.* Quick slots: declined for Hegotá (12 November 2026) and in no later fork. The strawmap of 14 December places them in the fork K*. Post-quantum consensus: Scheduled for Izar. Chapter 16 has the full decision box on slot length.


### Chapter 32. ethp2p I: a network stack built for Ethereum

**252. A purpose-built stack instead of evolving libp2p** ([Chapter 32](32-ethp2p-1-architecture.md))

- *Question.* Ethereum's consensus layer has run on libp2p since its genesis in December 2020. When its limits became visible (duplicates, latency of large objects, control overhead), should Ethereum repair libp2p and gossipsub, or build a stack of its own? The question was posed openly in 2025 and 2026.
- *Choice.* The ethp2p authors chose (c). Their argument: the workload is known, so the stack can use what it knows.
- *Otherwise.* With (a), every client keeps its library and its tested scoring, and changes arrive one extension at a time. But some limits stay: no cancellation of a write in progress, a protocol name on every stream, no datagrams, no slot awareness.
- *Status.* Proposed. ethp2p is a published design with a reference implementation; no Ethereum specification, EIP or fork includes it (23 December 2026). Waggle and SEACAST (Chapters 34 and 35) are Proposed as well.

**253. QUIC only, with no transport abstraction** ([Chapter 32](32-ethp2p-1-architecture.md))

- *Question.* Should ethp2p, like libp2p, hide its transport behind an interface, so that TCP, QUIC, WebSocket and WebRTC can be exchanged? Or should it build directly on one transport?
- *Choice.* The design of March 2026 wanted (b); the code and the notes of December implement (c) and no longer plan a fallback. The first design text stated the argument: "we do not abstract over transports in the libp2p sense".
- *Otherwise.* With (a), ethp2p would run wherever libp2p runs, including on networks that block UDP. But the broadcast layer could rely only on what every transport offers: no cheap unidirectional streams, no per-stream reset before the data arrives, no datagrams.
- *Status.* QUIC v1: implemented in the reference code. TCP fallback: dropped from the design.

**254. Share the QUIC connection with libp2p** ([Chapter 32](32-ethp2p-1-architecture.md))

- *Question.* How does an ethp2p node talk to peers during the years in which libp2p is still needed?
- *Choice.* (c): one handshake, one congestion controller, one set of NAT mappings, and neither stack can reset the other's streams. The step from (a) to (c) came from a co-author's comment on issue #19: if ALPN already separates the stacks, "we can drop multistream select entirely and use a new protocol select method which can just have a simple <uint protocol id> as the first bytes on the stream."
- *Otherwise.* With (a), ethp2p would have kept multistream-select on every stream. With (b), every node pair would hold two connections, each with its own congestion controller; during the burst at the start of a slot, both would probe for the full link and overshoot it together.
- *Status.* Implemented in the reference code (23 December 2026). Not deployed on any network.

**255. What to keep from devp2p and from libp2p** ([Chapter 32](32-ethp2p-1-architecture.md))

- *Question.* A new stack needs an identity scheme, a record format and a handshake. Ethereum already has two of each. Which parts should ethp2p inherit?
- *Choice.* (d). secp256k1 and the ENR because every node already has them. The libp2p certificate because sharing connections (Section 32.5) requires that a stock libp2p peer can authenticate an ethp2p listener. multistream-select was dropped from native streams (Section 32.7).
- *Otherwise.* With (a), every node would need a second identity and a second record. With (b), one handshake could serve both layers, but connection sharing with libp2p would break.
- *Status.* Implemented in the reference code. The execution layer's draft for node-to-node QUIC (network-specs pull request #340, open on 23 December 2026) takes a different road: ML-DSA-44 certificates and the name `ethp2p/1`. The two designs do not meet yet.

**256. Numeric protocol identifiers, announced once** ([Chapter 32](32-ethp2p-1-architecture.md))

- *Question.* How does the receiver of a new stream learn which protocol it carries?
- *Choice.* (b). A protocol is the only unit that is registered and announced; what a protocol does inside, such as broadcast's kinds of stream, needs no help from the stack.
- *Otherwise.* With (a), no wait at setup and no registry of numbers, but a variable-length string to buffer on every stream. With (c), the stack could queue each stream type of a protocol separately, but it could not know which type must go first.
- *Status.* Implemented in the reference code (23 December 2026).

**257. The client owns peer management** ([Chapter 32](32-ethp2p-1-architecture.md))

- *Question.* Who scores, evicts and dials peers: the network library or the consensus client?
- *Choice.* (b). The peer-book note: when both manage peers, "their policies can conflict over which peers stay connected".
- *Otherwise.* With (a), each client would get one tested behaviour for free. With (b), each client team writes and tunes its own scoring, and ethp2p's broadcast has no score of its own: an attacker is handled only as well as the client's policy handles it.
- *Status.* Implemented in the reference code; no client uses it.

**258. Stream credit plus small local queues** ([Chapter 32](32-ethp2p-1-architecture.md))

- *Question.* How does a busy receiver slow down a sender?
- *Choice.* The code of October 2026 chose (a) strictly. The December code moved to (b): one busy protocol on a shared connection must not be able to hold unbounded state.
- *Otherwise.* With (a), fewer rules, but one protocol that stops reading uses up the stream credit of all the others. With (c), a sender could move its traffic to another peer quickly, but every peer, also an attacker, would learn how loaded the node is.
- *Status.* Implemented in the reference code (23 December 2026).

**259. Versions in the application protocol name** ([Chapter 32](32-ethp2p-1-architecture.md))

- *Question.* How can the stack change later without breaking nodes that have not upgraded?
- *Choice.* (b). The code of October 2026 rejected every unknown field; the December decoder skips them, "so a later version can add fields without a new ALPN".
- *Otherwise.* With (a), a mismatch fails at once and visibly, but every small addition needs a period with two names. With (b), an old node ignores a new field and the sender cannot tell.
- *Status.* Implemented in the reference code.


### Chapter 33. ethp2p II: erasure-coded broadcast

**260. A pluggable scheme behind a fixed wire protocol** ([Chapter 33](33-ethp2p-2-coded-broadcast.md))

- *Question.* Should the broadcast protocol be built around one code, or should the code be a replaceable part? Decided in the first framework (March 2026) and kept in the rewrite of December.
- *Choice.* (b). Small objects and large ones need different treatment, but the same subscriptions, limits and stopping rules.
- *Otherwise.* With (a), every new code would be a new protocol version. With (b), nothing is negotiated: two nodes with different parameters on one topic refuse each other's pieces.
- *Status.* Implemented in the Go reference code (23 December 2026). Not part of any Ethereum specification.

**261. One QUIC stream per piece, and every piece describes itself** ([Chapter 33](33-ethp2p-2-coded-broadcast.md))

- *Question.* How should pieces travel, and where does a receiver learn what they belong to?
- *Choice.* (c). A stream per piece lets the receiver cancel one piece after its head without touching the others: "Ephemeral streams are cheap in QUIC" (the first specification).
- *Otherwise.* With (a), a lost packet delays all pieces behind it, and a piece that nobody needs must still be read. With (b), a piece carries neither root nor proof, so its head is smaller.
- *Status.* Implemented in the Go reference code (23 December 2026).

**262. The receiver steers, with reservations and two bitmaps** ([Chapter 33](33-ethp2p-2-coded-broadcast.md))

- *Question.* How do independent senders avoid giving one receiver the same shard?
- *Choice.* (c), since 7 December. "Only the receiver knows what it holds and what is already in flight to it, so the receiver arbitrates, at the cost of per-index state, a lease timer, and one datagram to every topic member per reservation change." In the project's 500-node simulation it lowered the 99th percentile from 2,407 to 2,110 ms and the bytes by 20 %, compared with the same code without steering.
- *Otherwise.* (b) hardly worked with a rate-1/2 code: half of the 32 shards are 16, and a node with 16 shards is finished. So it sent its first bitmap when it no longer needed one.
- *Status.* Implemented in the Go reference code (23 December 2026); tested in simulation only.

**263. How to authenticate a chunk** ([Chapter 33](33-ethp2p-2-coded-broadcast.md))

- *Question.* What lets a relay verify a single chunk before forwarding it?
- *Choice.* (c), since the rewrite. Every chunk can be checked alone, in any order, with a few hashes, and one signature covers the object.
- *Otherwise.* (a) binds nothing to a publisher and makes all chunks wait for the list. (b) was the plan for payloads in August 2026: it allows the publisher to send before it has the whole object, but it costs a signature and a verification per chunk, and with post-quantum signatures far more (Section 33.13).
- *Status.* The proof and the evidence field are implemented in ethp2p; evidence for execution payloads is Proposed. EIP-8411 is Specified (Draft EIP) and was declined for Hegotá on 10 December 2026. (d) is an Idea.

**264. Reed-Solomon versus RLNC** ([Chapter 33](33-ethp2p-2-coded-broadcast.md))

- *Question.* Which code should ethp2p propose for deployment? Settled when the repository was published (March 2026), and confirmed by the rewrite.
- *Choice.* (a). RS "sits comfortably in the public domain", Ethereum already uses it for blobs, and a shard can be checked with hashes.
- *Otherwise.* RLNC would remove the last chunk problem inside the network: in our simulation RS needs 15-35 % more time than RLNC to reach 95 % of nodes (Section 33.8), and with silent relays or thin connectivity the gap grows (Section 33.4.7). It would also cost about 5 % more bytes per chunk, more work for decoding, a homomorphic commitment that is not safe against a quantum computer, and a legal risk that the authors do not ...
- *Status.* (a) implemented in the Go reference code; (b) Abandoned in ethp2p; (c) Proposed (23 December 2026).

**265. Say "enough" with a datagram, before decoding** ([Chapter 33](33-ethp2p-2-coded-broadcast.md))

- *Question.* How and when should a node tell its peers to stop sending?
- *Choice.* (c), as soon as enough shards are there. Session streams no longer exist, and a datagram does not wait behind data on a stream.
- *Otherwise.* With (a), every peer opens one more stream before it learns the news. A message after decoding would let the shards of that time arrive for nothing.
- *Status.* Implemented in the Go reference code (23 December 2026).

**266. Coded broadcast versus gossipsub with `IDONTWANT` and partial messages** ([Chapter 33](33-ethp2p-2-coded-broadcast.md))

- *Question.* Should Ethereum get the gains of chunked and coded propagation by extending gossipsub, or by a new broadcast protocol on a new stack? Debated on the P2P calls of 2026 and in the EIP-8411 discussion.
- *Choice.* No final choice. For columns the ecosystem took (b), because it reuses every client's library and scoring.
- *Otherwise.* With (c) now, every client would need a second stack, in every language, with no scoring and one implementation, which works against client diversity. With segmentation, most of the pipelining gain comes at low cost (EIP-8411's cross-check: 4.1-6.5× in its models), but a receiver still needs every chunk, so the last missing chunk can dominate.
- *Status.* (a) Mainnet; (b) Mainnet in part for columns, Specified and in no fork for payloads; (c), (d) and (e) Proposed (23 December 2026). For its proof devnets the post-quantum track uses (d) with the protocol WOOF (EIP-8529; Chapter 34, Section 34.6). The strawmap places "p2p unification" in fork L*, around the middle of 2029.


### Chapter 34. Waggle: a pubsub for objects made of pieces

**267. A new protocol instead of more gossipsub extensions** ([Chapter 34](34-waggle.md))

- *Question.* Should Ethereum get piece-wise dissemination by extending gossipsub further, or by a new pubsub protocol built around objects and pieces? Raised by the Waggle draft (5 August 2026) and debated on the peer-to-peer calls of August to November 2026.
- *Choice.* (b) for new protocols, while everything that runs today stays on gossipsub. The authors argue that partial messages made gossipsub's implementation "very complex", that its message IDs do not fit Ethereum's objects, and that scoring is coupled to the network layer.
- *Otherwise.* With (a), every client keeps one tested library and one score, and changes ship one extension at a time without a fork, as partial messages did. The cost is that each extension must fit the mesh, the heartbeat and the seen cache.
- *Status.* Specified as an experimental text since 11 December 2026, and Devnet (pq-devnet-3 and 4). On the call of 2 December Kamil Salakhiev had said: "I think we also had an agreement, at least in Mumbai, that, yeah, we want to build new protocols on top of Waggle", and asked "Anyone is against that?". The transcript records no objection. No written record of the Mumbai agreement was found. For Izar the calls decided the opposite order: gossipsub as today, and nothing new as a condition of the fork (ACDC #194, 22 December).

**268. No stable mesh** ([Chapter 34](34-waggle.md))

- *Question.* Should Waggle keep gossipsub's mesh of D peers per topic, maintained by GRAFT, PRUNE and a heartbeat, or let a node send to peers chosen each time?
- *Choice.* (c), "to reduce implementation complexity". Sukun called it the "More contentious" point on the call of 12 August: "this is what EC-broadcast also does ...
- *Otherwise.* A mesh gives what Csaba Kiraly listed on the same call: with random forwarding, peer scoring "becomes… Much less tight, because you don't have the symmetric relations", while "The mesh has ... this advantage, that you have these symmetric relations, you are getting… a constant feed of information"; and ordering ("sequentiality") suffers, which matters for transactions with nonces. A Prysm developer added in the chat ...
- *Status.* Specified, as part of Waggle (experimental). The first comparison with a mesh on real clients is that of the devnets of December 2026 (Section 34.6.7).

**269. Peer scoring moved to the application** ([Chapter 34](34-waggle.md))

- *Question.* Who decides that a peer misbehaves: the pubsub protocol, with one score function as in gossipsub v1.1 (Chapter 20), or each application?
- *Choice.* (b), with (c) as a hope. Sukun on 12 August: "application also wants to do a lot of cross-topic peer scoring"; "if that logic is so important, we should provide it as a library, not as a framework that you opt into".
- *Otherwise.* With (a), every binding inherits a score tested under attack since 2020 (Chapter 20, Section 20.4). Without it, each binding must write its own.
- *Status.* Specified, as part of Waggle (experimental); each binding defines its own penalties; no shared score library exists.

**270. Opaque fields in a fixed minimal message** ([Chapter 34](34-waggle.md))

- *Question.* Should Waggle define the format of metadata and pieces, define nothing, or define a minimal envelope with opaque contents?
- *Choice.* (c). When asked on 25 November 2026 why a message type is defined at all ("I might not want to use protobuf because I do not want the extra decode step"), jxs answered that protobuf was chosen "based on its history with libp2p protocols and availability across multiple different languages", and that "disseminating pieces across the network requires a minimal contract".
- *Otherwise.* With (a), Waggle could act on metadata itself, but every new object type (bitmaps for chunks, index lists for votes, SEACAST's own messages) would need a protocol change. With (b), every binding would invent its own framing and the implementations could share nothing.
- *Status.* Specified, as part of Waggle (experimental).

**271. One stream per topic** ([Chapter 34](34-waggle.md))

- *Question.* Should all topics share one stream to a peer, as in gossipsub v1.x, or should each topic get its own?
- *Choice.* (b). Sukun on 12 August: "the whole reason why you want different streams is that those messages have different priorities ...
- *Otherwise.* With (a), a 160 KiB chunk ahead of a 240-byte vote delays the vote by the chunk's whole transfer, as in gossipsub today (Section 20.7.5). With (c), a holdings update need not wait behind a chunk on the same topic; SEACAST's Waggle binding calls this "the urgent lane" and notes that one stream per peer "cannot give this" (Section 34.7).
- *Status.* Specified, as part of Waggle (experimental). The text says nothing about priorities between topics.

**272. Where the dissemination logic lives** ([Chapter 34](34-waggle.md))

- *Question.* Does the Waggle library decide which pieces go to which peers (with callbacks into the application), or does it only carry messages while the application decides everything? Asked in the first review on 6 August 2026.
- *Choice.* (b), with (c) on top. Only the application understands its pieces: "waggle will always need some kind of judgement from the application which pieces to push" (Daniel).
- *Otherwise.* (a) gives a guarantee: "the protocol should guarantee that applications are able to in the limit flood the network so that a full dissemination is achieved" (jxs, 6 August). But every binding would inherit the engine's pattern and defaults, close to flooding for Ethereum's peer counts.
- *Status.* (b): Specified on 11 December 2026 (experimental). No written record shows the August draft's authors agreeing in libp2p/specs, where the old text stays open unchanged.

**273. Push only to peers that track the payload, and verify only against the block's bid** ([Chapter 34](34-waggle.md))

- *Question.* May a node send chunks to a peer that has not yet validated the block, and may a node check chunks against a bid it saw before the block arrived?
- *Choice.* (b), in PR #12671. "Nodes validate a beacon block at different times, and a node cannot verify a chunk before it knows the bid of the block.
- *Otherwise.* The Rationale states the cost of (b) itself: "The cost is the delay until the announcement of a node reaches its peers": one block validation plus one one-way latency before the first push, 75 ms in our example, at every hop. With (a), chunks could flow before the block is validated, but every node needs a bounded buffer of unverified chunks and rules for punishing chunks of blocks that never come; the gossipsub ...
- *Status.* Proposed in an open draft pull request. Csaba Kiraly's review found a related gap: a set of proof-valid chunks "can count for `payload_present` if received in time ... and then fails the commitment check at import". He asked that the commitment check move to the checks that replace the signature check.

**274. Push a little, then pull, with these numbers** ([Chapter 34](34-waggle.md))

- *Question.* Given a carrier that lets a node push chunks, announce bitmaps and request chunks, how many peers should each chunk be pushed to, for how long, and how should missing chunks be requested?
- *Choice.* (c), in PR #12671. The Rationale argues the parts: a per-peer push limit, because without it "the first `PUSH_PEERS` peers to track it" would get everything; the end of pushing, because "After `PUSH_PHASE`, most peers have already requested the chunks they lack, so pushing them would send them twice"; the builder's exemption, because it "holds every chunk before any of its peers tracks the payload"; the serve limit, ...
- *Otherwise.* With (a), every relay uploads 8 copies of each chunk, and a home relay cannot carry a 2 MB payload that way inside the Gloas window (Chapter 16: 8 × 0.8 s = 6.4 s of uplink). With (b), every chunk costs a round trip at every hop, which a Lighthouse developer called "strictly worse" when the network is not congested (Section 20.7.4).
- *Status.* Proposed. The values are recommendations "not part of consensus"; no simulation by the pull request's author was published.

**275. What the vote binding pushes and what it announces** ([Chapter 34](34-waggle.md))

- *Question.* For small pieces created at many places at once, what should be pushed, to whom, and how should nodes repair what was missed? Decided by the EIP's author between July and October 2026.
- *Choice.* (b), because Waggle "gives you slightly more control to the application" (Sukun, 21 October), and because "Waggle runs next to gossipsub, so this can roll out between forks in a backwards compatible way" (EIP Rationale). The Waggle commit deleted the sentence of the partial-messages version that "Using a custom protocol for attestations can reduce the tail latency further by 10-20%".
- *Otherwise.* With (a), the mesh, the score and the deployment path stay those of gossipsub, with no bridging and no second protocol, and the advertisement rides on a heartbeat that already exists. With (b), every upgraded node MUST run both protocols and copy votes between them, and the score must be rebuilt ("Peer scoring in waggle should be done as in gossipsub").
- *Status.* Proposed: a draft EIP in an open pull request (#11905), declined for Hegotá on 10 December 2026; prototype in a Prysm branch. The claim "up to 30% lower latency and around 50% bandwidth savings" in the EIP cites no published simulation.

**276. A new binding for proofs instead of the payload binding** ([Chapter 34](34-waggle.md))

- *Question.* Should aggregate proofs reuse EIP-8411 over Waggle, or get a binding of their own? Raised in the PQ-CL breakout of 18 November 2026, when Kamil Salakhiev asked whether "8411 style propagation for blocks, for proofs" was acceptable, and answered by his draft of 23 November.
- *Choice.* (b), in the draft. "A proof differs from a payload in what its chunks are verified against. ...
- *Otherwise.* (a) cannot work as written: its object ID is a block root, its chunks are checked against a bid, and its tracking starts with a validated block; none of these exists for a proof. (c) would give one specification for several objects and erasure coding, at the price of a much larger text; Kamil said in the breakout of 27 November "I opened the seacast spec, it was just too huge".
- *Status.* Devnet (pq-devnet-3 and 4, December 2026), as EIP-8529 in an open pull request (#12792); in no fork.

**277. The signed root travels with the first chunk a peer gets** ([Chapter 34](34-waggle.md))

- *Question.* A chunk is useless without the header, and the header is 2,639 bytes for the reference committee. How does the header reach every node without riding on every chunk?
- *Choice.* (c). "A chunk is of no use to a peer that lacks the header, and the header is of no use without a chunk.
- *Otherwise.* With (a), each copy of a reference proof grows by 169,152 bytes, 66 %; the EIP's own example, with a 2,404-byte signature and 3,125-byte chunks, gives 77 %. With (b), a node that receives a chunk before the header must buffer it unverified or drop it, the problem that EIP-8411 over Waggle avoided by its tracking rule.
- *Status.* Proposed, in EIP-8529 (open pull request #12792, frozen for the devnets on 4 December 2026); implemented in `leansim`, in a Lighthouse branch and in go-waggle's `woof` branch.

**278. The aggregator signs the root in place of the proof** ([Chapter 34](34-waggle.md))

- *Question.* Who authenticates the chunks of a proof, with which signature, and what can a relay check before it forwards a chunk?
- *Choice.* (c). (a) is impossible: "a leanXMSS key signs one message per leaf, and each signature is 2,404 bytes" (2,264 bytes in the `pq` branch since 15 December).
- *Otherwise.* With (e), any peer could inject chunks, and a receiver would learn only after the 64th chunk that its bandwidth was wasted; WOOF filters "unsigned chunk spam ... at the first hop". With (b), an aggregator would use two leaves per slot.
- *Status.* Devnet, as EIP-8529 (open pull request). The text names no countermeasure for invalid proofs beyond "SHOULD stop pushing and requesting its chunks".

**279. Pieces under a signed root, the whole proof, or announce and pull** ([Chapter 34](34-waggle.md))

- *Question.* How should 16 to 64 proofs of about 200 kB reach every node in a slot? Asked in the PQ-CL breakouts from 18 November 2026.
- *Choice.* (d), for version 1 and the devnets. Kamil set both constants to 0 on 3 December, without a stated reason.
- *Otherwise.* In Kamil's `leansim` runs, (a) sends 6.3 to 6.8 times one copy, 86 MB per host with four proofs per committee, "about 14 s" of a 50 Mbit/s uplink. (b) sends the fewest bytes but was the slowest with one proof (1,976 ms in Csaba's runs), because each hop waits for a whole proof.
- *Status.* (d): Devnet (pq-devnet-4). (c): Devnet (pq-devnet-3), given up. (a): Devnet (pq-devnet-2). No fork contains aggregate proofs. "It's not for mainnet, definitely", Kamil had said of version 1 (2 December).


### Chapter 35. Informed diffusion and SEACAST: push a little, ask for the rest

**280. A fixed chunk size, not a fixed chunk count** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* How should the builder cut the payload: into a fixed number of chunks, or into chunks of a fixed size? Debated from September 2026, when EIP-8411 fixed the count at 64.
- *Choice.* SEACAST Lite uses (b) with `UNIT` = 16 KiB as the builder's default. In Kiraly's sweep "the A family reaches its floor at 16 KiB": 16 instead of 32 KiB cut both latency statistics "by about a tenth", 8 KiB "adds no speed and doubles control bytes again", and 64 KiB chunks "cost 15-40 % over 32 KiB".
- *Otherwise.* With a fixed count of 64, a 128 KiB payload is cut into 2 KiB chunks (each with its proof, ID and announcement) and a 10 MiB payload into 160 KiB chunks. Chunks that large bring back store-and-forward at every hop: one takes 26 ms per hop at 50 Mbit/s and 66 ms at 20 Mbit/s.
- *Status.* SEACAST Lite default (Proposed); proposed for EIP-8411 in pull request #12674 (`PLAIN_CHUNK_SIZE` = `RS_CHUNK_SIZE` = 16,384 bytes; open draft, November 2026).

**281. Push a little and pull the rest, instead of pushing to everyone** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* When a node forwards a chunk, how many of its mesh peers should get it unasked? Studied in PPPT (2025) and in the EIP-8411 measurements of September-October 2026.
- *Choice.* (e), with R = 2 once the payload is coded (card 11, Section 35.7.2), and 6 for forwarding nodes with an uplink of at least 500 Mbit/s (card 17). Push early, when a push is almost surely useful; announce late, when it is almost surely a duplicate.
- *Otherwise.* With (a), tier 1's 6.5 copies per node stay. With (b), every hop costs three link delays: our own model gives pure announce-and-pull almost no waste but 9.2 s median for 2 MB on an all-home network (Section 35.3), and in the harness pulls cost latency "above 100 Mbps".
- *Status.* SEACAST Lite default (Proposed). Not in EIP-8411's base text; the Waggle version of EIP-8411 (pull request #12671, Chapter 34) has a push to 2 peers during a time-based push phase.

**282. One ask at a time, with two timers and a park** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* A node lacks a chunk that several peers have announced. Whom does it ask, and when does it give up on a peer? Set in September 2026 and amended by the formal model in October.
- *Choice.* (d) with k = 1, a 200 ms window, a 400 ms promise and a 30 s park per (peer, group), plus the last resort since v0.5. (a) brings back the duplicates that card 3 removed; (b) waits forever on a peer that never answers.
- *Otherwise.* (c) with k = 2 cuts the exposure to withholders and costs duplicates; the September post names "two requests allowed in parallel, or a lower move-on timeout" as tuning knobs. A fixed 200 ms window is too short on thin links: "on a thin link a slow answer is asked for again and both arrive".
- *Status.* SEACAST Lite default (Proposed). The Waggle version of EIP-8411 has one outstanding request per peer with a timeout of 500 ms plus 16 µs per byte (Chapter 34).

**283. Code before diffusion: compress, then Reed-Solomon at rate one half, checked by re-encoding** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* Should the builder add redundancy before the chunks leave, and how? Studied in September 2026; proposed for EIP-8411 in November 2026.
- *Choice.* (c), systematic Reed-Solomon over GF(2⁸), rate one half, with consistency checked by every node at level 2. Compressing first makes data and parity as small as the compressed payload.
- *Otherwise.* With (a) the last chunk sets everyone's time: tier 2 is 0.87 s against tier 3's 0.71 s in the all-home network, and withholding stretches the tail. With (b), "a coded set carries parity for the envelope's uncompressed size, and a builder on a slow uplink spends the time to send it" (pull request #12674's own rationale).
- *Status.* SEACAST Lite (Proposed). EIP-8411 base text: no code. Pull request #12674 (open draft, 19 November 2026) proposes a Reed-Solomon scheme over the uncompressed envelope and proposes compressing first as an open option.

**284. Holdings bitmaps instead of blind pushes and cancellation after the fact** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* How should a node learn which chunks its neighbours already have? Added in tier 4 (October 2026), from FullDAS (2024).
- *Choice.* (e). It replaces "one message id per chunk" with "a peer's whole holding in a few bytes", and gives cards 8, 9, 10, 12, 14 and 16 their input.
- *Otherwise.* With (a), each 1 MiB payload costs 7,168 bytes of IDs per full holding instead of about 53, and none of the later cards has a picture to read. With (b), the exchange sits on the critical path, which is why variant B was about a fifth slower than A.
- *Status.* SEACAST Lite (Proposed). In SEACAST itself, holdings and offers are a first-class `Have` message with an `offer` flag. The Waggle version of EIP-8411 carries `have` and `request` bitmaps (Chapter 34).

**285. One window per node, instead of sending on every connection** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* How much should a node hand to its transport, and how should its uplink be shared among dozens of connections? Added in tier 4 (October 2026).
- *Choice.* (d). The backlog must stay where the protocol can still act on it (cancel, rarest, projection).
- *Otherwise.* Without the window (and card 16's guard, which the implementation tied to it), tier 4's tail was 12 % longer at 50 Mbit/s and "nearly half again as long at 10", where most nodes missed 3 s in a few payloads. The author's reading of ECBroadcast's results (Section 35.10) is that sessions on every connection without a sender-side window let duplicates fill the links.
- *Status.* SEACAST Lite default (Proposed); SEACAST counts its window in bytes over all object types. Not in EIP-8411 or its Waggle version.

**286. One protocol for broadcast and for sampling** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* Should the payload's broadcast and the columns' and rows' sampled diffusion share one protocol, and on what wire? Drafted from October 2026; decisions [D1] and [D11] taken on 13 November 2026.
- *Choice.* (d). "Broadcast is just the special case of sampled diffusion in which each node's sample is the whole object." A subscription per column discloses a node's samples to every peer. [D1]: "The extension alone was not taken: it gives up interest without subscription and the floor and direction of the push relation." [D11] keeps gossipsub topics as the rendezvous: "This keeps the stock path."
- *Otherwise.* (a) and (b) keep every node's interest equal to its subscriptions, so a sampler joins topics it does not forward on, and duty cannot be separated from interest. (c) can be adopted inside today's topics, which is why it remains one of the bindings.
- *Status.* Proposed: specified in detail, but only in the author's own repository, with no EIP and no merged Ethereum or libp2p specification (28 December 2026); not implemented in any client; colours between 1 and N left "for later study" (decision [D10]: measured at M = 1 and M = N only).

**287. Whom a source offers its chunks to** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* A source pushes each chunk to two peers. Which of its other peers does it offer the chunk to? Decided for the payload on 5 December 2026 and for the columns on 23 December (`SOURCE_OFFERS_TO`, §4.7).
- *Choice.* (b) for columns, (a) for the payload and for rows. A column leaves its source through few peers.
- *Otherwise.* With (a) for columns, a source surrounded by withholders loses columns. With (b) for the payload, a home builder is slower and names itself to every link.
- *Status.* Default values of `seacast.md` v0.13.0 (Proposed). A source may set either value for any type, because no other node depends on it. A column source on a home uplink was not measured.

**288. An executable specification and a formal model as part of the protocol's delivery** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* In what form should a networking protocol be specified, and how should it be checked before clients implement it? A choice of the author from the first release (v0.3, 5 October 2026).
- *Choice.* (d), "in the style of the consensus specs". The toy runs the document, so rules are complete; digests catch unintended change; comparing with the implementation found two implementation bugs; the Quint model found F1-F10, and the work on the proofs found F11 to F14.
- *Otherwise.* With (a) or (b), F1 (a triangle that never completes) would have been a bug to find in a devnet, and the implementation bugs would have shaped published figures without anyone knowing. (d) has costs that the repository admits: the models are written by hand at older rules (Quint at v0.5, Veil at v0.8 plus four changes), they can drift from the code, and no proof yet reaches the code itself.
- *Status.* In the specification repository since v0.3 (October 2026); the Quint model stays at v0.5's rules; Veil proofs at v0.8 plus four later rules; the Lean twin covers the code of both documents.

**289. Fix the dissemination schedule in the EIP, or leave it to nodes** ([Chapter 35](35-informed-diffusion-and-seacast.md))

- *Question.* Should EIP-8411 specify exactly whom a node pushes to and when it asks, or only the messages and what they mean? Raised in pull request #12674 (19 November 2026).
- *Choice.* Not decided. The argument for (c) is the same as SEACAST Lite's split between normative meanings and local scheduling: "A client MAY schedule differently without breaking interoperability, provided those meanings hold" (`seacast-lite.md` §0). #12674 says the same in its own words: "a node MAY choose differently".
- *Otherwise.* With (b) as a fixed rule, every improvement needs an EIP change and a coordinated upgrade, and a poor schedule is locked in. Kiraly's preliminary Waggle runs found #12671's rules about 1.7 to 1.9 times slower than SEACAST's tier 4 at the p99 (985 against 556 ms on 100 all-home nodes; Chapter 34 has the numbers and their limits, among them that #12671's rules ran in Kiraly's own re-implementation).
- *Status.* Proposed: an open draft pull request without a review by another author (23 December 2026). The EIP is in no fork, so nothing presses for a decision.


### Chapter 36. Post-quantum votes on the wire: what the simulations found

**290. Keep subnets and shrink them, or change the dissemination protocol** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* The study shows that gossipsub subnets fail home nodes at about 1,600 votes of 2.4 kB per subnet per slot and pass at about 300. Should a post-quantum fork keep gossipsub subnets and reduce their load, or change how votes travel? Raised by the study (24 November 2026).
- *Choice.* For Izar, (e): 256 votes a slot, 0.62 MB, below the 300 votes that passed, and no proofs. The reasons lie mostly outside the network: no aggregation has to be ready for the fork (Section 31.6).
- *Otherwise.* (b) passes the vote stage in the simulation's terms but multiplies proving by five: 320 aggregates and about 79 MiB of proofs produced per slot (Table 36.11), and a recursion tier that the design does not have. (c) keeps the proof stage at 64 proofs and passes the vote stage, but it is a change to staking, not to networking, and the network cannot decide it alone.
- *Status.* (e): Scheduled for Izar (22 December 2026). 16 subnets: Specified (`pq` branch, in no fork). About 80 subnets and a cap of about 150,000: Proposed, as arguments in a draft post. For PQ-DC the strawman proposes 64 vote subnets (Section 36.9).

**291. Everybody forwards, or home nodes as leaves** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* Must every node in a subnet relay all of its votes, as gossipsub assumes, or may weak nodes publish and receive without relaying? Proposed for weak nodes in September 2026; sharpened by the study.
- *Choice.* Today's beacon chain chose (a): every node joins two subnets, so the subnet backbone is wide and hard to capture (Chapter 21). The study shows that (a) fails home nodes at the PQ-Gasper load.
- *Otherwise.* (b) roughly halves copies in two independent simulators, with no latency cost in an honest network; it is weaker when most peers withhold, and D = 3 already disconnected some peers in one of them. Whether D = 4 alone brings a 50/15 node from 115 % of its uplink to the half-uplink line is untested.
- *Status.* (a): Mainnet since 2020 (with BLS); Scheduled for Izar with one subnet. (b): Idea, open pending a security review. (c), (d): Ideas, simulated in parts.

**292. Broadcast, or direct delivery to aggregators** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* Should a vote reach its aggregators through a broadcast that every subnet member relays, or directly, point to point? Asked by the WB-PQ design (autumn 2026) and the avenues post (November 2026).
- *Choice.* Today's beacon chain chose (a) in 2020: votes reach aggregators who are secret until they publish, the voter's network address is hidden in a crowd of relays, and anyone can join. The dc-networking requirements kept (a) for the BLS design.
- *Otherwise.* (b) and (c) cut the bytes a node receives per needed vote byte from about 4-6 to 1.02 in simulation and remove relaying from home nodes. They reveal which node runs which validator to the chosen recipients.
- *Status.* (a): Mainnet (BLS, since 2020), Scheduled for Izar. (c): Proposed, with a design and a small simulation in the repository. (b): Idea, one item of a draft post.

**293. Who aggregates** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* Which machines must receive all votes of a committee in time and turn them into a proof? With BLS this was cheap and could be done by any validator. With 2.4 kB votes and proofs it decides which machines must carry a whole subnet. Debated on the post-quantum consensus-layer calls of November 2026.
- *Choice.* The branch chose (a) on 17 November 2026, because secret self-selection with a signature no longer works (Chapter 31) and proofs are expensive. (b) was postponed on 24 November; Potuz argued that such a change already points to decoupled consensus.
- *Otherwise.* (b) lets only capable machines aggregate, which matches the study's finding that 1 Gbit nodes carry a subnet; the price is a new role with rewards, penalties and Sybil questions, and a smaller set to attack. (c) uses machines that already exist and have reasons to protect their blocks, and it frees home nodes from subnets altogether; the price is that vote inclusion and fork-choice safety depend on a few commercial ...
- *Status.* Open for the fork that brings aggregation. Izar does not need an answer, because nobody aggregates in it. (a): Specified (`pq` branch). (b): Idea for PQ-Gasper, postponed on 24 November 2026; EIP-8292, a related role, is a draft EIP. (c): Idea, explored in a draft post. (d): Proposed (WB-PQ).

**294. A higher bandwidth floor** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* Should the recommendation for an attester's line (EIP-7870, 50/25 Mbit/s) rise so that home stakers can carry a post-quantum subnet? Discussed in November 2026.
- *Choice.* EIP-7870 is a recommendation, not a protocol rule, and no change was made. The study's author sorts a higher floor among the changes that would be kept for PQ-DC (in personal, unreviewed slides of 17 November).
- *Otherwise.* (b) would let a home node relay one subnet in the model, but only on a line that loses almost no packets, and with two seeds passing by a few nodes. It excludes every staker whose line is slower, and the sources give no count of how many that would be.
- *Status.* Idea. EIP-7870 is a Living informational EIP, unchanged on this point on 23 December 2026.

**295. How to carry the aggregate proofs** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* Which broadcast carries the post-quantum aggregate proofs, up to 64 objects of 200 to 300 kB per slot? Asked on the post-quantum breakouts of 27 November and 1 December and on P2P call #12 (2 December 2026). It concerns the devnets and a fork with aggregation, not Izar, which has no aggregate proofs.
- *Choice.* Not final. On P2P #12 nobody objected when Kamil proposed to build the new protocols "on top of Waggle", and the proof protocol was given the name WOOF.
- *Otherwise.* (a) is the only option already in every client, and a node checks the proof before it forwards it; but it sent 6.3 to 6.8 times the one-copy bytes, 86 MB per host with four proofs per committee, about 34 s of Bob's uplink. (b) gave the only full coverage by 4 s in every run, at 1.8 to 1.9 times one copy (23.7 MB, about 9.5 s of Bob's uplink); an invalid proof reaches most nodes before anyone can check it.
- *Status.* (e): Devnet (pq-devnet-4, 12 December 2026), as EIP-8529 in an open pull request (#12792, head `2d8a596`). For PQ devnet 5 Kamil Salakhiev said they "might just stick with WOOF" (P2P call #13, 16 December). (b): Devnet (pq-devnet-3), the slowest of the three. (a): Specified in the `pq` branch, Devnet (pq-devnet-2). (f): Proposed by one author, not adopted. No fork contains aggregate proofs yet.

**296. Votes by announce and request** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* Should single post-quantum votes travel by an announce-and-request protocol instead of gossipsub? Asked by the PQ-DC write-up of 3 December 2026 and the strawman of 4 December.
- *Choice.* For Izar, (a), because 256 votes a slot are few and the call of 22 December wanted no change of the network layer (Section 36.11). Sukun Tarachandani, Pollinate's own author, wrote in the chat of P2P call #13 (16 December): "I think pq-orbit will be fine without it and that's the point of the system, minimal possible changes.
- *Otherwise.* (a) is in every client and has been run at full scale; tuned, it carries 400 to 600 votes per subnet on home links, not 1,600, and 3.95 copies per vote in the strawman's runs. (b) and (c) cost a round trip per hop and a new protocol on Waggle; their runs are at 100 to 2,048 nodes, with agent code or agent reports, and under full slot load nothing passes at 50/15 yet.
- *Status.* (a): Mainnet (with BLS), Scheduled for Izar. (b), (c), (d): Proposed, not in any specification. No devnet has carried votes on anything but gossipsub.

**297. Rounds of 32 slots for the PQ-DC networking design** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* How many slots should one round of PQ-DC finality votes span, and should votes stay tied to the slot? Asked by Yann Vonlanthen's write-up of 3 December 2026.
- *Choice.* (c), coupled to the slot, decided by Yann Vonlanthen on 3 December: "we're fine with 32-slot rounds, especially for the regular path", and "let's consider the version coupled to slot for now - add slot decoupling in future version". By the agents' figures the mean vote load per node is then about 7.0 Mbit/s at gossipsub's 4.5 copies, against 28.2 Mbit/s with 8-slot rounds.
- *Otherwise.* (a) keeps finality near 4.4 minutes but puts four times the votes into each slot, which the study's numbers rule out for home nodes on gossipsub. (c) makes regular finality near two thirds participation slower than Gasper's today (1,047 against 954 s), so the design leans on a fast path, and reward and leak constants must be reviewed.
- *Status.* Proposed: decided by Yann Vonlanthen for the networking design, not specified (`SLOTS_PER_ROUND` is 8 in EIP-8453 at `pq` `4aa9b2e`, 15 December 2026).

**298. 64 vote subnets and 4 aggregation subnets for PQ-DC** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* How should PQ-DC finality votes and their proofs be laid out over topics? Asked by the same write-up.
- *Choice.* (b) with 4 aggregation subnets, decided by Yann Vonlanthen: "We like option 2 - perhaps lets go for that, but with 64 subnets - 256 subnets as future option ... 4 intermediate aggregator subnets". The woven covers with a uniting merge and the global topic are the agents' proposal, for resilience.
- *Otherwise.* (a) would put 1,953 votes per subnet per slot at 32-slot rounds, more than the 1,600 that failed in the study. (c) shrinks a subnet to about 122 votes per slot; the agents note that 256 subnets do not fit `attnets`, the field in which a node advertises its subnets, and Yann left them for later.
- *Status.* Proposed: subnets decided by Yann Vonlanthen for the networking design; woven covers, global topic and re-merge proposed by agents. Not in any specification branch as of 23 December 2026.

**299. PQ-Gasper or PQ-DC after PQ Orbit, in the light of the study** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* Which design should bring back the votes of the whole validator set after Izar, and what does the simulation of PQ-Gasper's vote stage say about it? Asked on the working group's calls since 17 November 2026.
- *Choice.* None yet. The study's author prefers (c): "to me it seems that doing PQ-DC seems preferable".
- *Otherwise.* (a) is ruled out by the study for home nodes on EIP-7870 links, unless its assumptions are wrong in the optimistic direction (Section 36.10). (b) can be made to pass in simulation, at the prices of Section 36.8: proving, staking rules, a thinner backbone, privacy or a new stack; several of these are "shortcuts" that would be undone later.
- *Status.* Under debate on 23 December 2026, with no date and no fork. PQ-Gasper and PQ-DC (EIP-8453): Specified on the `pq` branch (`4aa9b2e`), PQ-DC with open parts; its networking design is a strawman (Proposed).

**300. A new broadcast for the block in Izar, or gossipsub as it is** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* The block of PQ Orbit is 0.59 MB in a usual slot and up to 2.33 MB after missed slots. Must the network layer change before Izar?
- *Choice.* (a) is the base case, and (b) to (e) stay possible as options. PQ Orbit was chosen because it needs little new code.
- *Otherwise.* (c) and (d) carry larger blocks in simulation, but every client must implement them before the fork, and a mistake would delay the switch to post-quantum signatures. (e) saves the most.
- *Status.* (a): Scheduled for Izar. (b): Proposed, two experimental drafts of 26 December (network-specs #345 and #346); Gossipsub-Plus is each client's own choice. (c) and (d): Proposed. (e): Idea. (f): the specification says 1,024 signatures; a lower limit is under discussion.

**301. The commitment to the chunks is a field of the block body** ([Chapter 36](36-pq-votes-on-the-wire.md))

- *Question.* A relay can check a single chunk only against something that the proposer signed, and the proposer signs only the block. Where does the root of the chunks go?
- *Choice.* (a), proposed by Csaba Kiraly. It works for a block with many signatures and for one with a single large proof, and parity chunks fit under the same root.
- *Otherwise.* (b) saves 224 bytes per header message, but proposer slashings, light clients, the state and the Beacon API share the type of the block header, and each would need a new type per fork. (c) costs 2,264 bytes more per block and one more one-time leaf of the proposer's key.
- *Status.* Proposed, in two open pull requests (EIPs #12890 and #13020). In no fork.


### Chapter 37. Choosing the broadcast layer

**302. Which commitment goes into the bid** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* What does the builder sign, so that every chunk of the payload can be checked on its own before the whole payload exists? Whatever goes into the bid is consensus data, so it fixes the chunking for every client until the next fork. Raised by EIP-8411 (September 2026) and by PR #12674 (19 November 2026).
- *Choice.* Not decided. EIP-8411's authors chose 64 "for forward compatibility in case we decide to extend protocol erasure coding via `c-kzg`, which segments data into 64 chunks and extends them to 128".
- *Otherwise.* With (a), a 10 MiB payload has chunks of 163,840 bytes, and adding a code later needs a fork. With (b), the bid grows by 49 bytes over #12671 (81 over Gloas), and each proof grows from 6 to 11 hashes, 192 to 352 bytes per chunk: for a 1 MiB payload in 64 plain chunks, 64 × 160 = 10,240 more bytes, about 1 %.
- *Status.* EIP-8411 (option a): Specified as a Draft EIP, declined for Hegotá (10 December 2026), in no fork. PR #12671 and PR #12674 are open drafts. WOOF's commitment (proofs) is Proposed, in EIP-8529. For the beacon block, EIP-8554 proposes the same kind of descriptor as (b), as a field of the block body.

**303. A framework with bindings, or one protocol with a fixed policy** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* Should the specification fix the rules (whom to push to, when to ask), or only the messages and what they mean, leaving the rules to each client? Raised by PR #12674 (19 November 2026) and on the calls of 24 November to 2 December.
- *Choice.* Open. For (a), PR #12674: "Whom a node pushes a chunk to, when it announces and whom it asks change neither what is valid nor what its peers must accept." For (b), Csaba Kiraly on his specification's size: "Specification is detailed, so that also contributes to its size, but it also contributes to ... being compatible" (PQ-CL #4); Kevaundray on WOOF: "You're just gonna version it".
- *Otherwise.* With (b) as a fixed rule, a poor schedule is locked in until the next coordinated upgrade: on the same carrier, #12671's fixed rules took 985 ms at the 99th percentile against 556 ms for SEACAST's tier 4 in Kiraly's preliminary runs (Section 37.5.1). With (a), clients may run different schedules, so the network's behaviour is harder to predict and to simulate, and a selfish schedule is allowed as long as it keeps ...
- *Status.* Open. The merged Waggle text takes side (a) for the carrier: its usage guideline is "merely suggestive". EIP-8554 separates required rules from a recommended schedule. Kiraly works on "a more minimized spec" of SEACAST (Felix, P2P #12). Release v0.13.0 is not that: `seacast.md` alone has 4,389 lines. WOOF is to be versioned.

**304. The carrier for large objects: a libp2p protocol or a second stack** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* When large objects leave whole-message gossipsub, should they travel on a new libp2p protocol over today's connections, or on a purpose-built stack beside libp2p? Debated since 2025; sharpened on the P2P call of 18 November and the PQ-CL breakout of 1 December 2026.
- *Choice.* For proofs on a devnet, (a): nobody objected on 2 December. jxs gave the reason on 18 November: "To build a new version, you have to build a new transport multiplexer stack, which currently doesn't exist. That's why we're built on top of multistream-select." Potuz warned about any new stack: "Teku took several years to change their networking stack ... it would be good to have the actual numbers" (1 December).
- *Otherwise.* With (b), every client would build a second stack in its own language, where today one implementation exists, and nodes reachable only over TCP could not take part. With (c), each piece pays a full message's overhead: in `leansim`, 64 proof pieces as gossipsub messages left the 95th-percentile host ready after 12.46 / 12.53 s with four proofs per committee, at 8.8 times one copy, before the design was removed from ...
- *Status.* Waggle: Specified as experimental, Devnet as the carrier of aggregate proofs (pq-devnet-3 and 4, December 2026), in no fork. ethp2p: Proposed, on the strawmap for the middle of 2029. Gossipsub extensions: Mainnet (IDONTWANT, in clients) and Specified (Partial Messages); chunks for the beacon block (EIP-8554) Proposed.

**305. Push first or announce first** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* When a node gets a new piece, should it push the piece to peers unasked, or announce it and wait for requests? Every candidate answers it differently.
- *Choice.* For proofs, (c), and the devnets of December support it: with 16 committees the push window was the slowest of three transports on small nodes, and announce and pull the fastest (Table 36.16). For large blocks EIP-8554 recommends a push to two peers and announcements to the rest.
- *Otherwise.* In `leansim` with one proof per committee, announce and pull reached 95 % of hosts after 3.05 / 2.83 s against WOOF's 1.44 / 1.43 s, at 1.02 against 1.82 times one copy; with four proofs per committee it was faster (2.03 / 2.07 against 2.87 / 2.88 s) and sent 13.1 MB per host against 23.7 MB. Push only (whole proofs on gossipsub) sent 6.3 to 6.8 times one copy.
- *Status.* For proofs: (c), as EIP-8529, Devnet (pq-devnet-4, December 2026). (b) with proofs: Devnet (pq-devnet-3), given up. (e): Proposed by one author. For payloads and for the votes of all validators: open. For Izar: (a), Scheduled.

**306. Coded or uncoded pieces** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* Should a producer add parity, so that any k of n pieces rebuild the object, or send plain chunks that a receiver needs all of? Open for payloads since EIP-8411 (September 2026) and for proofs since WOOF (23 November 2026).
- *Choice.* Open. For coding, ethp2p's notes: an object becomes n pieces, "any `k` of which reconstruct it", so a node never waits for a particular one; and Kamil Salakhiev's own report: SEACAST "is the one to tune if erasure coding matters, for example against withholding producers, which none of these runs model".
- *Otherwise.* Coding doubles what the source pushes: at home, 0.85 s for #12671's plain pushes against 1.74 s for #12674's coded ones (Table 37.10). In Kiraly's Waggle runs the code cut the mixed network's 99th percentile from 775 to 540 ms, for 1.65 against 1.85 MiB per node, and changed little at home (985 to 938 ms).
- *Status.* Open. Proofs: plain chunks in EIP-8529, Devnet; coding is listed there as an open question, and Kiraly has proposed a change under which any 32 of the 64 chunks rebuild the proof (11 December). SW-Pull+2: Proposed by Kiraly. Beacon block: EIP-8554 has a plain scheme that everyone must support and an optional coded one, which "showed no gain at the simulated sizes" and was not run with the EIP's own forwarding. Payload: PR #12674 (open draft) adds a coded scheme. SEACAST and ethp2p: coded.

**307. One transport for everything, or one per object type** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* Should every object use one carrier, with rules written per object, or should each object get the protocol that suits it, on whatever carrier? Raised on the P2P calls of 18 November and 2 December and on the PQ-CL breakout of 27 November 2026.
- *Choice.* For Izar, (a): it has no proofs, and a fast path should not wait for a new stack (ACDC #194). For the devnets with proofs, (d), moving towards (b).
- *Otherwise.* With (a) and aggregate proofs, the proofs alone would cost a home relay about 86 MB per slot at four proofs per committee, about 34 s of a 20 Mbit/s uplink (Table 37.11). With (b) for votes too, the vote binding's default pushes each new vote to 8 random peers, the same fan-out as a mesh of 8, so a home node uploads no less than today (Section 36.8.7).
- *Status.* (a): Mainnet, and Scheduled for Izar with optional improvements. (d): Devnet (pq-devnet-3 and 4, and the plan for pq-devnet-5), with the proofs on WOOF and everything else on gossipsub. (b) for payloads and votes: Proposed; EIP-8411 and EIP-8334 were declined for Hegotá on 10 December 2026. (c): Proposed.

**308. Keep gossipsub for small messages, or replace it everywhere** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* If large objects move off gossipsub, do votes, blocks and other small messages stay on it? Implicit in every proposal since 2025; explicit in the scope of the devnets since 27 November 2026.
- *Choice.* (a) in practice. Felix Lange on 18 November: "we will still be using Gossip Sub for, you know, a while". jxs in the same call's chat: past changes to gossipsub in the consensus layer, such as IDONTWANT and Partial Messages, were done "by being retrocompatible".
- *Otherwise.* With (b), the vote binding with post-quantum signatures saves little per byte over separate votes. With 2,264-byte signatures a bundle of 50 votes is 113,744 bytes against 120,400 for 50 single votes, a saving of 5.5 % (Table 34.8).
- *Status.* (d) for Izar as the base case, Scheduled; (a) on the PQ-Gasper devnets. EIP-8334's Waggle variant: Proposed, declined for Hegotá. Pollinate: Proposed for PQ-DC votes. "p2p unification": on the strawmap for the middle of 2029.

**309. Where the rules live** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* Which document is the specification of a broadcast rule: a libp2p specification, an EIP, the consensus specifications, or the new networking specification repository? Discussed on the P2P call of 18 November and ACDT #105 (30 November 2026).
- *Choice.* Moving to (d). Waggle was merged into network-specs as `broadcast/waggle.md` on 11 December 2026 (pull request #334), and since 22 December WOOF is also proposed there, as `consensus/woof.md` (pull request #343, open).
- *Otherwise.* The split costs readers: WOOF now has two texts, EIP-8529 and `consensus/woof.md`, and they already differ in a few validation rules (Chapter 34, Section 34.6.4). In November a client team needed four places with four review processes.
- *Status.* Waggle: Specified in network-specs with the front matter `status: experimental`; the older draft in libp2p/specs is still open. WOOF: open pull requests in both repositories. EIP-8554 and EIP-8577: open pull requests in the EIPs repository. Izar's gossip topics: in the consensus specifications (`specs/izar/p2p-interface.md`).

**310. A gossipsub baseline on a devnet first, or build on Waggle at once** ([Chapter 37](37-choosing-the-broadcast-layer.md))

- *Question.* Should the devnets with aggregate proofs first measure the existing gossipsub path, and change the network only if the numbers demand it, or should they start with WOOF on Waggle? Argued on the PQ-CL breakouts of 24 November to 1 December and on P2P #12 (2 December 2026).
- *Choice.* (c), after an argument. For (a): Mark, "the very first thing that we need to do on the next devnet is actually just get a baseline measurement with gossipsub"; Justin Traglia, "only change ... drastic changes to networking, if they're necessary"; Potuz, "it would be good to have the actual numbers" (all 1 December).
- *Otherwise.* With (a) alone, the group would know that gossipsub is slow for small nodes at 16 committees, but not whether WOOF is better. With (b) alone, two results would be missing: gossipsub is the fastest transport between supernodes and as good as the others with one committee, and the push window, which looked good in simulation, fails on real clients.
- *Status.* Done for proofs: pq-devnet-2, 3 and 4 (8 to 12 December 2026; Table 36.16). For PQ Orbit, orb-devnet-0 has run since 17 December and finalizes, but on servers and without published delivery times (Section 36.11.5). The baseline with slow links is planned: orb-devnet-1 carries "orbit consensus on gossipsub" and has no launch date yet.


### Chapter 38. Secure channels and node identity after elliptic curves

**311. Hybrid or pure post-quantum key exchange** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* When a handshake adds ML-KEM, should it keep the classical X25519 (or secp256k1) exchange next to it? Every proposal of 2025-2026 had to answer this. The statements of December 2026 asked the question again from the other side: is the classical half still worth keeping?
- *Choice.* (b), everywhere. TLS libraries ship X25519MLKEM768; the libp2p Noise proposal (libp2p/specs#723, June 2026) mixes ML-KEM-768 into the Noise chain "alongside the X25519 DHs" and "stays secure if either primitive holds"; the Tectonic RLPx proposal uses X-Wing "to provide hybrid security"; the draft for QUIC between nodes (December 2026, Section 38.3.6) requires support of X25519MLKEM768.
- *Otherwise.* (a) would gain simplicity: one primitive to implement and audit, 64 bytes less on top of about 2,272, and no dependence on a curve whose classical strength was publicly questioned in December 2026. Tectonic's own third protocol (Section 38.3.4) is "quantum only", and the NSA's CNSA 2.0 suite, as Valsorda describes it, requires ML-KEM-1024.
- *Status.* Hybrid TLS: on mainnet consensus-layer QUIC connections where both peers' libraries support it (Section 38.6). Hybrid Noise, hybrid RLPx and QUIC between execution nodes: proposed. No proposal dropped the classical half after the statements of December (checked on 23 December 2026).

**312. KEM-based authentication or large signatures** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* How should a post-quantum handshake prove a node's identity? Open for devp2p since the PSE survey (April 2025); asked again for libp2p in 2026, and for both layers in December 2026.
- *Choice.* Not decided, but the newest drafts of both layers take (a) with ML-DSA inside TLS 1.3 (Sections 38.3.6 and 38.6.2). The reason is reuse: TLS defines the whole flow, and libraries implement it.
- *Otherwise.* (a) is the largest: about 18.6 KB were measured for a full handshake with ML-DSA-44. (b) is smaller and needs one primitive, but it costs a round trip, it needs the peer's 1,216-byte KEM key before the handshake, and it gives up something signatures give for free: a record or packet signed once can be checked by anyone later, a KEM proof convinces only the peer in the session.
- *Status.* (c) is the de facto state of libp2p on mainnet. (a) is proposed for QUIC between nodes (network-specs PR #340, ML-DSA-44) and for libp2p peer IDs (libp2p/specs PR #710, ML-DSA). (b) is proposed for RLPx only.

**313. Which KEM handshake for RLPx** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* Of the three signature-free handshakes, which one should replace RLPx's `auth`/`ack`? Asked by the Tectonic Labs post, March 2026.
- *Choice.* The authors recommend Protocol 2: it "achieves all the desired security properties (forward secrecy + explicit key authentication) while relying only on standard, well-understood hybrid KEM constructions". The extra round trip is accepted because "the handshake occurs only once per peer connection and Ethereum nodes maintain long-lived peer connections".
- *Otherwise.* Protocol 1 saves 2,400 bytes and one message, but a node whose static key leaks (or is broken later) exposes every recorded session, which is exactly the HNDL problem the migration is meant to solve. Protocol 3 would save about 400 bytes per handshake (7,136 - 6,728), which for a node with 100 peers is about 40 KB per full rebuild of its peer set, at roughly 9 times the KEM computation and without the hybrid ...
- *Status.* Proposed (ethresear.ch post; no EIP and no pull request in the network-specs repository on 23 December 2026). The size figures in the post still contain the errors corrected above.

**314. Node IDs as hashes of large keys** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* When the identity key grows to kilobytes, what is the node ID? It is the Kademlia position in discovery, the value in an enode or a static-peer list, and the thing a dialer checks in the handshake.
- *Choice.* (b) in every post-quantum proposal. A post-quantum key cannot serve as a Kademlia position or fit an enode string, and a hash keeps the XOR distance metric of Chapter 4 unchanged. libp2p already does this: the ML-DSA peer-ID proposal notes that "Because all ML-DSA public key encodings are much larger than 42 bytes, ML-DSA peer IDs always use SHA-256 multihash."
- *Otherwise.* With (a), node IDs of 1,216-2,592 bytes would make every routing-table entry, FINDNODE target and enode kilobytes long. With (c), identity would depend on chain state, which a node that is still syncing does not have, and registration would cost gas.
- *Status.* Hashes are mainnet practice in discv5 and libp2p; hashes of KEM keys (Tectonic, March 2026) and of ML-DSA keys (network-specs PR #340, December 2026) are proposed.

**315. Discovery without signatures** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* If no post-quantum signature fits a discovery packet or a 300-byte record, should discovery still authenticate anything?
- *Choice.* Not decided, but (c) is where the work goes: the author of discv5 proposes it, and his QUIC draft is made to carry discovery later. All designs agree that the record loses its signature.
- *Otherwise.* (a) multiplies discovery traffic: a NODES answer of 16 ML-DSA-44 records is about 60 KB instead of at most 4.8 KB, and every forged packet costs a signature verification. With (b), Mallory can fill routing tables with false addresses for real node IDs at no cost; each such entry costs a victim one failed dial before it is discarded.
- *Status.* (b) is proposed for discv4 (Tectonic, March 2026). (c) is proposed for discv5 and the ENR (issue #294, open on 23 December 2026; no specification text). (d) is Specified in the discv5 documents (Chapter 46).

**316. A new Noise protocol beside `/noise` instead of changing `/noise`** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* How should libp2p add ML-KEM to Noise without a network-wide switch day? Raised in libp2p/specs #723, June 2026.
- *Choice.* (a), "keeping the spec's 'one id, one fixed suite' design": libp2p chose Noise in 2019 partly because it has no cipher negotiation (Chapter 17), and a new id keeps that property. Mixed fleets fall back with "no flag day".
- *Otherwise.* (b) would break every deployed `/noise` peer, or it would reintroduce in-band negotiation, the complexity that Noise was chosen to avoid. (c) costs nothing in Noise, but it leaves TCP connections classical until TCP is retired or carries TLS; Ethereum is moving in this direction (Section 38.5.5).
- *Status.* Proposed: libp2p/specs PR #727 (open) and rust-libp2p PR #6481 (draft), both checked on 23 December 2026. We found no Ethereum client that uses hybrid Noise.

**317. One node key in the certificate, or a host key that signs a TLS key** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* When node identities become ML-DSA keys, does the node key itself sign the TLS handshake? Asked in issue #294 on 3 December 2026.
- *Choice.* Not decided. For (a): one key and one signature fewer per side, 6,152 instead of 9,884 bytes, and no libp2p.
- *Otherwise.* With (a), a stolen TLS key means a new node ID, and with it new subnets and custody columns (Chapter 18). With (b), every handshake pays for the second key.
- *Status.* Proposed, both. PR #340 is an early draft; the post is a research proposal. Izar needs neither.

**318. Upgrade RLPx in place or move the execution layer to QUIC** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* How should devp2p's transport become post-quantum? Open since 2025.
- *Choice.* Not decided formally, but only (b) is being written as a specification. On the P2P call of 16 December Lange said about the execution layer: "we for sure know that we have to replace the protocol there" (01:05:53).
- *Otherwise.* (a) is the smallest change to clients and its handshake has 7.1 KB instead of 18.6 KB. But it keeps the frame layer that the devp2p specification itself calls "broken" because both directions reuse one AES-CTR keystream, and it needs its own new identity type in discovery anyway.
- *Status.* (a) Proposed (ethresear.ch, March 2026). (b) Proposed (draft PR #340, opened 15 December 2026). (c) Idea.

**319. When to migrate (key exchange now, identity before Q-day)** ([Chapter 38](38-pq-channels-and-identity.md))

- *Question.* In what order, and how early, should the network's cryptography change? Discussed since the PSE survey (April 2025); stated on All Core Devs in November 2026.
- *Choice.* (b) on the consensus layer, in practice: TLS became hybrid through library defaults, and identity proposals are early. The arguments are the deadline, cost and dependency reasons of Section 38.9.1.
- *Otherwise.* (a) leaves every session recorded until the change readable after Q-day, and gives the identity redesign, which needs all clients and a new discovery protocol, no time. (c) delays the cheap fix until the identity design is finished; for the execution layer this is the price today.
- *Status.* Hybrid TLS on mainnet consensus-layer QUIC connections where both sides support it; everything else is classical. Post-quantum node keys are Proposed for all protocols (Table 38.6) and Scheduled for none. Chapter 41 places this in the overall fork plan.


### Chapter 39. Post-quantum transactions and the execution-layer network

**320. Stateless hash-based signatures (leanSPHINCS) for accounts** ([Chapter 39](39-pq-transactions.md))

- *Question.* Which post-quantum signature family should Ethereum accounts use by default? Discussed in the PQTS breakout series from February to November 2026.
- *Choice.* (c), with (e) still allowed as a wallet choice. The arguments recorded in PQTS #14 and ACDE #247: one hash-based family across consensus, transactions and data availability; assumptions that rest only on a hash; cheap aggregation inside leanVM for Keccak-based schemes; and no precompile that a future zkEVM would have to prove.
- *Otherwise.* With (a) and Falcon, each transaction would carry 666 bytes of signature instead of 6,772, about 10 times less, and Table 39.3 shows that today's pool rules would hardly notice. The ML-DSA camp also had a real argument: cloud key management services and hardware security modules already sign with ML-DSA (EIP-8355 motivation), and a hash-only path "risks non-compliance with HSMs and Web2 infrastructure" (PQTS #10).
- *Status.* The leanSPHINCS verifier is part of the EIP-8141 Draft text since 5 December 2026 (**Specified**, Section 39.3.2), and EIP-8141 is Scheduled for Inclusion in Hegotá. The scheme is under audit. Whether the fork also gets a second verifier for users who need a NIST standard is not settled: on 17 December 2026 ACDE #251 declined further verifiers by default and left one last discussion for 29 December. Three open pull requests propose such verifiers: ML-DSA-44 (EIPs PR #12902), SLH-DSA (EIP-8562, PR #12945) and the larger classical curves P-384 and P-521 (PR #12955). Section 39.3.3 explains what the call prefers instead.

**321. A 40-byte signature hash, taken with SHAKE256** ([Chapter 39](39-pq-transactions.md))

- *Question.* Which hash of the transaction does a 160-bit signature sign? Decided in EIP-8141 on 17 December 2026 and presented at ACDE #251 on the same day.
- *Choice.* (d). A collision in the hash moves Alice's signature to another transaction, so the hash needs the strength of the signature: 320 bits of output for 160 bits against collisions.
- *Otherwise.* With (a), wallets, libraries and hardware could keep their hash code, and the transaction signature would be worth 128 bits instead of 160 against an attacker who can choose what Alice signs. The cost of (d) is that every program that builds a frame transaction needs a second hash function, and that the hash does not fit in one 32-byte EVM word.
- *Status.* Specified (EIP-8141 Draft). A client developer proposes to hash an SSZ tree instead of the RLP bytes; ACDT #108 put this off until hegota-devnet-2.

**322. The public mempool relays only self-paying senders** ([Chapter 39](39-pq-transactions.md))

- *Question.* Which frame transactions may a node gossip, when the payer can be another account than the sender? Decided in the EIP-8141 text on 21 December 2026 (pull request #12991).
- *Choice.* (c). A shared payer lets one change of state invalidate many pending transactions.
- *Otherwise.* With (b), users without ETH could send through the public pool, but every node would need the paymaster code, its balance reservations and a second set of rules. With (a), nodes would keep reputation tables, as ERC-4337 bundlers do.
- *Status.* Specified (EIP-8141 Draft since 21 December 2026).

**323. How post-quantum signatures enter EIP-8141** ([Chapter 39](39-pq-transactions.md))

- *Question.* How does a frame transaction declare a post-quantum signature, and where do its 7 kilobytes travel? Open from the leanSPHINCS pull request of 4 November 2026 until the merge of PR #12714 on 5 December 2026.
- *Choice.* (A2), merged into the Draft on 5 December 2026. The EIP's rationale: proof frames "provide the same inputs without a second list and also cover bespoke signature schemes and proof systems such as STARKs", and a new scheme "does not change the transaction format".
- *Otherwise.* Without aggregation the four designs carry about the same bytes: 7,921 to 8,073 bytes per transaction between peers, measured with 7,740-byte signatures. So segregating the witness saves no bandwidth.
- *Status.* Specified: EIP-8141 Draft since 5 December 2026, verifier addresses provisional. EIP-8141 is Scheduled for Inclusion in Hegotá; none of the alternatives is scheduled. Still open: the EIP defines the form of a transaction without its proofs for hashing only, "it does not accept it in a transaction", and it sets no lower price for a removed proof. The adaptation of EIP-8288 to proof frames (PR #12787) and EIP-8504 (PR #12672) are open pull requests on 23 December 2026.

**324. Scheme agility through account abstraction, not one enshrined scheme** ([Chapter 39](39-pq-transactions.md))

- *Question.* How should the transaction format support post-quantum signatures? Settled in principle in PQTS #1 (2026-02-04) and in practice when EIP-8141 was scheduled (ACDE #244, 2026-08-27).
- *Choice.* (e), EIP-8141: until 4 December 2026 with a short numbered registry of protocol-validated schemes, since 5 December with protocol verifiers at reserved addresses (Section 39.3.2). Accounts change their validation logic without a fork; key rotation is native; and proofs stay hidden from the EVM so that they can be aggregated later (EIP-8141 rationale; PQTS #4).
- *Otherwise.* With (a), each change of scheme or parameter set would need a fork and a new transaction type, each with its own pool and propagation rules. (The leanSPHINCS set changed three times between 7 and 14 December 2026.) With (b), the format would be agile but the account would still be bound to one key.
- *Status.* EIP-8141 is **Scheduled** for Hegotá (Scheduled for Inclusion at ACDE #244; "spec changes remain possible"). It had been dropped as headliner in April (PQTS #6) and came back. EIP-7851 and EIP-8151 are Scheduled for Inclusion since ACDE #251 (17 December 2026). The scheme inside the protocol verifier is not agile: a verifier is bound to one parameter set. The EIP says that a change before activation "requires an explicit specification update". A commenter asked for a new address for every parameter set after activation, because a change in place would lock every account that stores an old key (ethereum-magicians.org topic 30775).

**325. A lower floor price for the bytes of a protocol proof** ([Chapter 39](39-pq-transactions.md))

- *Question.* What should one byte of a post-quantum signature cost in a block? Decided in EIP-8141 on 19 December 2026 (pull request #12919), after a discussion at ACDE #251.
- *Choice.* (b) with 48 gas. The proof "cannot be padded or chosen freely", so it cannot carry smuggled data, but it still takes space in the block.
- *Otherwise.* With (a), a 60M-gas block would hold 132 transfers instead of 174. With (c), a transfer would cost about 150,000 gas and the block would hold up to 400 of them, but 60M gas would then buy about 2.8 MB of signatures, more than twice the bytes that the floor allows today.
- *Status.* Specified (EIP-8141 Draft). An EIP that adds another verifier must state its own rate.

**326. Aggregate in the mempool rather than in the block or at the builder** ([Chapter 39](39-pq-transactions.md))

- *Question.* Where should post-quantum signatures and privacy proofs be compressed into one proof? Posed in January 2026 (ethresear.ch 23838) and specified in June 2026 (EIP-8288).
- *Choice.* (e). STARK witnesses of 128-512 kB cannot be gossiped per transaction under any pool rule in use; the proving overhead per peer is constant in the number of transactions; the block carries one proof; inclusion lists (FOCIL) could carry the same proof format; and aggregated validator signatures need almost the same circuit (EIP-8288 rationale: the use case "is almost identical to the consensus layer's use case").
- *Otherwise.* With (a), a 60M-gas block holds about 174 transfers instead of about 1,180, and privacy proofs do not fit in a transaction at all; but no node has to prove anything, and Kiraly's runs show the pool carries today's signature load at about 1 Mbit/s per node, an order of magnitude below the standing cost of (e) (Section 39.6.1). With (b), blocks are small but every hop still carries every signature, and privacy proofs ...
- *Status.* EIP-8288 is a Draft EIP (**Specified**) and not scheduled for any fork on 23 December 2026. On 15 December Vitalik Buterin wrote in the chat of the PQAI community call: "tentative internal plan is to do 8288 in I* and make I* also a really quick single-issue fork that can happen very soon after H*" (00:20:35). I* is the old name of Izar, the fork after Hegotá. One week later ACDC #194 made PQ Orbit the main feature of Izar, and no call has placed EIP-8288 in a fork since. Prototypes exist in ethrex (branch `eip-8288`) and Nethermind; the daisugi testnet v0.3 ran one transaction with a STARK over 20 SPHINCS signatures (PQTS #17, 2026-10-28), aggregating once per block rather than per interval (PQTS #16 decision) (**Devnet**). Its wire protocol exists as two Draft EIPs merged on 2026-11-23, EIP-8512 (`eth/74`) and EIP-8437 (`eth/75`) (**Specified**), with provisional message IDs.

**327. A frame mode for dependencies, not an EVM opcode** ([Chapter 39](39-pq-transactions.md))

- *Question.* How does a transaction declare what the block proof must cover? Decided by the EIP-8288 authors (June 2026).
- *Choice.* (c). A pool node must know all dependencies of a transaction before it accepts it, and must be sure that later execution will not create new, unproven ones.
- *Otherwise.* With (a), a node could accept a transaction and discover during execution that it depends on a proof nobody has: an easy way to fill pools with transactions that can never be included. Option (b) is "viable" in the EIP's words, but forces EVM execution and dependency validation to run one after the other.
- *Status.* Part of the EIP-8288 Draft (**Specified**).

**328. Push proofs every interval, or announce coverage and fetch** ([Chapter 39](39-pq-transactions.md))

- *Question.* How do aggregated proofs travel between mempool nodes? Open in November 2026; EIP-8288 describes push, EIP-8437 announce-and-fetch.
- *Choice.* None yet. The argument is the triangle of Chapter 5 again.
- *Otherwise.* If (a) is kept with 50 transaction peers, upload would be 50 × 256 KiB × 8 / 1 s ≈ 105 Mbit/s, impossible for any home node: so (a) cannot survive unchanged. With (d), honest nodes save bandwidth, but a node that skips fetching a raw transaction because someone announced a covering proof can be misled: Kiraly notes that "an announced proof that the node never requests can still hold back the raw fetch", and that the ...
- *Status.* (c) is **Specified**: EIP-8437 was merged as a Draft on 2026-11-23 as `eth/75`, with Kiraly among its authors. Its announcement lists per-transaction metadata for mode 0 wrappers of at most 17 transactions. For every other wrapper, so for every aggregate, a peer requests this list with `GetProofWrapperManifests`. Design 4 is **Proposed** (a forum post and a pull request). Under debate.

**329. Where the signature is verified** ([Chapter 39](39-pq-transactions.md))

- *Question.* Who checks a post-quantum transaction signature, and in what form? This runs through all the 2026 decisions: PQTS #6 and #14, ACDE #247, PR #12616, the proof frames of PR #12714 and EIP-8288.
- *Choice.* (d) as the near-term step and (e) as the goal; (a) and (b) were rejected. The protocol verifiers are claim-only, not precompiles, so that "every leanSPHINCS verification goes through a proof frame, which an aggregate can stand in for" (EIP-8141 rationale).
- *Otherwise.* With (a), verification would cost 3,000-13,500 gas instead of 23,500. The gain would be hidden under the calldata floor, and every ML-DSA transaction would still pay about 150,000-300,000 gas for its signature data at 64 gas per byte, and every future zkEVM would have to prove a lattice verifier.
- *Status.* EIP-8355 **Declined** for Hegotá (ACDE #247, 2026-10-08). EIP-8538 (SLH-DSA-SHA2 precompiles, 230,000 to 710,000 gas) is a Draft of December 2026 without a place in a fork. Further protocol verifiers, such as EIP-8562 for SLH-DSA, are declined by default until the call of 29 December; for (c), the opcode `KECCAKF1600` is planned by default (Section 39.3.3). Option (d) is in the EIP-8141 Draft since 5 December 2026 (**Specified**). EIP-8288 is a Draft (**Specified**) and not scheduled for any fork (Section 39.5.5).

**330. Prepare freeze and recovery rules in advance** ([Chapter 39](39-pq-transactions.md))

- *Question.* What should Ethereum do for accounts that have not migrated when a quantum computer appears? Raised in 2024 (ethresear.ch 18901), drafted in September 2026 (EIP-8425), rewritten in November 2026.
- *Choice.* EIP-8425 takes (c). Until 27 November 2026 it offered (d) as a second path; the rewrite kept only the seed proof.
- *Otherwise.* With (a), the EF's estimate of about 0.1 % of supply in dormant exposed accounts would be at risk, and so would every slow custodian. With (b), client teams would write, test and ship a fork under attack, and a rollback would undo honest transactions as well.
- *Status.* EIP-8425 Draft (**Specified**); `SECP256K1_RETIREMENT_TIME` TBD; not considered for any fork. The seed proof is a RISC Zero STARK with a reference verifier and measured proving times.

**331. Two key profiles with their own limits, one signature format** ([Chapter 39](39-pq-transactions.md))

- *Question.* How many signatures should one account key be able to make? Debated in PQTS #17 and #18 (October and November 2026) and settled by the parameters of `ethereum/lean-sphincs` in December 2026.
- *Choice.* (c). Most accounts sign rarely and on weak devices, and a few sign all day on servers.
- *Otherwise.* With (b) as one full tree for everybody, a Ledger Nano S Plus would need about 31 hours to make a key (Section 39.8.4). Bitcoin's candidate SHRINCS shows the other price of a long life: it allows 2^40 signatures, but it has 128 bits of security, and its signatures are still "only slightly smaller" (ethereum-magicians.org topic 30776).
- *Status.* Specified in the scheme's repository and named in EIP-8141; the audit asks whether the limits fit "the intended use, transaction signing on Ethereum".


### Chapter 40. Data availability after KZG

**332. Encode and prove instead of FRIDA, ZODA or plain Merkle roots** ([Chapter 40](40-pq-data-availability.md))

- *Question.* Which hash-based commitment replaces KZG in PeerDAS? Answered in 2026 by the authors of LeanDA (topic 25642) and of EIP-8479 (created 2026-10-26).
- *Choice.* (c). The LeanDA authors (Meng, Wagner, Kadianakis, Risitano) keep repairability, so that "reconstructed symbols can be reinserted into the network and verify with respect to the (potentially maliciously generated) commitment".
- *Otherwise.* With (a), section 40.2.2 shows the failure: one malicious builder makes honest reconstructors disagree, at no cost beyond one slot. With (b), the surrounding protocol would need new rules for rebuilt cells, for example accepting them only from trusted parties or adding a dispute step; the authors give no numbers, but every PeerDAS mechanism that re-publishes cells (reconstruction, distributed publishing from the ...
- *Status.* Proposed (LeanDA, benchmarked prototype, 2026); Specified as draft EIP-8479, still an open pull request on 23 December 2026.

**333. One SNARK or two for the LeanDA commitment** ([Chapter 40](40-pq-data-availability.md))

- *Question.* Should the LeanDA commitment keep its single proof, whose proved security ends near 2^85 hash queries, or add a second proof for a bound close to 128 bits? Raised by Benedikt Wagner on 24 November 2026 (ethresear.ch 26285).
- *Choice.* Not made. Wagner: "Whether one wants to consider this scheme as a replacement for the original scheme depends on how big the efficiency impact would be."
- *Otherwise.* With (b), the number of hash queries at which the proved bound says nothing moves from about 2^85.3 to close to 2^128 (with 128-bit building blocks, as Wagner states), but every commitment needs two SNARKs, so the prover's seconds of Section 40.3.3 grow; the post gives no measurement of by how much. With (c), there is no square-root loss either, but the author calls it "less efficient than the main proposal".
- *Status.* Proposed (a forum post with a Lean proof, 2026-11-24). EIP-8479 has not adopted it: on 23 December 2026 it still makes one proof for a batch of blobs. It admits: "The current security analysis does not establish the full targeted security level for this construction; however, no attack matching the weaker proven bound is currently known."

**334. One Merkle tree per blob, not one tree per column** ([Chapter 40](40-pq-data-availability.md))

- *Question.* What does a commitment cover: one blob (a row), or a whole block's matrix (with trees per column, as in the LeanDA prototype)? Decided in the EIP-8479 draft (October 2026).
- *Choice.* (a). The rationale: "Anyone holding a blob can derive and seed any of its cells and authentication paths without waiting for the other blobs or their ordering to be finalized.
- *Otherwise.* With (b), a path is known only after the builder fixes the block's blob list. Paths could not be computed from a blob in the pool, a node could not build columns from its own pool with `getBlobs` before the block arrives (distributed publishing, Chapter 23), and every late change to the blob list would invalidate every path.
- *Status.* Specified (draft EIP-8479, December 2026).

**335. Who produces the LeanDA proof** ([Chapter 40](40-pq-data-availability.md))

- *Question.* The proof needs the whole blob as private input and costs CPU time. Who computes it, and when? Open in the EIP-8479 draft (still on 23 December 2026), which says only "proof producer".
- *Choice.* Not made. Since 8 December 2026 one proof may cover the blobs of several transactions, so a later actor can cover more blobs with one proof.
- *Otherwise.* With (a), each sender pays: in the prototype one 2x row (310 KiB) took 0.667 s and produced a 277 KB proof, so for a single blob the proof is larger than the data. The LeanDA authors make the same point about per-row proving: it pays only if the row proof is below about 278 KiB (2x rows) or 588 KiB (4x rows).
- *Status.* Under debate (draft EIP-8479).

**336. Keep 128 columns and depth-7 paths (proof size against sampling design)** ([Chapter 40](40-pq-data-availability.md))

- *Question.* When KZG goes, should the cell geometry change with it? Decided in the EIP-8479 draft (October 2026), against the background of PeerDAS plans for smaller samples.
- *Choice.* (a). The draft does "not change column custody assignments, sampling, subnet allocation, or recovery thresholds", so the post-quantum change touches only the cryptography and the containers, not the custody and subnet machinery that took years to tune.
- *Otherwise.* With (b) at 256 columns and 1,024-byte cells, each path would be 256 bytes, 25 % of its cell, and every subnet, custody and ENR parameter would change in the same fork as the cryptography. With (c) at 64 columns and 4,096-byte cells, paths would be 192 bytes (under 5 % of a cell), but each sample would cover 1/64 instead of 1/128 of the data, and a node sampling 8 columns would download twice as much.
- *Status.* Specified (draft EIP-8479). The interaction with smaller-cell and 2D plans is open.

**337. Omit paths when the receiver can reconstruct** ([Chapter 40](40-pq-data-availability.md))

- *Question.* In a `Cells` response, must every cell carry its path? Decided in the EIP-8479 draft (October 2026) for the execution-layer pool only.
- *Choice.* (b). With 64 cells the receiver can rebuild the blob, and one root comparison then authenticates every cell at once.
- *Otherwise.* With (a), a provider in the sparse blobpool, which fetches all 128 cells, would download 128 × 224 = 28,672 bytes of paths per blob, 10.9 % of the 262,144 bytes of cells. In its favour, (a) lets a node reject a bad cell after eight hashes instead of after decoding a whole blob, which matters if Mallory sends many large, wrong responses.
- *Status.* Specified (draft EIP-8479).

**338. When to replace KZG** ([Chapter 40](40-pq-data-availability.md))

- *Question.* In which fork should post-quantum data availability replace KZG? Discussed since autumn 2026 (strawmap, pqai27 proposal, EIP-8479 draft, plan of the EF's post-quantum team).
- *Choice.* No call has decided it, but the work follows (c). The replacement depends on EIP-8288 and leanVM, and calldata is a safe, if expensive, fallback.
- *Otherwise.* (a) would need a proof path without EIP-8288: each blob's proof in the block or in the sidecars, about 277-421 KB per proof in the prototype, or a builder proving on the critical path: about 3 s per 21 blobs in the prototype, about 0.69 s per 32 blobs in leanVM's own circuit (23 December 2026). (b) would end the exposure of blobs together with that of the votes, but Izar would wait for the proving stack.
- *Status.* Proposed; no fork includes EIP-8479 on 23 December 2026.


### Chapter 41. Migration: changing the engine in flight

**339. One large fork or a staged migration** ([Chapter 41](41-migration.md))

- *Question.* Should Ethereum move to post-quantum cryptography in one hard fork that changes every layer, or in a sequence of steps, each with its own fork or none? Argued since 2024 (the lean consensus programme); answered in practice in November and December 2026.
- *Choice.* (b). Potuz, in "My Thoughts on the PQ Roadmap" (9 November 2026), breaks the validator part into three steps: "We deploy a contract on L1 where validators can commit to their future PQ keys", then "We fork once, and starting at the fork the EL informs the CL of the keys committed by validators", then "We fork again and disable every non-PQ validator".
- *Otherwise.* With (a), every piece would wait for the slowest one. In December 2026 the slowest are post-quantum blobs (a draft EIP, no client code) and an audited proof system.
- *Status.* Staged: hybrid TLS deployed without a fork; registry (EIP-8483) and frames (EIP-8141) Scheduled for Hegotá; the signature switch Scheduled for Izar (22 December 2026), with a specification on the consensus-specs `master` branch. Neither fork has a date.

**340. Protect the transport first, even though it matters least** ([Chapter 41](41-migration.md))

- *Question.* In what order should the three exposed groups be protected: validators, user accounts, and the network's own channels and identities?
- *Choice.* All three at once, each on its own path, which the staged plan allows. The transport went first in time because it needed nothing: hybrid key exchange protects against recording *today* (Chapter 38), costs a few kilobytes and arrived through libraries.
- *Otherwise.* Strict ordering (a) would have held back hybrid key exchange, although nothing stood in its way, and every session recorded in the meantime would stay readable after Q-day. Strict ordering (c) would let accounts wait for the consensus switch, although frames do not depend on it.
- *Status.* Transport: hybrid TLS deployed where libraries support it; Noise and RLPx successors Proposed. Validators: registry Scheduled for Hegotá, switch Scheduled for Izar. Accounts: frames, the leanSPHINCS verifier and the ways to retire an ECDSA key Scheduled for Hegotá (Section 41.6). On 17 December 2026 Justin Drake suggested on ACDE #251 to put the consensus layer before the execution layer. Potuz answered that this changes nothing in the order of the forks, because one fork must first collect the keys (Section 25.9.3).

**341. How the registry authenticates and what it stores** ([Chapter 41](41-migration.md))

- *Question.* Who may register a validator's post-quantum key, what proves it, and what does the chain store? Discussed in the registry post (June 2026), decided for EIP-8483 at the breakout call of 17 November 2026, and preferred to the competing draft EIP-8450 at the breakout call of 4 December 2026 (a remark by Justin Traglia, not a formal decision).
- *Choice.* (b), (e) and (f), with the proof checked on the execution layer. The call records the arguments for (b): operators with keys in trusted execution environments "with no ability to extract them", the precedent that "all credential rotations ... have used withdrawal credentials", and the wish of client teams not to add signing paths.
- *Otherwise.* With (a), a validator whose operator lost the BLS key could never register, although its owner can still withdraw; with (b), that validator can register. With (a), registration would not depend on the security of an execution-layer account; with (b), a withdrawal address that is an ECDSA account is as weak as every other ECDSA account once a quantum computer exists (Section 41.8.1).
- *Status.* Scheduled for Hegotá: EIP-8483 is a Draft and part of the Heze specification. EIP-8450 remains a Draft that the breakout of 4 December passed over.

**342. No registration fee** ([Chapter 41](41-migration.md))

- *Question.* What should a registration cost, so that nobody can fill the queue cheaply? Discussed on the breakout calls of December 2026, decided on ACDC #194 (22 December).
- *Choice.* (a). A fee is a tax on people who must act anyway: 393 ETH for the whole validator set with (b), 2,360 ETH with (c).
- *Otherwise.* With (b) or (c), small attackers would be stopped. Against a budget of 10,000 ETH a validator needs 13.5 days of lead time without the fee and 18 hours with 0.0005 ETH.
- *Status.* Decided on 22 December 2026 ("Yep, let's do it.", Justin Traglia, 00:23:32). The EIP has had no fee since 26 December.

**343. Register one key and allow overwrites, or register keys for several hashes** ([Chapter 41](41-migration.md))

- *Question.* How should the registry survive a change of the hash function inside the signature, which happened three times in 2026?
- *Choice.* (a). The call of 17 November wanted to "keep it simple".
- *Otherwise.* With (c), a break of one hash would cost nothing at the switch: the fork would use the second key. The price is two or three times more key generation and storage for every validator, and the guarantee holds only for the hashes chosen in advance; Keccak-256, the hash finally chosen, was not on the registry post's list.
- *Status.* (a) Scheduled for Hegotá in EIP-8483 and Heze. (b) and (c) Proposed in ethresear.ch 25040, not adopted.

**344. A proof of possession at any leaf** ([Chapter 41](41-migration.md))

- *Question.* At which leaf of the key should the proof of possession be signed? Decided on the breakout call of 11 December 2026.
- *Choice.* (b). The EIP says that a fixed leaf "would couple it to how the migration fork assigns leaves, such as mapping leaves to slots or letting keys start at a non-zero leaf".
- *Otherwise.* With (a), every client would know without a record that leaf 0 is spent. But a second proof with other content would be impossible without breaking the key.
- *Status.* Scheduled with EIP-8483. The file format for the record is a Draft (EIP-8559).

**345. Exit unregistered validators at the fork, or keep them** ([Chapter 41](41-migration.md))

- *Question.* What happens at the switch to a validator that has no post-quantum key? Debated at the breakout call of 17 November 2026.
- *Choice.* (a). The draft "originally suggested requiring 2/3 of validators to have registered", and participants argued that such coupling "could let laggards delay the transition"; one noted that "at beacon chain launch, only a minimum stake threshold was required, not a fraction of all capital" (the genesis rule was `MIN_GENESIS_ACTIVE_VALIDATOR_COUNT = 16,384`).
- *Otherwise.* With (b), silent validators would stay in the denominator of every quorum. If more than one third of the stake failed to register, the chain would stop finalising until the inactivity leak of Chapter 15 had drained them, and the network would carry the traffic of a non-finalising chain, with growing state and longer sync, for that whole time.
- *Status.* (a) Scheduled for Izar (EIP-8530, `specs/izar/fork.md`). (c) and (d) are not part of the specification.

**346. Close the registry with a small fork before Izar** ([Chapter 41](41-migration.md))

- *Question.* How do all branches of the chain agree on the keys at Izar, although owners may correct a registration at any time? Decided on ACDC #194, 22 December 2026.
- *Choice.* (a). Francesco D'Amato preferred it slightly "because it doesn't do anything to Hegota".
- *Otherwise.* With (b) there would be one date less. Ben Edgington named the danger of (a): "the main hazard is about communications" (01:11:22).
- *Status.* Agreed on the call; no specification and no name yet.

**347. An atomic switch, not dual signatures** ([Chapter 41](41-migration.md))

- *Question.* Should validators move from BLS to leanXMSS at one epoch, or sign with both schemes during a transition period?
- *Choice.* (a). No source argues for (b).
- *Otherwise.* With (b), the overlap would be a soft test: the chain could measure post-quantum votes on mainnet while BLS still decides. A cheaper way to get the same evidence is a large devnet.
- *Status.* (a) Scheduled for Izar. (b) Not proposed. (c) Idea (Discord, June 2026).

**348. Change the beacon chain in place, or start a second chain and merge** ([Chapter 41](41-migration.md))

- *Question.* Should the post-quantum consensus run first as a separate network that later takes over, as the beacon chain did before the Merge, or should the existing chain change at a fork?
- *Choice.* (b). The urgency argument of Chapter 25 favours the smallest change, and an in-place fork keeps validator indices, balances, withdrawal addresses and the execution layer untouched.
- *Otherwise.* With (a), the new chain could be run and attacked on real stake for months before it carried any value, as the beacon chain was; this is a strong advantage, and the Merge showed it works. But the validators of a parallel chain must deposit new stake or move stake across a bridge that is itself authenticated by the old cryptography, and the network must carry two consensus protocols, two sets of gossip topics and two ...
- *Status.* (a) Abandoned as the mainnet path in 2026 (lean consensus stays a research testbed, specification frozen since 2026-09-02; its repository, leanSpec, was archived on 29 November 2026 in favour of EthLib). (b) Scheduled: Hegotá and Izar.

**349. How an account retires its ECDSA key in Hegotá** ([Chapter 41](41-migration.md))

- *Question.* Which mechanism lets an existing account (an EOA) switch its authority from ECDSA to a post-quantum key? Open at ACDE #250 (3 December 2026), decided on ACDE #251 (17 December).
- *Choice.* (b), (c) and (d). Together they cover accounts without code, accounts with a wallet contract, and the old key inside contracts.
- *Otherwise.* (a) would have made code reuse cheap for everybody: 95.5 % of the contracts created in one year are exact copies (Pérez). But a peer that serves state would have to serve copied code too, so snap sync would change as well.
- *Status.* EIP-8141, EIP-7851 and EIP-8151 Scheduled for Hegotá; the update of the fork's list (EIPs pull request #12989) is open. EIP-8298 declined for Hegotá.

**350. One path for normal and emergency, or two** ([Chapter 41](41-migration.md))

- *Question.* Should Ethereum prepare a special emergency fork for an early quantum computer, and a separate, slower, better design for the planned migration?
- *Choice.* (b), argued by Potuz ("There were some discussions about having an emergency path and a normal path. I believe this was misguided").
- *Otherwise.* With (a), the emergency fork would be a specification that no client runs and no network has tested; it would be least ready exactly when it is needed, and two designs would compete for the same developers. With (c) for validators, a quantum computer would find every BLS key exposed and the registry empty, and authentication of new keys would then need proofs of seed knowledge for 786,795 validators at once.
- *Status.* (b) Scheduled: Hegotá, then Izar with PQ Orbit. EIP-8560 Scheduled for 7 January 2027. EIP-8425 Specified (Draft), in no fork.


## Part VII - Deep dives


### Chapter 45. The hash functions in full: SHA-2, Keccak and SHA-3

**351. SHA-2 keeps the Merkle-Damgård chain and the Davies-Meyer compression function** ([Chapter 45](45-hash-functions-in-full.md))

- *Question.* How should the successor of SHA-1, standardised in FIPS 180-2 (1 August 2002), process a long message?
- *Choice.* Option (a), with a larger state, more rounds and a stronger message schedule than SHA-1. The designers at the National Security Agency (NSA) did not publish a design rationale; we found none in FIPS 180-2, FIPS 180-4 or RFC 6234.
- *Otherwise.* With a wide pipe, length extension and the generic long-message attacks would not exist, at the cost of more state per call. With a new structure, SHA-2 would have lost what we read as its main advantage: the cryptanalysts' long experience with the MD4 line (our reading; no source states it).
- *Status.* Mainnet: SHA-256 is the consensus layer's hash since the beacon chain's genesis (1 December 2020) and an execution-layer precompile at address 0x02 (Section 45.15).

**352. A sponge, and Keccak, for SHA-3** ([Chapter 45](45-hash-functions-in-full.md))

- *Question.* NIST opened a public competition for a new hash function, SHA-3, in November 2007, and chose the winner in October 2012. What should the new standard be built on?
- *Choice.* Keccak. NIST's third-round report (NIST IR 7896, November 2012) explains the choice: the decision "was based on a number of considerations, particularly security, performance, and the desire for SHA-3 to complement the existing SHA-2 algorithms".
- *Otherwise.* With BLAKE or Skein, SHA-3 would have been an ARX design like SHA-2, faster in software on general processors, but exposed to the same families of attack if a breakthrough against ARX came. NIST's argument was diversity.
- *Status.* Standardised in FIPS 202 (August 2015). Keccak-256 with the original padding has been on Ethereum's mainnet since the launch in July 2015 (Section 45.15.1).

**353. 24 rounds for Keccak-f[1600]** ([Chapter 45](45-hash-functions-in-full.md))

- *Question.* How many rounds should Keccak-f[1600] have? Decided in the submission of 2008 and changed in 2009, during the competition.
- *Choice.* 24, raised from 18 in September 2009. The Keccak team: "In September 2009 we have increased the number of rounds from 18 to 24 in KECCAK-f[1600].
- *Otherwise.* With 18 rounds, each call would do 25 % less work (18 / 24 = 0.75; our arithmetic). The best published collision attacks of Section 45.13.3 reach 5 rounds in practice and 6 rounds in theory, so 18 rounds would still leave 12 rounds of margin, and the 16-round distinguisher that triggered the change does not threaten the hash.
- *Status.* Standardised in FIPS 202 (2015). Keccak-256 on Ethereum uses the full 24 rounds.

**354. A domain suffix in SHA-3, and none in Keccak-256** ([Chapter 45](45-hash-functions-in-full.md))

- *Question.* Should the standardised Keccak instances append instance-specific bits to the message? Decided between 2013 and the draft FIPS 202 of May 2014.
- *Choice.* (b). FIPS 202 says: "The suffix supports domain separation; i.e., it distinguishes the inputs to KECCAK[c] arising from the SHA-3 hash functions from the inputs arising from the SHA-3 XOFs ... as well as other domains that may be defined in the future." The Keccak team gave two purposes: domain separation between instances "even if they share the same capacity", and "to accomodate tree hashing in the future".
- *Otherwise.* Without suffixes, SHA3-256 and SHAKE256 would be the same function for the first 256 bits of output: both use c = 512 and the rate 136 bytes. SHAKE256(M, 256) would equal SHA3-256(M), and a protocol that used one as a hash and the other as a key stream could leak one through the other.
- *Status.* Standardised in FIPS 202 (August 2015) and continued in SP 800-185 (`00` for cSHAKE) and RFC 9861 (a domain byte D for TurboSHAKE).

**355. The capacity of SHA3-224 to SHA3-512** ([Chapter 45](45-hash-functions-in-full.md))

- *Question.* Which capacity c should each fixed-length SHA-3 function have? Debated between February and November 2013.
- *Choice.* First (b): it was, in the Keccak team's words, "the result of discussions between the NIST hash team and us, when we visited them in February", and John Kelsey of NIST presented it at CT-RSA, Eurocrypt and CHES 2013. The Keccak team's argument for it: c = 2d had been set only to meet the competition's preimage requirement and "is also a waste of resources", and "claiming or relying on security strength levels above ...
- *Otherwise.* With (b), SHA3-256 would have c = 256 and a rate of 168 bytes instead of 136: about 19 % fewer permutations per byte (136 / 168 = 0.81), and its preimage resistance would be 128 bits instead of 256. With c = 1,024 for SHA3-512 as chosen, SHA3-512 processes only 72 bytes per permutation; option (c) would have given it 136.
- *Status.* FIPS 202 (August 2015): c = 2d for SHA3-224 to SHA3-512; c = 256 and 512 for SHAKE128 and SHAKE256.

**356. Keccak-256, in the version submitted to the SHA-3 competition, as the execution layer's hash** ([Chapter 45](45-hash-functions-in-full.md))

- *Question.* Which hash function should Ethereum use for addresses, tries, transactions and the EVM? Decided before the launch on 30 July 2015.
- *Choice.* (b). The Yellow Paper states the choice: "the Keccak-256 hash function (as per version 3 of the winning entry to the SHA-3 contest by Bertoni et al. [2011], rather than the final SHA-3 specification), is denoted KEC". **The reason was not found** in the sources we read: neither why Keccak rather than SHA-256, nor why the submitted version rather than the draft standard.
- *Otherwise.* With (c), Ethereum's hashes would agree with every standard SHA3-256 library, and the confusion of Section 45.12.4 would not exist. With (a), the execution and consensus layers would share one function since 2019, but naive secret-prefix MACs would be open to length extension, and a 64-byte Merkle node would cost two compressions instead of one permutation (Section 45.14.1).
- *Status.* Mainnet since 30 July 2015, unchanged. In 2026 the post-quantum work moved towards Keccak, not away from it (Section 45.16).

**357. SHA-256 as the consensus layer's hash** ([Chapter 45](45-hash-functions-in-full.md))

- *Question.* Which hash function should the beacon chain use for SSZ Merkle roots, shuffling and proofs? Decided between December 2018 and March 2019, before the beacon chain's genesis on 1 December 2020.
- *Choice.* (c). Issue 612 gave two reasons for it. **Interoperability**: "SHA256 is the de facto blockchain standard", adopted by Bitcoin, Filecoin, Cosmos and others. **Speed**: "SHA256 is ~50% faster than Keccak256", with "hardware support for SHA256 ... improving".
- *Otherwise.* With (b), Ethereum would have one hash function on both layers. Each SSZ Merkle node of 64 bytes would cost one Keccak permutation instead of two SHA-256 compressions, but on processors with SHA-256 instructions each of those compressions is cheaper (Table 45.14).
- *Status.* Mainnet since the beacon chain's genesis on 1 December 2020; called `sha256` in the specification since August 2026. The planned migration to a "STARK-friendly hash" took another path: Section 45.16.


### Chapter 46. discv5 in full, and topic discovery

**358. The masking key is the recipient's node ID** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* Under which key should the header be masked? The header must be readable by the recipient before it knows who sent the packet, because `src-id` is in the header. Settled with the v5.1 format (proposed May 2020, merged 2020-10-07); Chapter 8 treats the choice of a masked format as such.
- *Choice.* (c). The key must be known to the recipient before any session exists, which rules out (d) for the first packet and for WHOAREYOU.
- *Otherwise.* With (a), every packet carries `discv5 00 01` at byte 16, and a single pattern blocks discovery for every Ethereum node. With (b), the same pattern is one AES call away: a vendor adds the published key to its product once.
- *Status.* Mainnet since v5.1 (2020). The v5.2 draft (Section 46.10) keeps the masking.

**359. A challenge first, keys second** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* Should the first packet of a contact already carry the key agreement and the signature, or should the recipient first send a fresh challenge? Settled with the v5 handshake (2019-2020).
- *Choice.* (c). The rationale lists the goals: no replay of the handshake (1.2.1), replay protection "independent of the clock" (1.1.7), and no amplification (1.2.7).
- *Otherwise.* With (a), the first packet saves one round trip (about 100 ms on a typical path). But replay protection then needs timestamps, the same thing whose clock problems discv4 users complained about.
- *Status.* Mainnet since 2020. The v5.2 draft keeps it and adds hole punching on top (Section 46.10).

**360. FINDNODE by distance** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* Should a lookup request name a target ID or a set of distances? Chapter 8 (Section 8.9.2) gives the debate of March 2020 (devp2p issue #141) in full; here we add what the choice means for an implementer.
- *Choice.* (c). The requester can check every returned record: its log distance from the responder must be one of the requested values. go-ethereum's `verifyResponseNode` drops records that fail this test.
- *Otherwise.* With (a), a malicious responder can return invented IDs close to the target and end a lookup early with a chosen result; nothing in the answer can be checked against the request. With (b), a lookup near the target asks mostly empty buckets and needs more round trips.
- *Status.* Mainnet since v5.1 (2020).

**361. Why topics are not stored at the closest nodes** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* Where should the advertisements for a topic live? Open since the first designs; the answer of the merged text dates from June 2026.
- *Choice.* (d). The rationale: (a) "concentrates load and trust near the topic identifier"; advertisers in (d) "maintain placements across buckets of a topic-centred table", and discoverers start far from the topic and move closer, which "keeps discovery distributed while still ensuring that advertiser and discoverer walks converge toward the topic identifier when more search effort is needed".
- *Otherwise.* With (a), an attacker who generates 16 IDs closer to a topic ID than any honest node owns that topic. By the arithmetic of Chapter 4 (Section 4.9.1), 16 IDs at depth 16 cost about 2.1 million hashes, about one minute on a laptop.
- *Status.* Specified (June 2026); not deployed.

**362. Answer every registration request, with a late grace (PR #338)** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* What should a registrar do with a retry that arrives outside the ticket's window, or with a ticket it cannot use? Proposed on 13 December 2026 in PR #338.
- *Choice.* (b). "An advertiser cannot tell a silent registrar from a dead one": a dropped request ends as a timeout, the registrar goes into the failed set for `E` and takes a liveness failure, "and the advertiser loses a working registrar" (PR #338 rationale).
- *Otherwise.* With (a), a registrar that is merely strict about timing looks dead to the advertisers it serves, and ordinary delays of a few seconds destroy earned waiting time. The costs of (b): the registrar must remember credited tickets (up to 16,384 for 15 s) so that a late grace cannot be used twice, and an early ticket must be returned unchanged so that it does not become a second valid ticket.
- *Status.* Proposed (open PR #338).

**363. Waiting time and tickets for admission** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* How should a registrar with a bounded cache decide which ads to admit, when an attacker can send unlimited registrations? Settled in DISC-NG (2024) and the merged text (June 2026).
- *Choice.* (d). The rationale: "If registrars used only policies such as least-recently-used replacement, an attacker could repeatedly send new advertisements to evict honest ones.
- *Otherwise.* With (a), arrival order decides, so the attacker's share of the cache follows its share of the requests. The merged parameter study's closest baseline, admission by occupancy alone, left an attacker with four times the honest request rate about 80 % of the cache.
- *Status.* Specified (June 2026); PR #338 keeps the mechanism and changes the formula's constants (proposal).

**364. IP similarity as a score, not a limit** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* How should a registrar stop one operator with many node IDs on a few addresses from filling its cache? Settled in DISC-NG; the merged text and PR #338 keep the idea.
- *Choice.* (c). The rationale: "This approach is more flexible than a fixed rule such as 'only one node per prefix'.
- *Otherwise.* With (a), the merged parameter study measured the effect: without the IP score an attacker from one /24 held 82 % of the cache, against 36 % with it (Section 46.22.2). With (b), honest advertisers who share a cloud provider's /24 compete for one slot, while an attacker with 100 /24 networks gets 100 slots.
- *Status.* Specified (June 2026), with the exact score left open; PR #338 defines it (proposal).

**365. A 15-minute lifetime and a 1,000-ad cache** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* How long should an ad live, and how many may a registrar hold? DISC-NG (2024) used `E` = 15 min and `C` = 1,000; the merged text (June 2026) and PR #338 keep both.
- *Choice.* 15 minutes and 1,000. PR #338's rationale: a 5-minute lifetime "would save under 0.3 percentage points" of stale ad time and "about triple renewal traffic"; it also admits that "30 minutes also stays under 1 % across all nodes, at about half the renewal traffic", and calls 15 minutes "not an optimum".
- *Otherwise.* With `E` = 60 minutes, renewal traffic falls to a quarter and stale ad time rises to about 1 %. With `E` = 5 minutes, renewal triples for almost no gain in freshness.
- *Status.* Specified (June 2026); the same values in PR #338 (proposal).

**366. An adaptive search instead of a fixed walk (PR #338)** ([Chapter 46](46-discv5-and-topic-discovery.md))

- *Question.* How should a discoverer choose which distance from `s` to query next? Proposed on 13 December 2026 in PR #338; not reviewed.
- *Choice.* (c), argued with simulations. In a 30,000-node simulation of one large service, floors of 2 and 4 "took 1,330 s and 1,297 s to find 90 % of the service's providers", floors of 8 and 12 took 377 s and 352 s, "against 401 s with no floor, with half of its queries"; with a floor of 8 "the busiest registrar received about 2,000 queries, against about 150,000 with no floor".
- *Otherwise.* With (a), a popular service is found fast, but a rare service costs 5 queries in every bucket on the way in. With (b), the registrars near `s` carry all lookups and are the attacker's first target.
- *Status.* Proposed (open PR #338, 13 December 2026). The open go-ethereum pull request #36426 and the datahop forks implement the PR.


The catalogue lists 366 decisions.

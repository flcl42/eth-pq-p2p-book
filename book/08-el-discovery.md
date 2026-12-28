# Chapter 8. Discovery on the execution layer: discv4, ENR, DNS, discv5

> **In one paragraph.** An execution client needs a few dozen peers that are alive, reachable, on the same chain
> and honest, and it must find them with no server to ask. This chapter shows how the execution layer does it in
> December 2026: the static secp256k1 node identity, the old discovery protocol discv4 with its signed UDP packets
> and endpoint proof, the Ethereum Node Record (ENR) with its fork identifier, signed node lists in DNS, and the
> newer discv5 with its WHOAREYOU handshake, distance-based queries and a topic system that was specified three
> times. We follow one discv4 exchange and one discv5 handshake packet by packet. Chapter 4 gave the theory; Chapter 9
> takes over once a peer has been found; Chapter 18 shows how the consensus layer uses the same discv5.

**You need:** Chapter 2 (hash functions, ECDSA, ECDH, key derivation), Chapter 3 (RLP), Chapter 4 (Kademlia, Sybil
and eclipse attacks, bootstrapping).  **You will meet again:** Chapter 9 (RLPx uses the key learned here), Chapter 10
(the fork ID in the `eth` handshake), Chapter 18 (discv5 and ENR fields on the consensus layer), Chapter 24 (attacks
and crawls), Chapter 38 (node identity after elliptic curves).

## 8.1 The problem: from nothing to fifty useful peers

The home node in Lisbon starts its execution client. The client wants about 50 peers (geth's default, Chapter 4). It
will open about a third of these connections itself and accept the rest from others: geth computes its outbound
limit as `MaxPeers / defaultDialRatio` with `defaultDialRatio = 3`, so 50 / 3 = 16 dialled peers and 34 inbound
slots. Each of the 16 dials needs four things that the node does not have:

1. **An address and a key.** To open an RLPx connection (Chapter 9) the dialler must know the peer's IP address, TCP
   port and public key *before* it connects, because the first handshake message is encrypted to that key.
2. **Evidence that the peer is alive and reachable.** About a quarter of the entries in a stale table can be offline
   (Chapter 4 simulated what that costs). A dial to a dead address wastes seconds.
3. **Evidence that the peer is useful.** Mainnet, Sepolia, Hoodi, Ethereum Classic and private networks all use the
   same discovery protocols. A peer on another chain, or one that missed the last fork, is useless. Before 2019 a
   node could only find this out after a TCP connection, an RLPx handshake and an `eth` `Status` exchange.
4. **Some protection against lies.** Node identities are free (Chapter 4). Anybody can run thousands of them and
   answer queries with false addresses.

The execution layer's peer-to-peer suite, **devp2p**, solves these four problems with four parts. Hard-coded
**bootnodes** and signed **DNS node lists** give the first contacts. A Kademlia-style **discovery protocol** over UDP
- first discv4, now also discv5 - finds more nodes and checks that they are alive. The **Ethereum Node Record** says
what a node is: its key, its endpoints, and which chain it follows. Table 8.1 shows where each part stands.

Table 8.1 - The execution-layer discovery stack in December 2026

| Part | Specification | Crypto | Status (December 2026) |
|---|---|---|---|
| Node identity | `transport/rlpx.md` "Node Identity" | static secp256k1 key | Mainnet since 2015 |
| discv4 | `discovery/discv4/discv4.md`, EIP-8, EIP-868 | ECDSA signature on every packet | Mainnet since 2015; on by default in most clients, off in Erigon and Nimbus |
| ENR | EIP-778, `discovery/enr.md` | ECDSA "v4" scheme | Mainnet since 2019 (discv4 EIP-868 in October 2019) |
| Fork ID `eth` entry | EIP-2124, EIP-6122 | CRC32, no security role | Mainnet since 2019 |
| DNS node lists | EIP-1459, `discovery/dnsdisc.md` | ECDSA on the tree root | Mainnet (geth first, 2019-2020); EIP status Stagnant |
| discv5 v5.1 | `discovery/discv5/discv5-wire.md`, `-theory.md` | ECDH + HKDF + AES-GCM | Mainnet on the consensus layer since 2020; on by default in all major execution clients (Besu since version 26.10.0) |
| TopDisc topic discovery | `discv5-theory.md`, merged 2026-06-15 | as discv5 | Specified; not deployed |

All file names refer to the `ethereum/network-specs` repository. This is the former `ethereum/devp2p` under a new
name, with its files moved into folders, so old links to single files no longer work. Everything in this chapter that
is not marked otherwise is taken from these specifications as they were on 23 December 2026 (commit `42ceb27`).

## 8.2 Node identity and the enode URL

Every devp2p node has one long-lived key. The RLPx specification says: "Each node is expected to maintain a static
secp256k1 private key which is saved and restored between sessions. It is recommended that the private key can only
be reset manually." The same key signs discv4 packets, signs the node's ENR, authenticates the discv5 handshake and
the RLPx handshake. Chapter 2 explains why Ethereum re-used the account curve for this.

The key gives the node its **node ID**, and this is a frequent source of confusion, because the ID has three forms:

- In discv4 packets and in the RLPx `Hello` message, the node ID is the **64-byte uncompressed public key** `x || y`
  (without the `0x04` prefix byte). The discv4 `FindNode.target` "is a 64-byte secp256k1 public key".
- discv4 computes Kademlia distances on hashes of that key: `distance(n₁, n₂) = keccak256(n₁) XOR keccak256(n₂)`.
- discv5 and the ENR "v4" identity scheme define the node ID as the **32-byte** value `keccak256(x || y)`, and the
  distance is plain `n₁ XOR n₂`. The ENR itself stores the **33-byte compressed** key under the key name `secp256k1`.

So one key appears on the wire as 64 bytes (discv4, RLPx), 33 bytes (ENR) and 32 bytes (discv5 node ID). The 32-byte
hash is the same number in both protocols, so a discv4 table and a discv5 table place a node at the same position.
Why hash at all? Because Kademlia needs node positions that are uniformly distributed, and public keys are not
(Chapter 4, Section 4.4.1).

The oldest text form of a node address is the **enode URL**:

```text
enode://<128 hex chars = 64-byte key>@<ip>:<tcp-port>?discport=<udp-port>
```

The `discport` part appears only if the UDP port differs from the TCP port. An enode URL carries no signature, no
sequence number and no metadata. Anybody can write an enode URL with any key and any address, and a reader cannot
tell an old one from a new one. Section 8.4 shows the record that replaced it. In July 2026 an execution-layer
developer called the enode format "equally obsolete as discv4"; it survives mainly in configuration files and
bootnode lists.

> **Common mistake.** "The node ID is the hash of the key, so discv4 sends hashes." It does not. discv4 packets and
> `Neighbors` entries carry the full 64-byte key, and the hash is computed locally for distances. Code that compares
> a discv4 `node-id` field with a discv5 node ID without hashing it first will never find a match.

## 8.3 discv4: signed packets over UDP

### 8.3.1 Why UDP

A node does not need much from a discovery peer: a few small questions ("who do you know near this ID?") and a few
small answers. But it needs them from many peers. A lookup asks about 18 to 21 nodes (Chapter 4), the table must be
revalidated, and a fresh node runs several lookups in its first minute.

The naive design runs this over TCP, the transport that RLPx already uses. Each question would then cost a TCP
handshake (one round trip) before the first byte, plus connection state on both sides. The discv5 rationale states
the dilemma: a TCP version "would either need permanent connection to hundreds of nodes, in which case the
application would be short on file descriptors, or establish many short-lived TCP connections per second". For the
home node at 100 ms from Frankfurt, a TCP lookup of 7 rounds would cost at least 7 extra round trips, about 0.7 s.

> **Design decision: UDP for discovery**
>
> - **The question.** Which transport should carry discovery messages? Decided for discv4 in 2014-2015 and confirmed
>   for discv5 (2017-2020).
> - **The options.** (a) TCP, like RLPx. (b) UDP with a single mandatory wire format. (c) Any transport the node
>   offers, as in the libp2p Kademlia DHT used by IPFS.
> - **The choice and the reason.** (b). The discv5 rationale (Felix Lange) gives four reasons. NAT: "No explicit
>   hole-punching is required if the NAT setup is capable of full-cone translation, i.e. a single packet sent to any
>   other node establishes a port mapping". One wire protocol for everyone "avoids communication failures due to
>   incompatible transports". Latency: a request costs one round trip and no connection state. Robustness: because
>   packets may be lost, the protocol "must be designed to function even under bad connectivity", and a busy node may
>   drop packets on purpose.
> - **If we had chosen differently.** With (a), each node would hold hundreds of idle TCP connections or open many per
>   second; a 7-round lookup would add about 0.7 s of handshakes at 100 ms round-trip time. With (c), two nodes
>   with no common transport could not talk, and the network would split into islands. The price of (b) is real:
>   UDP has no built-in source verification, so every reply can be aimed at a spoofed address. Sections 8.3.3 and
>   8.8 show the two repairs. UDP also limits packets to 1,280 bytes, and this limit shapes the record size (8.4) and
>   blocks post-quantum keys (8.12).
> - **Status.** Mainnet since 2015 (discv4) and 2020 (discv5).

Both protocols cap a packet at **1,280 bytes**. This is also the minimum MTU that IPv6
guarantees. But the cap counts the UDP payload only: with the IPv6 and UDP headers (48 bytes) a full packet has 1,328
bytes, so only packets of at most 1,232 bytes are sure to pass every IPv6 path without fragmentation.

### 8.3.2 The packet format

Every discv4 packet has a 98-byte header followed by an RLP list:

```text
packet        = packet-header || packet-data
packet-header = hash || signature || packet-type
hash          = keccak256(signature || packet-type || packet-data)  32 B
signature     = sign(packet-type || packet-data)        65 B (r || s || v)
packet-type   = one byte                                                1 byte
```

Two details matter. First, the signature is *recoverable*: from `r`, `s` and the recovery id `v` the receiver
computes the sender's public key. That key is the sender's node ID, so the packet needs no "from" field. Second, the
`hash` has no security role. The specification says it "exists to make the packet format recognizable when running
multiple protocols on the same UDP port. It serves no other purpose." Geth uses exactly this: when it runs discv4 and
discv5 on one port, a packet whose hash does not match is handed to the discv5 code.

Table 8.2 lists the six packet types. The sizes are computed for an IPv4 node with a 4-byte expiration time and an ENR
sequence number below 128 (the RLP rules are in Chapter 3).

Table 8.2 - discv4 packets (sizes in bytes, IPv4)

| Type | Name | `packet-data` | Packet size |
|---|---|---|---|
| 0x01 | Ping | `[version=4, from=[ip, udp, tcp], to=[ip, udp, 0], expiration, enr-seq]` | 128 |
| 0x02 | Pong | `[to, ping-hash, expiration, enr-seq]` | 150 |
| 0x03 | FindNode | `[target (64-byte key), expiration]` | 171 |
| 0x04 | Neighbors | `[nodes=[[ip, udp, tcp, node-id], ...], expiration]` | 109 + 79 per IPv4 node (4 or more nodes) |
| 0x05 | ENRRequest | `[expiration]` (EIP-868) | 104 |
| 0x06 | ENRResponse | `[request-hash, ENR]` (EIP-868) | 135 + record size (records up to 222 bytes) |

> **Example.** The Ping data is `[4, [ip, 30303, 30303], [ip, 30303, 0], expiration, enr-seq]`. Its parts cost 1 byte
> (version), 12 bytes (the `from` list: 5 for the address, 3 for each port, 1 list prefix), 10 bytes (the `to` list),
> 5 bytes (a 4-byte UNIX time with prefix) and 1 byte (a small sequence number): 29 bytes, plus 1 list prefix = 30
> bytes. With the 98-byte header the packet is 128 bytes. A Neighbors entry is a list of a 4-byte address, two ports
> and the 64-byte key: 5 + 3 + 3 + 66 = 77 bytes, plus a 2-byte list prefix = 79 bytes.

The `expiration` field is "an absolute UNIX time stamp"; a packet whose time lies in the past "may not be processed".
It is the only replay protection of discv4. Geth sets it 20 s ahead and warns the user when its clock drifts by more
than 10 s from its peers. EIP-8 (Homestead, December 2015) told implementations to ignore extra list elements and a
different Ping version, which is how EIP-868 could later append `enr-seq` without breaking old clients. (The discv4
change log dates EIP-8 "December 2017"; the EIP itself was created on 2015-12-18. The later date looks wrong.)

Sixteen Neighbors entries do not fit into one packet: 16 × 79 = 1,264 bytes of entries plus header and list prefixes
give 1,373 bytes, above the 1,280-byte limit. At most 14 IPv4 entries (1,215 bytes) or 12 IPv6 entries (1,201 bytes)
fit. (Each packet costs 109 bytes besides its entries: the 98-byte header, two 3-byte list prefixes and the 5-byte
expiration.) Geth sizes its chunks for the worst case, IPv6 addresses, and sends at most `v4wire.MaxNeighbors` = 12
entries per packet. So a full answer of 16 nodes always takes two Neighbors packets, 12 + 4.

### 8.3.3 The endpoint proof

Here is the first attack that UDP invites. Mallory wants to flood a victim, Bob. She sends a FindNode packet to
thousands of discovery nodes, with Bob's IP address as the UDP source. Each node answers Bob with two Neighbors
packets. Each of Mallory's packets costs her 171 bytes and makes a node send 1,057 + 425 = 1,482 bytes to Bob (12 and
4 IPv4 entries). That is an **amplification factor** of 1,482 / 171 ≈ 8.7: for every megabit Mallory sends, Bob
receives almost nine. Discovery nodes become a free weapon.

The repair is the **endpoint proof**, also called **bonding**: a node answers queries only from a sender that has
proved it can receive packets at its claimed address. The specification: "The sender of a packet is considered
verified if it has sent a valid Pong response with matching ping hash within the last 12 hours." A Pong must echo the
32-byte `hash` of the Ping it answers, and only a node that really received the Ping knows that hash. Neighbors and
ENRResponse are sent only to verified senders. Geth keeps a bond for `bondExpiration = 24h`, not the 12 hours of the
specification.

> **Design decision: the endpoint proof (bonding)**
>
> - **The question.** How does a UDP discovery node avoid becoming an amplifier for spoofed requests? Settled in the
>   discv4 design (2015).
> - **The options.** (a) Answer everybody. (b) Answer only after a Ping/Pong round trip that proves the sender's
>   address, and remember the proof for some hours. (c) Make every answer smaller than its request.
> - **The choice and the reason.** (b). The geth source names the threat: a "malicious actor would send a findnode
>   request with the IP address and UDP port of the target as the source address", and the neighbors packet "is a
>   much bigger packet than findnode". A Ping/Pong pair costs 278 bytes once per 12 hours and stops this.
> - **If we had chosen differently.** With (a), every discv4 node would be an amplifier with a factor of about 8.7
>   (171 bytes in, 1,482 bytes out). With (c), a node could return only one or two neighbours per request and lookups
>   would need many more round trips. Bonding has its own cost: the proof is state on *both* sides, and either side
>   may forget it. The discv5 rationale calls it "unreliable because either side may forget about a previously
>   performed endpoint proof", and retries are "really slow and usually not done". discv5 replaced it with a
>   handshake whose first answer is always smaller than the request (Section 8.8): in effect, option (c) for the one
>   packet that matters.
> - **Status.** Mainnet since 2015 in discv4; replaced in discv5.

### 8.3.4 One discv4 exchange, packet by packet

The home node in Lisbon (A) has learned node B in Frankfurt from a bootnode. A wants B's 16 closest neighbours to some
target. Neither has talked to the other in the last 12 hours. The specification admits that the sender of FindNode
"can never be sure whether the recipient has seen a recent enough pong", and describes geth's way out: ping first,
wait for the reverse ping, answer it, then send FindNode.

```mermaid
sequenceDiagram
    participant A as Lisbon (A)
    participant B as Frankfurt (B)
    autonumber
    A->>B: Ping [4, from, to, exp, seq], 128 B
    Note right of B: recovers A's key
    B-->>A: Pong [to, ping-hash, exp, seq], 150 B
    Note left of A: A: proof for B
    B->>A: Ping (B has no proof for A), 128 B
    A-->>B: Pong (echoes B's ping hash), 150 B
    Note right of B: B: proof for A
    A->>B: FindNode [target, exp], 171 B
    Note right of B: checks the bond
    B-->>A: Neighbors [12 nodes, exp], 1,057 B
    B-->>A: Neighbors [4 nodes, exp], 425 B
    Note right of B: 16 closest to<br/>keccak256(target)
```

Time runs from top to bottom. A solid arrow is a request, a dashed arrow its answer, and the numbers on the arrows
are the steps below.

Step by step:

1. A sends Ping. B recovers A's 64-byte key from the signature, checks that `expiration` is in the future, and may add
   A to its table.
2. B answers Pong with `ping-hash` = the `hash` field of A's Ping, and its own `to` field telling A from which address
   the Ping arrived. A records "B proved its endpoint".
3. B has no recent Pong from A, so the specification says "a ping should be sent in addition to pong".
4. A answers. Now B holds an endpoint proof for A.
5. A sends FindNode with a 64-byte target key.
6. and 7. B hashes the target, picks the 16 entries closest to it, and sends them in two packets.

Seven packets, 2,209 bytes in total, and seven signature recoveries. The discv5 rationale measured about 170 µs per
recovery and "1.2ms on each side for the crypto alone" for this interaction. If the bond already exists, steps 1 to 4
disappear and the query costs 3 packets. If the bond exists on one side only, FindNode is silently ignored and A waits
for its 500 ms timeout (geth's `respTimeout`) before it knows something went wrong.

Note what B learned in step 1 without knowing anything about A in advance: A's full public key. Any node that knows
only an IP address and port can ping it and learn its node ID. The discv5 rationale lists this as a flaw (goal 1.1.2):
in discv4 "any node can provoke responses knowing IP alone".

### 8.3.5 The table and lookups in practice

Chapter 4 explained the k-buckets (`k = 16`), the keep-old-nodes eviction rule and the iterative lookup with `α = 3`.
The discv4 specification describes exactly that. Real clients add defences learned from the eclipse attacks of 2018
and 2019 (Chapter 4). Geth's current table code uses these constants; the bucket layout and the subnet limits date
from version 1.8.0 (February 2018):

- `alpha = 3`, `bucketSize = 16`, `maxReplacements = 10` (a replacement list per bucket);
- `nBuckets = hashBits / 15 = 17`: geth keeps separate buckets only for "the upper 1/15 of distances" (log-distances
  241 to 256), and all log-distances of 240 or less share one bucket, because "it's very unlikely we'll ever encounter
  a node that's closer";
- `bucketIPLimit, bucketSubnet = 2, 24` and `tableIPLimit, tableSubnet = 10, 24`: at most 2 nodes from one /24 subnet
  per bucket and 10 per table;
- `seedCount = 30`, `seedMaxAge = 5 days`: on restart, seed from up to 30 nodes of the database seen in the last 5 days;
- `respTimeout = 500ms`, `maxFindnodeFailures = 5`.

The `kademlia-sim` experiment of Chapter 4 showed that these limits cap how many attacker *entries* a table holds,
but not whether a lookup follows lying answers. That gap is the subject of Chapter 24.

### 8.3.6 What is wrong with discv4

By 2017 the list of problems was long. From the discv4 "Known Issues" and the discv5 rationale:

1. **Clock dependence.** "Since the protocol's launch in 2016 we have received countless reports about connectivity
   issues related to the user's clock being wrong." A node whose clock is 30 s fast drops every incoming packet as
   expired. A node whose clock is 30 s slow sends packets that every peer drops as expired.
2. **Unreliable endpoint proof** (Section 8.3.3).
3. **Identity on request.** Anyone who knows an IP address can learn the node ID.
4. **No metadata.** A Neighbors entry is the unsigned tuple `[ip, udp, tcp, node-id]`. It cannot say which chain a
   node follows or which capabilities it offers, and a relaying node can change the address without detection.
5. **Trust in the remote metric.** The answer to FindNode contains "the closest 16 nodes to target found in its local
   table", in the responder's own judgement. The requester cannot check that the responder did not choose them
   freely (Section 8.9.2).
6. **Plaintext.** A passive observer sees who asks whom about what.
7. **CPU cost.** One signature recovery per packet, 170 µs each.
8. **Free identities and a public metric**, the root of the eclipse attacks (Chapter 4).

EIP-868 (2018, deployed October 2019) repaired point 4 inside discv4. Points 1, 2, 3, 5, 6 and 7 needed a new
protocol. But both repairs start from the same object, the node record.

## 8.4 Ethereum Node Records

### 8.4.1 The problem: an address that nobody can fake and everybody can extend

A discv4 Neighbors entry is an address that Carol relays about Bob. Alice cannot check that Bob really published it,
cannot tell whether it is current, and learns nothing about Bob except his key and ports. Three properties are
missing: **authenticity** (only Bob can produce Bob's description), **freshness** (a newer description must win over an
older one), and **extensibility** (Bob must be able to add facts, such as his chain, without a protocol change).

The **Ethereum Node Record (ENR)**, specified by Felix Lange in EIP-778 (created 2017-11-23, Final), provides all
three. An ENR is a signed list of key/value pairs with a version number:

```text
content   = [seq, k, v, ...]
signature = sign(content)
record    = [signature, seq, k, v, ...]          (RLP, at most 300 bytes)
```

- `seq` is the **sequence number**, a 64-bit unsigned integer. The node increases it on every change and signs again;
  a higher `seq` replaces a lower one.
- The keys are sorted and unique. Any byte string may be a key, but ASCII names are preferred.
- The **identity scheme**, named by the mandatory key `id`, defines how the record is signed and how the node ID is
  derived. Only one scheme exists: `"v4"`. It signs `keccak256(content)` with secp256k1 and stores the 64-byte
  `r || s` (no recovery byte); a verifier checks it against the key in the `secp256k1` entry; the node ID is
  `keccak256(x || y)`.
- The text form is `enr:` followed by URL-safe base64 of the RLP bytes, without padding.

Table 8.3 lists the predefined keys.

Table 8.3 - Predefined ENR keys (`enr.md`)

| Key | Value | Size of value |
|---|---|---|
| `id` | identity scheme name, `"v4"` | 2 bytes |
| `secp256k1` | compressed public key | 33 bytes |
| `ip` / `ip6` | IPv4 / IPv6 address | 4 / 16 bytes |
| `tcp` / `udp` | TCP / UDP port, big-endian integer | up to 2 bytes |
| `tcp6` / `udp6` | IPv6-specific ports, used only if they differ | up to 2 bytes |

All keys except `id` are optional. A record without any address is valid if its signature is valid; discv5 relays
only records that contain an IP address and a UDP port.

### 8.4.2 A real record, field by field

The `wire-formats` experiment decodes the EIP-778 test record and the 18 mainnet consensus-layer bootnode records and
verifies every signature with a pure-Python secp256k1 implementation.

> **Try it.** `cd experiments/wire-formats && python enr.py` (or `python run_all.py`). The output below is copied from
> `results/enr.txt`.

```text
== EIP-778 example record (sources/_clones/EIPs/EIPS/eip-778.md)
  RLP size 134 B (limit 300 B, 166 B spare)   seq = 1
  signature: 7098ad865b00a582... (64 B)   valid: True
  id           6 B  "v4"
  ip           8 B  127.0.0.1
  secp256k1   44 B  03ca634cae0d49acb401d8a4c6b6fe8c55b70d115bf400769cc1400f3258cd3138 (compressed, 33 B)
  udp          7 B  30303
  node ID = keccak256(uncompressed pubkey) = a448f24c6d18e575453db13171562b71999873db5b286df957af199ec94617f7
```

Read the byte counts. Each pair costs its key and value with RLP prefixes: `id` is 3 bytes for `"id"` plus 3 bytes for
`"v4"`; `secp256k1` is 10 bytes for the name plus 34 for the key. The signature costs 66 bytes (64 plus a 2-byte prefix)
and `seq` 1 byte. The outer list prefix is 2 bytes (`f8 84`, a 132-byte payload). So 134 = 2 + 66 + 1 + 6 + 8 + 44 + 7.
The key and the signature alone take 110 of the 134 bytes. The node ID printed at the end matches the one in the
specification.

A real bootnode record from the same run:

```text
== Detail: Lighthouse team: 172.105.173.25 | linode-au-sydney
  RLP size 185 B (limit 300 B, 115 B spare)   seq = 2
  eth2        22 B  ENRForkID(fork_digest=b5303f2a, next_fork_version=01000000, next_fork_epoch=74240)
  id           6 B  "v4"
  ip           8 B  172.105.173.25
  ip6         21 B  2400:8907::f03c:92ff:fe6b:a13
  secp256k1   44 B  031c00f624a61ebf1f3d5b409c149162b2475c133907fd676ff625b8daa2caefd3 (compressed, 33 B)
  udp          7 B  9000
  udp6         8 B  9090
```

The 18 bootnode records are 134 to 185 bytes, 167 bytes on average, and all signatures verify. The `eth2` entry is
the consensus layer's version of a fork identifier (Chapter 18). This one still carries the phase0 digest
`b5303f2a`: bootnodes are rarely updated, so their chain fields can be years old.

> **Common mistake.** "A bootnode's record tells me the current fork." It does not. Bootnodes only serve discovery,
> and the experiment shows that their `eth2` fields still name phase0. Judge the chain from the records of ordinary
> nodes, and confirm it in the handshake (Chapter 10, Chapter 18).

### 8.4.3 The size limit

EIP-778: "The maximum encoded size of a node record is 300 bytes. Implementations should reject records larger than
this size." The reason given is that "records are relayed frequently and may be included in size-constrained
protocols such as DNS. A record containing a IPv4 address, when signed using the 'v4' scheme occupies roughly 120
bytes, leaving plenty of room for additional metadata."

An open pull request of 24 December 2026 (`ethereum/network-specs` #344) adds test vectors for such rules: one valid
record of exactly 300 bytes, and eight records that a client must reject. Among them are a record of 301 bytes, unsorted
keys, a key that appears twice, and a signature of 65 bytes instead of 64. The 300 bytes interact with the 1,280-byte
packet. A discv5 NODES answer carries up to 16 records; at 300 bytes each that is up to 16 × 300 = 4,800 bytes of
records, so the answer must be split into several packets (Section 8.9.3). The experiment's synthetic record of a Fulu
consensus node, with every current consensus field (`eth2`, `attnets`, `syncnets`, `cgc`, `nfd`, `quic`), is 234 bytes:
66 bytes of room left. Consensus-layer developers already shortened field names "because there is a max size limit of
300 bytes" (a PeerDAS developer, August 2024).

> **Design decision: the ENR as a signed, versioned, size-limited, extensible record**
>
> - **The question.** How should nodes describe themselves to each other? Decided in EIP-778 (2017) by Felix Lange.
> - **The options.** (a) Keep unsigned tuples and enode URLs. (b) A signed record with a fixed schema. (c) A signed
>   key/value record with a sequence number, a pluggable identity scheme and a hard size cap. (d) The same without a
>   cap.
> - **The choice and the reason.** (c). The signature means that "any node's information is either available in the
>   exact form it was published or not at all" (discv5 rationale). The sequence number lets the newest copy win, and
>   peers notice updates cheaply through `enr-seq` in Ping and Pong. New keys need no coordination: "Existing clients
>   will accept any key/value pairs regardless of whether they can interpret their content" (`enr.md`). New identity
>   schemes do need coordination, by EIP. The cap keeps records small enough for DNS and for several records per UDP
>   packet.
> - **If we had chosen differently.** With (a), every relayed address could be falsified, and chain filtering would
>   need a TCP connection per candidate (Section 8.4.4). With (b), each new field (the fork ID in 2019, subnet
>   bitfields in 2020, custody counts in 2025) would have needed a new record version. With (d), a NODES answer could
>   not be planned: 16 records of unknown size might need any number of packets, and a 512-byte DNS TXT entry might
>   not hold one record. The honest cost of (c): the cap leaves no room for a larger key. A post-quantum signature
>   alone is larger than the whole record (Section 8.12).
> - **Status.** Mainnet since 2019 (discv4 EIP-868, October 2019) and in discv5 from its start; only the "v4" scheme
>   exists in December 2026; issue #294 proposes another (Section 8.12).

**Getting a record in discv4.** EIP-868 added `ENRRequest` (`[expiration]`) and `ENRResponse` (`[request-hash,
ENR]`) and appended `enr-seq` to Ping and Pong. `request-hash` is the `hash` field from the header of the request.
When a Pong shows a higher sequence number than the stored record, the
node asks for the new record. The receiver "should verify that the node record is signed by the public key which
signed the response packet", so Carol cannot answer for Bob. For the average 167-byte record the ENRResponse is
98 + 2 + 33 + 167 = 300 bytes. Like FindNode, ENRRequest is answered only after an endpoint proof.

### 8.4.4 The `eth` entry: the fork identifier

EIP-2124 (Péter Szilágyi and Felix Lange, 2019) describes the problem plainly. The discovery protocol "doesn't
differentiate" between networks. "The only way to check if a peer is good or bad (same chain or not), is to establish
a TCP/IP connection, wrap it with RLPx cryptography, then execute an `eth` handshake." For a small network most
attempts fail.

The repair is a short summary of a node's rule set, the **fork identifier** (fork ID):

- `FORK_HASH`: the IEEE CRC32 checksum (4 bytes) of the genesis hash followed by the activation point of every fork
  that has already passed, each as an 8-byte big-endian integer, in ascending order. Before the Merge the activation
  point is a block number; for time-scheduled forks after it, EIP-6122 appends the timestamp.
- `FORK_NEXT`: the block number or timestamp of the next fork the node knows about, or 0.
- `forkid = RLP([FORK_HASH, FORK_NEXT])`.

The checksum is a running value: each fork appends 8 bytes to the input. The experiment reproduces the mainnet values
and checks them against the EIP-2124, EIP-6122 and EIP-7607 test vectors (54 fork-ID cases and 15 validation cases,
all passing):

```text
== 2. EIP-2124 fork identifier, mainnet (CRC32 over genesis hash and passed forks)
  fork            activation  FORK_HASH  FORK_NEXT   RLP([hash, next])
  (genesis)                0  fc64ec04
  Homestead          1150000  97c2c34c   1920000     c98497c2c34c831d4c00
  ...
  Prague          1746612311  c376cf8b   1764798551  ca84c376cf8b846930b057
  Osaka           1764798551  5167e2a6   1765290071  ca845167e2a68469383057
  BPO1            1765290071  cba2a1c0   1767747671  ca84cba2a1c084695db057
  BPO2            1767747671  07c9462e   0           c68407c9462e80
```

The hash for BPO2, `0x07c9462e`, is the current one on mainnet: BPO2 is the last fork that has passed. The next one,
Glamsterdam, is scheduled for 26 January 2027, 14:40:23 UTC (timestamp 1,800,974,423). On 23 December 2026 the main
development branches of Geth, Besu, Erigon, Nethermind and Reth carry this time. A node that runs such a build
announces `[0x07c9462e, 1800974423]`, encoded `ca 84 07c9462e 84 6b58b057` (11 bytes). A node with an older build
still announces `[0x07c9462e, 0]`, encoded `c6 84 07c9462e 80` (7 bytes). After the fork the hash becomes
`0xb58019c7`. The ENR stores the fork ID under the key `eth` as `[[FORK_HASH, FORK_NEXT]]`, about 12 to 16 bytes with
the key name and the outer list. The Merge does not appear in the list because it was triggered by total difficulty,
not by a block number.

When a node meets a peer's fork ID, it applies four rules (EIP-2124): equal hashes are compatible unless the peer's
`FORK_NEXT` has already passed locally; a peer whose hash is a subset of the local past forks is accepted only if its
`FORK_NEXT` equals the local next fork (the peer is syncing); a peer whose hash is a superset that the local node will
reach is accepted (the local node is syncing); everything else is rejected. Chapter 10 walks through these rules with
the Fusaka example.

> **Design decision: the fork ID in the node record**
>
> - **The question.** Can a node reject peers of another chain *before* it connects to them, and how much record
>   space may that cost? Decided in EIP-2124 (May 2019); the `eth` ENR entry followed.
> - **The options.** (a) No chain information in discovery; filter in the `eth` handshake only. (b) The genesis hash
>   and the full fork list in the record. (c) A cryptographic hash of them. (d) A 4-byte CRC32 of genesis and past
>   forks plus the next fork.
> - **The choice and the reason.** (d). The authors: "the discovery protocol's total space allowance for all ENR
>   entries is 300 bytes", so the hash is cut to 4 bytes, which "is more than enough for arbitrarily many Ethereum
>   networks from a (practical) collision perspective". A cryptographic hash buys nothing, because "nodes can lie at
>   any time". Only the next fork is announced, because a future fork "might be postponed, so enforcing it would split
>   the network apart". `FORK_NEXT` exists to tell a peer that is behind from a peer whose software is stale.
> - **If we had chosen differently.** With (a), each wrong candidate costs a TCP handshake, an RLPx handshake (about
>   800 bytes and several elliptic-curve operations, Chapter 9) and a `Status` exchange before rejection; on a small
>   testnet most dials would be wasted. With (b), mainnet's 18 listed forks at 8 bytes each plus a 32-byte genesis
>   hash would take about 180 bytes, more than half of the record. With (c), 32 bytes instead of 4, for no security
>   gain. The weakness of (d) is that it is a claim, not a proof: a liar can copy the right fork ID. That is why the
>   `eth` handshake checks it again (Chapter 10 has the decision box for that second check).
> - **Status.** Mainnet since 2019 (EIP-2124 Final; timestamps added by EIP-6122).

Other registered entries are few: `les` (light-client server, retired with LES), `topic-discovery` for TopDisc
(Section 8.10), and, proposed in October 2026, a `snap` entry listing the served snap versions (network-specs PR #287,
still open on 23 December 2026; Nethermind already writes it). An entry for the client name (EIP-7636) was withdrawn.

## 8.5 DNS node lists (EIP-1459)

### 8.5.1 The problem with bootnodes

A new node must start somewhere. Each client ships a short hard-coded list of **bootnodes**: well-known nodes,
usually run by client teams, that answer discovery queries. The DNS specification names the weakness: updating the
list "requires a software update", so "the provided lists are usually small, giving the software little choice of
initial entry point". If the few bootnodes are down, blocked or overloaded, new nodes cannot join. Some networks also
block UDP, and then discovery cannot run at all.

### 8.5.2 A signed Merkle tree in TXT records

EIP-1459 (Felix Lange and Péter Szilágyi, 2018) publishes a node list in the Domain Name System. An operator runs a
**crawler** - a program that walks the discovery network and collects records - and publishes the records as a Merkle
tree of DNS TXT records. The client needs only a URL:

```text
enrtree://AKPYQIUQIL7PSIACI32J7FGZW56E5FKHEFCCOFHILBIMW3M6LWXS2@
nodes.example.org
```

In a real URL the two lines are one line. Between `enrtree://` and `@` stands the base32 form of the compressed
signing key; after `@` stands the DNS name. The key part is 53 base32 characters, which decode to 33 bytes, the size
of a compressed secp256k1 key. The tree, from the specification's example zone:

```mermaid
flowchart TD
    R["<b>root</b><br/>nodes.example.org<br/>enrtree-root:v1<br/>seq=1, sig=o908..."]
    B["<b>ENR subtree</b><br/>JWXY...<br/>enrtree-branch"]
    L["<b>link subtree</b><br/>C7HR...<br/>enrtree:// link to<br/>morenodes.example.org"]
    R -- "e=" --> B
    R -- "l=" ---> L
    B --> E1["<b>2XS2...</b><br/>enr: record"]
    B --> E2["<b>H4FH...</b><br/>enr: record"]
    B --> E3["<b>MHTD...</b><br/>enr: record"]
```

The root names its two subtrees by their hashes: `e=` points to the ENR subtree and `l=` to the link subtree. The
branch entry lists the hashes of its three leaves, and each leaf holds one record. The boxes show only the first
four characters of each name. The TXT records of the example zone in full:

```text
nodes.example.org           TXT enrtree-root:v1 e=JWXYDBPXYWG6FX3GMDIBFA6CJ4
                                l=C7HRFPF3BLGF3YR4DY5KX3SMBE seq=1 sig=o908...
JWXYDBPXYWG6FX3GMDIBFA6CJ4  TXT enrtree-branch:2XS2...,H4FH...,MHTD...
2XS2367YHAXJFGLZHVAWLQD4ZY  TXT enr:-HW4QOFzoVLaFJnN...
H4FHT4B454P6UXFD7JCYQ5PWDY  TXT enr:-HW4QAggRauloj2S...
MHTDO6TMUBRIA2XWG5LUDACK24  TXT enr:-HW4QLAYqmrwllBE...
C7HRFPF3BLGF3YR4DY5KX3SMBE  TXT enrtree://AM5F...@morenodes.example.org
```

- The **root** record holds the hashes of two subtrees (`e=` for records, `l=` for links to other lists), a sequence
  number, and a 65-byte secp256k1 signature over the keccak256 hash of the record without the `sig=` part.
- Every other entry lives at a subdomain whose name is the base32 of its abbreviated keccak256 hash. A client that
  resolves `2XS2367YHAXJFGLZHVAWLQD4ZY.nodes.example.org` checks that the content hashes to that name.
- Entries are `enrtree-branch:` (a list of child hashes), `enr:` (a leaf with one record) or `enrtree://` (a link to
  another list, allowed only in the link subtree).
- Each TXT record must fit the 512-byte limit of UDP DNS, which limits the number of hashes per branch. A 300-byte
  ENR in base64 is 400 characters plus the 4-character `enr:` prefix, so the largest legal record still fits a leaf.

The client verifies the root signature and requires `seq` to be at least as high as the last one it saw. Then it walks
the tree in random order and fetches entries lazily, "at the time when the client is looking for peers". The root has
a short time-to-live (60 s in the example); other entries can be cached for about a day (86,900 s in the example).

The design follows from one fact: one signature authenticates the whole tree. "At worst intermediate resolvers can
block access to the list or disallow updates to it, but cannot corrupt its content." Links allow federation: one
operator can include another operator's list.

### 8.5.3 The trust it adds

EIP-1459 is honest about the cost: "Discovery via DNS is less secure than via DHT, because it relies on a trusted
party to publish the records regularly. The actor could easily eclipse bootstrapping nodes by only publishing node
records that it controls." The trust also extends to the operator's crawler. Shi et al. (WWW 2026, arXiv 2601.16560)
poisoned the official list by feeding its crawler, which "requires only 28 IP addresses over 100 days" (Chapter 4 and
Chapter 24 tell the full story).

> **Design decision: signed node lists in DNS as a second bootstrap source**
>
> - **The question.** How does a new node get a large, fresh set of first contacts, even when UDP discovery is
>   blocked? Decided in EIP-1459 (2018), deployed in geth in 2019-2020.
> - **The options.** (a) Hard-coded bootnodes only. (b) The discovery DHT only, entered through bootnodes. (c) A
>   signed list of hundreds of records published through DNS and refreshed by a crawler, in addition to (a) and (b).
> - **The choice and the reason.** (c). DNS "is a low-latency protocol that is pretty much guaranteed to be
>   available"; it works where UDP to arbitrary ports does not; resolvers cache it; one signature over a Merkle root
>   covers any number of records; links allow several operators.
> - **If we had chosen differently.** With (a) alone, a dozen bootnodes are the only entry point and a target for
>   denial of service. With (b) alone, a node behind a UDP-blocking firewall cannot join. The cost of (c): one
>   operator key and one crawler decide what new nodes see first, and the 2026 poisoning attack needed only 28
>   addresses. In July and August 2026 developers discussed dropping DNS lists and decided to keep them as a
>   fallback; one argued: "I would argue the DNS is part of our resilience".
> - **Status.** Mainnet: on 23 December 2026 Geth, Besu, Erigon, Nethermind and Reth ship addresses of the lists
>   published at ethdisco.net; Nimbus does not use them. EIP status Stagnant; kept as a fallback (July-August 2026).

## 8.6 discv5: why a new protocol

The ENR fixed the metadata problem of discv4. The other problems - the clock, the fragile endpoint proof, plaintext,
identity on request, trust in the remote metric, the CPU cost - are in the packet format and the message semantics.
They cannot be fixed by appending list elements. The discv5 rationale, rewritten by Felix Lange in 2019, lists the
goals: replace the endpoint proof; "require knowledge of destination node ID for communication"; support more than
one identity cryptosystem; replace node tuples with ENRs; "guard against Kademlia implementation flaws"; topic-based
service discovery; replay protection "independent of the clock"; and obfuscation "to prevent accidental packet
mangling or trivial sniffing".

> **History.** discv5 was designed between 2017 and 2020. Version 5.0 used a 32-byte `tag` (the XOR of the source ID
> and the hash of the destination ID) in front of every packet and a `magic` value to recognise WHOAREYOU. In
> December 2019 an implementer found a "type confusion of WHOAREYOU and handshake attempt" (network-specs issue #131).
> Felix Lange proposed a new packet format in May 2020 (issue #152), and version 5.1 was merged on 2020-10-07. It was
> deliberately incompatible: "The 5.1 changes are not that big, but they are incompatible." The consensus layer's
> Medalla testnet migrated in October 2020 with a bridge bootnode that kept "two tables" for the two versions, and the
> beacon chain launched in December 2020 with discv5. The execution layer kept discv4. Geth enabled discv5 by
> default only in August 2024.

Why the consensus layer took discv5 and not the libp2p Kademlia DHT is explained in Chapter 4 (Section 4.7, the
decision box on a discovery-only DHT). Chapter 18 returns to this choice. Chapter 46 describes discv5 in full, field
by field, and decodes the specification's test vectors.

## 8.7 The discv5 packet

### 8.7.1 Three kinds of packet

discv5 has three packet kinds, distinguished by a one-byte `flag`:

- an **ordinary message packet** (`flag = 0`) carries an encrypted and authenticated message;
- a **WHOAREYOU packet** (`flag = 1`) is the challenge a node sends when it cannot decrypt a message;
- a **handshake message packet** (`flag = 2`) answers a challenge, sets up session keys and carries a message.

All three share one layout:

```text
packet        = masking-iv || masked-header || message
masked-header = aesctr_encrypt(masking-key, masking-iv, header)
masking-key   = dest-id[:16]
masking-iv    = uint128, random per packet                              16 B
header        = static-header || authdata
static-header = protocol-id || version || flag || nonce || authdata-size  23 B
  protocol-id   = "discv5"                                               6 B
  version       = 0x0001                                                 2 B
  flag          = uint8                                                  1 B
  nonce         = uint96, unique per message packet                     12 B
  authdata-size = uint16                                                 2 B
message       = aesgcm_encrypt(key, nonce, message-pt, message-ad)
message-pt    = message-type || message-data          (message-data is RLP)
message-ad    = masking-iv || header
```

The `authdata` depends on the flag (Table 8.4).

Table 8.4 - discv5 `authdata` by packet kind ("v4" identity scheme)

| flag | Packet | `authdata` | `authdata-size` |
|---|---|---|---|
| 0 | ordinary message | `src-id` | 32 bytes |
| 1 | WHOAREYOU | `id-nonce` (16 B, random) `\|\|` `enr-seq` (8 B) | 24 bytes |
| 2 | handshake message | `src-id \|\| sig-size \|\| eph-key-size \|\| id-signature \|\| eph-pubkey \|\| record` | 34 + 64 + 33 + record = 131 + record |

The WHOAREYOU packet has no message, so it is exactly 16 + 23 + 24 = 63 bytes. This is the minimum packet size:
"Implementations should reject packets smaller than this size." The maximum stays at 1,280 bytes.

The message is encrypted with **AES-128-GCM**: AES in counter mode plus a 16-byte authentication tag. The associated
data `message-ad` covers the IV and the whole unmasked header, so an attacker cannot change the header without
breaking the tag. The 96-bit `nonce` must never repeat under one key; the specification "strongly" recommends putting
an outgoing message counter in its first 32 bits and random bytes in the other 64.

### 8.7.2 Masking is not encryption

Look at the masking key: `dest-id[:16]`, the first half of the *recipient's* node ID. Everyone who knows the
recipient's ID - and its ID is in its public ENR - can unmask the header. Masking does not hide anything from an
attacker who targets a known node. Its purpose, in the words of the wire specification, is "to avoid static
identification of the protocol by firewalls". Without masking, every discv5 packet would carry the bytes
`discv5 00 01` at offset 16, an easy pattern for a deep packet inspection (DPI) system. With masking, the packet is
16 random bytes followed by bytes that look random to anyone who does not know the recipient.

> **Design decision: a masked header with an explicit protocol identifier (v5.1)**
>
> - **The question.** How should a discv5 packet identify itself and its type, given the type-confusion bug of v5.0
>   and the wish to share a UDP port with other protocols? Proposed by Felix Lange on 2020-05-20 (issue #152), merged
>   on 2020-10-07.
> - **The options.** (a) Keep the v5.0 `tag`/`magic` format. (b) A plain header with `"discv5"`, a version and a flag
>   (protocol identification only). (c) The same header, masked with AES-CTR under the recipient's ID. (d) Make
>   packets look like QUIC, proposed by a Status/Nimbus developer in May-June 2020.
> - **The choice and the reason.** (c). The explicit flag fixed the type confusion. The protocol identifier allows
>   several protocols and future versions on one port; Lange wrote that "getting the traffic through NAT is hard
>   enough to do for one port". Masking keeps discv5 off DPI lists: "the main worry with DPI isn't that someone would
>   block discv5 explicitly, it's rather that the protocol might eventually end up in a DPI vendor signature list",
>   which would hurt every protocol sharing the network. His benchmark: "the additional AES doesn't make a
>   difference". Against (d): "let's not try to be extra confusing by making every packet a handshake attempt"; a
>   client may still make the random first 16 bytes look like a QUIC header if it wants.
> - **If we had chosen differently.** With (a), the type-confusion bug stays and a static byte matcher can recognise
>   every packet (Lange published one, `isWhoareyou(p)`). With (b), a firewall vendor could block discovery for
>   every Ethereum node with one rule on bytes 16 to 23. With (d), the protocol depends on the look of another
>   protocol that changes on its own schedule. The cost of (c): 16 bytes of IV per packet (1.25 % of a full packet),
>   one AES-CTR operation, and a flag day with v5.0 that took a live testnet migration in October 2020.
> - **Status.** Mainnet: the v5.1 format is the only discv5 format in use, on both layers.

## 8.8 The WHOAREYOU handshake, packet by packet

### 8.8.1 The idea

discv4 authenticates every packet with a signature. That is expensive (170 µs per recovery) and still needs timestamps
against replay and bonding against amplification. discv5 authenticates a *session*: two nodes agree on symmetric keys
once, and every later packet is protected by AES-GCM, which costs microseconds. The handshake that creates the keys
has three goals: it must not be an amplifier, it must not be replayable, and it must prove identities.

The trick is that the initiator already knows the recipient's public key, because it found the recipient through an
ENR. Felix Lange in May 2020: "We need the identity public key before connecting. We've always had that ... We
wouldn't be able to make the handshake so quick if we didn't have that." The initiator can therefore derive keys
against the recipient's static key without any round trip for key exchange.

### 8.8.2 The exchange

Node A (the home node in Lisbon) wants to PING node B in Frankfurt for the first time. A has B's ENR; B has never seen
A. The sizes below are those of the official test vectors in `discv5-wire-test-vectors.md`, which we unmasked with
`dest-id[:16]` to read the fields.

```mermaid
sequenceDiagram
    participant A as Lisbon (A)
    participant B as Frankfurt (B)
    autonumber
    A->>B: ordinary packet, flag 0, 95 B:<br/>src-id, random message
    Note over A,B: A has no session, B cannot decrypt
    B-->>A: WHOAREYOU, flag 1, 63 B:<br/>id-nonce, enr-seq=0
    Note over A,B: nonce = nonce of packet 1, B stores the challenge
    A->>B: handshake, flag 2, 321 B:<br/>id-signature, eph-pubkey, ENR, PING
    Note over A,B: the PING is encrypted with initiator-key
    B-->>A: ordinary packet, 103 B:<br/>PONG encrypted with recipient-key
    Note over A,B: session established: AES-GCM, about 2 µs per packet
```

The numbers on the arrows are the packet numbers used in the text below. The dashed arrows are B's answers.

**Packet 1 (95 bytes).** A has no keys for B, so it sends an ordinary packet whose message is random bytes (it cannot
encrypt the real PING yet). Layout: 16-byte IV, 23-byte static header (`"discv5"`, `0x0001`, flag 0, a 12-byte nonce,
`authdata-size` 32), 32-byte `src-id`, and a 24-byte message (the size of an encrypted PING: an 8-byte plaintext
`01 c6 84 00000001 02` - type 1, then the RLP list of a 4-byte request ID and `enr-seq` 2 - plus a 16-byte tag).

**Packet 2 (63 bytes).** B unmasks the header with its own ID, reads `src-id`, finds no session, and answers
WHOAREYOU. Its `nonce` repeats the nonce of packet 1, so A can match it to its request. Its `authdata` is a fresh
16-byte `id-nonce` and `enr-seq` = 0, which means "I do not have your record". B stores the challenge for a short
time.

**Packet 3 (321 bytes; 194 without a record).** A now does the real work:

```text
challenge-data = masking-iv || static-header || authdata  (WHOAREYOU, 63 B)
ephemeral-key  = new random secp256k1 private key
secret         = ecdh(dest-pubkey, ephemeral-key)                    33 B
kdf-info       = "discovery v5 key agreement" || node-id-A || node-id-B
prk            = HKDF-Extract(salt = challenge-data, IKM = secret)
key-data       = HKDF-Expand(prk, kdf-info)     (HMAC-SHA-256)       32 B
initiator-key  = key-data[:16]       recipient-key = key-data[16:]
id-signature   = id_sign(sha256("discovery v5 identity proof"
                 || challenge-data || ephemeral-pubkey || node-id-B)) 64 B
```

Because `enr-seq` was 0, A must include its record. The test vector's handshake packet has 16 + 23 bytes of
headers, `authdata` of 258 bytes (32 `src-id` + 1 + 1 + 64 signature + 33 ephemeral key + a 127-byte record) and the
24-byte encrypted PING: 321 bytes. Without the record it is 194 bytes. (The spec text was corrected on 2026-06-08 to
say explicitly that the HKDF salt is `challenge-data`; network-specs PR #271.)

**B's checks.** B loads the stored challenge, verifies the record's signature, verifies `id-signature` against the key
in the record, computes the same `secret` from its own static private key and A's ephemeral public key, derives the
same two keys, and decrypts PING. If the tag verifies, the session is valid.

**Packet 4 (103 bytes).** B answers PONG `[request-id, enr-seq, recipient-ip, recipient-port]`, encrypted with
`recipient-key`: 16 + 23 + 32 bytes of headers plus a 16-byte plaintext and a 16-byte tag. When A decrypts it, A knows
it is talking to B: only the holder of B's static private key could derive the keys. PONG also tells A the address
and port from which its packets arrived. For the home node behind a NAT router, that is how it learns its external
endpoint for its own ENR (the theory document mentions this use of PONG beside UPnP and NAT-PMP).

In total the first contact costs 95 + 63 + 321 + 103 = 582 bytes and two round trips. With a known record it is 455
bytes. From now on both sides cache the keys in a session table keyed by node ID *and* IP address and port.

### 8.8.3 What the handshake achieves, and what it does not

- **No amplification.** An unknown sender always gets WHOAREYOU first, and WHOAREYOU (63 bytes) is smaller than any
  packet that can trigger it (at least 16 + 23 + 32 = 71 bytes of headers plus a message). The rationale: "the
  adversary's packet is always larger than the WHOAREYOU response, removing the incentive for the attack." This
  replaces bonding, and it holds because sessions are bound to an IP and port: a spoofed address has no session.
- **No replay, no clock.** The signature covers the fresh `id-nonce` inside `challenge-data`, so an old handshake is
  worthless. Inside a session, AES-GCM tags and the `request-id` mirrored in responses prevent replayed responses.
  No timestamps are needed.
- **Identity requires the ID.** B can only send packets that A can read if B knows A's ID, and A's packet 1 is
  masked with B's ID. A scanner that knows only an IP address cannot make a node reveal its ID in discv5. (A node
  that also runs discv4 on the same address still reveals it through a v4 Ping; the rationale lists this as goal
  1.3.2, an open problem during the transition.)
- **Asymmetric authentication.** A proves its identity with a signature; B proves its identity implicitly, by being
  able to decrypt and answer.
- **Not forward-secure.** Only one ephemeral key is used, against B's *static* key. Anyone who later learns B's
  private key can recompute `secret` from a recorded handshake and decrypt the whole session. The rationale says so:
  "the handshake is not forward-secure and active protocol participants can access node information by simply asking
  for it." Section 8.12 returns to this.
- **Cost.** About 500 µs of computation per handshake on "a 2014-era laptop", then 2 µs per packet. A discv4
  FindNode interaction with an unknown node costs 1.2 ms of crypto per side.

Two practical rules come from real bugs. If WHOAREYOU arrives while A has several requests in flight, all of them
are lost; only the one named by the WHOAREYOU nonce is re-sent as a handshake, the others after the session exists.
And if B receives another ordinary packet while its challenge is outstanding, it re-sends the same WHOAREYOU instead
of creating a new one (added to the specification on 2026-08-17, PR #278). Felix Lange's general advice, after a test
failure in 2020: "there is always potential for some handshakes to fail due to reordering or packet drop. But that's
OK, and that's also why we generally don't have retries."

> **Design decision: encrypted sessions instead of signed packets**
>
> - **The question.** How should discv5 authenticate packets and stop replay and amplification? Settled in the discv5
>   design (2018-2020).
> - **The options.** (a) Keep discv4's signature on every packet, with timestamps and bonding. (b) An early draft with
>   weak XOR obfuscation as an option. (c) A challenge-response handshake (WHOAREYOU, ECDH, HKDF) and AES-GCM
>   sessions.
> - **The choice and the reason.** (c). The rationale: "traffic amplification, replay and packet authentication could
>   all be solved by introducing a real encryption scheme." The handshake "costs as much to create as it costs to
>   verify and cannot be replayed", so it does not give attackers cheap CPU work, and after it each packet costs 2 µs
>   instead of 170 µs.
> - **If we had chosen differently.** With (a), a FINDNODE to an unknown node would keep costing seven packets, each
>   with a signature recovery (1.2 ms of crypto on each side, Section 8.3.4); replay would still depend on clocks; and
>   passive observers would still see every query. With (b), nothing would be authenticated. The costs of (c) are real:
>   a node must keep session state (an LRU cache keyed by node ID and endpoint), a roaming node must handshake again,
>   concurrent requests during a handshake need careful code, the handshake is tied to elliptic-curve Diffie-Hellman
>   (any new identity scheme needs new handshake code), and there is no forward secrecy. Encryption protects against
>   passive observers only; an active participant can ask for any record.
> - **Status.** Mainnet since 2020 (consensus layer) and 2024-2026 (execution layer).

## 8.9 discv5 messages

### 8.9.1 The message set

Every message is an RLP list whose first element is a `request-id` of at most 8 bytes, chosen by the requester and
mirrored in the response. Table 8.5 lists the messages of the current specification.

Table 8.5 - discv5 messages (`discv5-wire.md`, December 2026)

| Type | Message | `message-data` | Notes |
|---|---|---|---|
| 0x01 | PING | `[request-id, enr-seq]` | liveness; announces the sender's record version |
| 0x02 | PONG | `[request-id, enr-seq, recipient-ip, recipient-port]` | tells the requester its external endpoint |
| 0x03 | FINDNODE | `[request-id, [distance₁, ..., distanceₙ]]` | log2 distances from the recipient; 0 = its own record |
| 0x04 | NODES | `[request-id, total, [ENR, ...]]` | split over `total` messages |
| 0x05 | TALKREQ | `[request-id, protocol, request]` | application-level request |
| 0x06 | TALKRESP | `[request-id, response]` | empty if the protocol is unknown |
| 0x07-0x0A | REGTOPIC, REGCONFIRMATION, TOPICQUERY, TOPICNODES | see Section 8.10 | specified June 2026, not deployed |

A node that wants a peer's current record sends FINDNODE with distance 0. When a PONG shows a higher `enr-seq` than
the stored record, the liveness check fetches the new record this way.

### 8.9.2 FINDNODE by distance

In discv4, the requester names a target and the responder returns "the closest 16 nodes to target found in its local
table". In discv5, the
requester names **log-distances** from the responder: "give me the records in your buckets 254, 255 and 256". The
**log-distance** is the bit length of the XOR of two IDs: 256 if they differ in the first bit, 1 if only in the last.
The `wire-formats` experiment prints the scale:

```text
== 1. XOR log-distance (discv5) between example node IDs
  d =   1   differs only in the last bit
  d =   0   same ID
  d = 256   differs in the first bit
  d = 249   differs in bit 8 from the top
  share of a uniformly random ID space at distance d: 1/2 at 256, 1/4 at 255, 1/2^k at 257-k
  with 10,000 nodes the closest one is expected at about d = 256 - log2(10000) = 242.7
```

The requester can check every answer: it computes the log-distance between each returned ID and the responder, and
drops records that are not at a requested distance. A client looking for a target `x` asks node B for
`d = logdistance(B, x)` and, in geth's and Nethermind's implementations, also for the neighbouring distances
(`[d, d+1, d-1]` in geth's order).

> **Design decision: FINDNODE by distance instead of by target**
>
> - **The question.** What should a lookup request contain? Debated in network-specs issue #141 in March 2020, after a
>   simulation found discv5's FINDNODE slower than discv4's.
> - **The options.** (a) A target ID, as in discv4. (b) One log-distance (v5.0). (c) A list of log-distances (v5.1).
>   (d) "FIND-NODES-NEAR [d]": return the k nodes nearest to distance d.
> - **The choice and the reason.** (c). Felix Lange: "If the FINDNODE message contains the lookup target directly
>   (like in discv4), an attacker node can return nodes which are very close to the target and make the lookup
>   terminate early with a chosen result. This attack is not possible with the current FINDNODE message in discv5."
>   He ranked the number of distinct nodes a lookup visits above its speed. A list of distances cuts round trips while
>   keeping "response validation"; for (d), "no validation is possible on the client side". Hiding the target also
>   serves goal 1.1.2.
> - **If we had chosen differently.** With (a), a responder's answer cannot be checked, and the eclipse attacks of
>   Chapter 4 can end lookups with chosen IDs. (a) is a little more precise without churn and less precise with
>   stale entries; hops, rounds and messages are almost the same (Chapter 4, Section 4.5.4, from the `kademlia-sim`
>   experiment). With (b), more round trips when the requested bucket is sparse.
>   Note that distance checks do not stop a liar who returns *real* far-away nodes; they only stop invented
>   positions.
> - **Status.** Mainnet since v5.1 (2020).

### 8.9.3 NODES and the packet limit

A FINDNODE answer may hold up to 16 records ("The recommended result limit for FINDNODE queries is 16 nodes"). A NODES
packet with session headers costs 16 + 23 + 32 = 71 bytes plus the encrypted message (type byte, RLP and a 16-byte
tag). Our computation assumes an 8-byte `request-id`. For records of 167 bytes, the bootnode average, it gives 269
bytes for one record, 1,273 bytes for seven, and 1,440 bytes for eight, which is too large. For the maximum record of
300 bytes, three records make 1,004 bytes and four make 1,304, too large. So:

- with typical records, 16 nodes take 3 NODES packets (7 + 7 + 2), about 2,980 bytes in total (go-ethereum stops at
  1,000 bytes of records per packet, so it sends five such records per packet and needs 4 packets);
- with maximum-size records, 16 nodes take 6 packets (3 per packet).

The requester must check that `total` is consistent and that every record lies at a requested distance. One
implementation, a Nethermind development branch, is reported to fix the cap at 3 records per NODES message for exactly
this reason, and to cap a response at 16 messages and 64 records (reported, not confirmed in a primary source).

### 8.9.4 TALKREQ: the extension point

TALKREQ carries an opaque request for a named protocol; the recipient "must respond" with TALKRESP, empty if it does
not know the protocol. Its purpose is "pre-negotiating connections made through another application-specific
protocol". Felix Lange added it in May 2020 and explained the line he drew: "we can't really go ahead and require
everyone to participate in a multi-purpose data DHT ... But what you can always do is re-use the protocol and build
specific sub-networks." TALKREQ "is for requests which have a single, small response". When the Portal network ran a
stream transport (uTP) inside TALKREQ packets, a Nimbus developer pointed out that this "contradicts the discovery v5
spec", because Nimbus used missing responses to decide when to drop a peer. Streaming over discv5 is still
unspecified in December 2026.

## 8.10 Topic advertisement: why it never shipped, and TopDisc

### 8.10.1 The problem

A Kademlia table finds *random* nodes. Many nodes want *specific* ones: light-client servers, nodes that serve snap/2,
nodes of a small testnet. If 1 % of 10,000 nodes offer a service, a node that samples random records must look at
about 100 records per useful peer. The rationale calls random sampling "inefficient when the target topic is supported
by only a small fraction of nodes". Three obvious repairs fail. Separate discovery networks per service are small, so
they are "easier to isolate or eclipse". Storing advertisements at the nodes closest to the topic ID, as a classic DHT
stores values, creates hotspots and invites attackers to generate IDs near the topic. ENR fields work only for a few
well-known facts, because the record has 300 bytes.

### 8.10.2 Three designs in ten years

1. **Topic queues and a "topic radius" (2019 spec, v5.0 and v5.1 drafts).** Messages REGTOPIC, TICKET,
   REGCONFIRMATION and TOPICQUERY were specified but marked "not final"; implementations were told not to send or
   answer them. Felix Lange in August 2020: "The algo in the spec doesn't really work, which is why we're not using it
   (in eth2)." Research continued with simulations from 2020 to 2022.
2. **Removed (2023).** "The topic advertisement mechanism is not ready yet and I have removed it in v5.2" (Lange, May
   2023, in the unmerged discv5.2 branch). A Lighthouse developer reported the view of discv5's Rust implementer:
   topic discovery "isn't implemented yet (it's harder than you might think)".
3. **TopDisc (merged 2026-06-15, network-specs PR #270).** Based on the DISC-NG paper (IEEE EuroS&P 2024). A node that
   offers a service is an **advertiser**; nodes that store advertisements are **registrars**; nodes that search are
   **discoverers**. Each builds a per-topic table centred on the 32-byte topic ID, from its ordinary table. An
   advertiser registers with up to `K_register = 5` registrars per bucket, from the bucket farthest from the topic to
   the nearest; a discoverer queries up to `K_lookup = 5` registrars per bucket until it has `F_lookup = 30` distinct
   advertisers. A registrar admits an advertisement only after a **waiting time** that grows as its cache fills (`C =
   1000` entries), as the topic dominates the cache, and as the advertiser's IP address resembles addresses already
   present. The advertiser carries a **ticket** that proves how long it has waited, so the registrar keeps no state
   per pending request. Advertisements live `E = 15 min`. All times are local to the registrar, so no clock
   synchronisation is needed. One parameter, the ticket validity window `δ`, is still "TBD".

**Status on 23 December 2026.** The values above are still those of the merged text. On 13 December 2026 Sergi Rene
opened PR #338, which would rewrite TopDisc to match two research implementations, forks of go-ethereum and
of the Rust discv5 library: the ENR key is always `ng`, `δ` becomes 5 s, `K_register` becomes 10, the base of the
waiting time drops from `E` to `E/10`, and the lookup becomes an adaptive search. The PR is open and has no review. No
released client implements TopDisc. Chapter 46 explains the merged design and the proposal in full.

The consensus layer never waited for topics. It put subnet membership into ENR bitfields (`attnets`, `syncnets`) and
filters by fork digest; a researcher called this in 2020 "a workaround for phase0 until we have topic discovery"
(Chapter 18). The fork after Hegotá, Izar, keeps this method with less to filter: its design, PQ Orbit, has one
attestation subnet and no sync committees, so the record loses `syncnets` (Section 31.6). The execution layer filters
by the `eth` fork ID.

> **Design decision: topic advertisement - postponed, removed, re-specified**
>
> - **The question.** Should discv5 let nodes find peers by service, and how? Open since 2017; current answer merged
>   on 2026-06-15.
> - **The options.** (a) Separate discovery networks per service. (b) Random sampling with ENR filters only.
>   (c) Advertisements stored near the topic ID. (d) The 2019 topic-queue design. (e) TopDisc: topic-centred tables,
>   many registrars per distance band, waiting-time admission and tickets.
> - **The choice and the reason.** For six years, in practice, (b): no topic design was good enough, and the consensus
>   layer could live with ENR bitfields. In 2026, (e) was specified, because it keeps the security of a large shared
>   network, spreads advertisements over registrars at all distances instead of at the few nodes nearest the topic,
>   and bounds registrar storage. The parameter study (August 2026) calls `Pocc = 10` and `C = 1000` "pragmatic
>   defaults rather than universal optima" and warns that occupancy-only admission "cannot prevent attacker
>   dominance".
> - **If we had chosen differently.** With (a), a 100-node light-client network could be eclipsed by an attacker with
>   modest resources. With (c), an attacker who mines 16 IDs next to a topic ID owns that topic; by the arithmetic of
>   Chapter 4 (Section 4.9.1), 16 IDs at depth 16 cost about 2.1 million hashes, about one minute on a laptop. With (d),
>   the original authors judged it did not work. Staying with (b) has its own cost: light clients still cannot find
>   servers, and every new service must squeeze a bit into the 300-byte ENR.
> - **Status.** The 2019 design: abandoned (never deployed; removed in the v5.2 branch in 2023). TopDisc: specified
>   (June 2026), in no released client on 23 December 2026; open PR #338 proposes a revision (Chapter 46). Nethermind
>   offered to test it with `topic = keccak(rlp([fork_hash, fork_next]))`. Open issues: `δ`, an ENR key named `ng` in
>   the theory document but `topic-discovery` in the registered entry, and message types 0x07/0x08 that collide with
>   the hole-punching messages of the unmerged discv5.2 draft.

## 8.11 Discovery in practice

### 8.11.1 From table to dial

Discovery fills a table; the client's dialer turns it into connections. In geth, with `MaxPeers = 50`, at most 16
connections are dialled and the rest are inbound (Section 8.1). Candidates come from lookups to random targets and
from the stored node database; the dialer drops candidates whose `eth` fork ID fails the EIP-2124 rules (discv5 nodes
without an ENR are not even candidates); it then opens RLPx (Chapter 9) and the `eth` handshake checks the fork ID a
second time (Chapter 10). Geth throttles repeated inbound attempts from one IP address for 30 s
(`inboundThrottleTime`).

Running both protocols on one port works because each can recognise its own packets. Geth gives the socket to discv4
first; a packet that fails the discv4 hash check is passed to discv5 through an "unhandled" channel. (Reth does it the
other way round.) A node with discv5 enabled bootstraps from ENRs; in a July 2026 test only geth, Nethermind and
ethrex could bootstrap discv5 from an enode URL.

> **Example.** One client's code shows how much of the two protocols is shared. A Nethermind development branch (not a
> release; reported, not confirmed in a primary source available for this book) builds a generic Kademlia core -
> k-buckets, lookup, health tracking, bucket refresh - that knows nothing about packets. Each protocol plugs in two
> operations, `Ping` and `FindNeighbours`. For discv4, `FindNeighbours(receiver, target)` first ensures a bond, then
> sends FindNode with the target. For discv5 the adapter converts the target into distances: "target public key ->
> target hash -> log distance from receiver to target -> [distance, distance - 1, distance + 1] -> discv5 FINDNODE
> distances". On the answering side the core offers two table reads: `GetKNeighbour` (closest to a target, for discv4)
> and `GetAllAtDistance` (one bucket, for discv5). The branch's design puts the difference in two lines: discv4 asks
> "Which nodes are closest to this target node id?", discv5 asks "Which ENRs do you know at these log distances from
> me?" Sessions, WHOAREYOU and ENR validation stay in the discv5 adapter, because they are transport and record
> concerns, not routing state.

### 8.11.2 The slow switch from discv4 to discv5

Table 8.6 - Default discovery protocols of execution clients (`--help` output, 2026-10-07; Besu from its changelog)

| Client | discv4 | discv5 |
|---|---|---|
| Geth | on | on (default since August 2024) |
| Nethermind | on | on |
| Reth | on | on (default since April 2026) |
| Ethrex | on | on |
| Erigon | off (switch exists) | on |
| Nimbus (EL) | off | on |
| Besu | on | on (default since v26.10.0; off in v26.9.0) |

Why so slow? Geth's lead discovery developer said in 2025 that "the only reason we still have it at all in Geth is to
support clients which are not running v5". There is no ENR flag that says "this node speaks v5", so a v5 node cannot
tell from a record whether a peer speaks v5, and its probes to v4-only nodes are wasted. In May 2026 a researcher still
saw "lots of Discv4 only nodes", and the discv5 Hive tests were "quite red" in April 2026. A coordinator proposed dates
in November 2025 (v5 on by 2026-01-31, v4 off by default after 2026-03-31); Nimbus refused to turn v4 off unless others
committed to v5; Nethermind suggested tying v4's end to the Glamsterdam fork, others answered that it is not a fork
matter.

> **Design decision: a new protocol beside discv4, and a long overlap**
>
> - **The question.** How do you move a running network to a new discovery protocol? Open from 2019 to today.
> - **The options.** (a) Extend discv4 in place (EIP-868 did, for records). (b) Run discv5 as a separate network,
>   with dual-stack clients during a transition. (c) A flag day at a hard fork.
> - **The choice and the reason.** (b). Points 1, 2, 3, 5, 6 and 7 of Section 8.3.6 cannot be fixed in place. A
>   discovery change needs no consensus change, so no fork forces it; each client moves on its own schedule, and
>   until every client speaks v5 nobody can drop v4 without losing peers. The rationale even requires that "Discovery
>   v4 clients should be able to serve as discovery v5 bootstrap nodes" during the transition.
> - **If we had chosen differently.** (a) would have left the clock problem, the fragile bonding and plaintext in
>   place forever. (c) would have coupled a networking change to the fork schedule and to the slowest client; one
>   missing implementation could have delayed a fork, or a fork could have split discovery. The real cost of (b):
>   execution clients have maintained two discovery stacks for six years, and the dual stack keeps the discv4 weakness
>   alive that any IP address can be pinged for its node ID (goal 1.3.2).
> - **Status.** Mainnet: both protocols run; discv5 is on by default in all major clients (Besu since v26.10.0).
>   Turning discv4 off by default is under debate; the specification index already calls discv4 "the legacy discovery
>   protocol of the execution layer".

### 8.11.3 Crawlers

A **crawler** is a node that runs lookups toward many random targets, collects every record it sees, and tries to
connect to the nodes to learn their client and chain. Crawlers feed DNS lists (Section 8.5) and measurements: the
ProbeLab crawler saw 9,546 execution-layer nodes on 2026-11-17, the source of the book's "about 9,000 nodes". Because
discovery serves any node that asks, enumeration is a feature: the discv5 rationale says the routing table must
"allow enumeration and random traversal of the whole network". The same property lets attackers map the network and
poison crawlers, as Shi et al. did in 2026. Chapter 24 covers crawls and what they reveal.

## 8.12 What changes in the post-quantum era

Every signature and every key agreement in this chapter uses secp256k1. A cryptographically relevant quantum computer
running Shor's algorithm (Chapter 25) derives a private key from its public key, and every node publishes its public
key in its ENR. Table 8.7 sums up the exposure.

Table 8.7 - Post-quantum exposure of execution-layer discovery

| Mechanism | Elliptic-curve dependency | What a quantum attacker can do |
|---|---|---|
| Node identity | static secp256k1 key, public in ENR and enode | compute any node's private key; impersonate it in discovery and RLPx |
| ENR "v4" | ECDSA signature | forge records for any identity: false endpoints, false fork IDs |
| discv4 | recoverable ECDSA on every packet | forge any packet from any node (discv4 is plaintext anyway) |
| discv5 | ECDH (ephemeral × recipient static) + ECDSA `id-signature` | from a recorded handshake, recover the session keys and decrypt the session later; impersonate either side |
| DNS lists | ECDSA on the tree root | sign a false list for any `enrtree://` key and eclipse new nodes |
| Fork ID | CRC32 | nothing; it was never a security feature |

The discv5 handshake is exposed to "harvest now, decrypt later": the ephemeral public key travels in the handshake
packet and the recipient's static key is in its ENR, so a recording plus Shor gives `secret` and both session keys.
Forward secrecy would not help, because Shor also breaks the ephemeral key. The content of discovery is mostly
public, so the larger danger is forged identities, not lost confidentiality.

The ENR identity scheme was designed as the upgrade path ("introducing a new kind of node identity is a rare event").
The size limit blocks the direct form of that path, where the new key and signature replace the old ones. The
`wire-formats` experiment swaps only the key and signature of real records:

```text
== Record size if the identity key and signature were post-quantum (limit 300 B, discv5 packet limit 1280 B)
  record                                 secp256k1 (today)            Falcon-512  ML-DSA-44 (FIPS 204)
  (key B / signature B)                            33 / 64             897 / 666           1312 / 2420
  EIP-778 test vector                         134 B (0.4x)         1604 B (5.3x)        3773 B (12.6x)
  Lighthouse bootnode                         185 B (0.6x)         1655 B (5.5x)        3824 B (12.7x)
  synthetic full Fulu node record             234 B (0.8x)         1704 B (5.7x)        3873 B (12.9x)
```

A Falcon-512 record is about 5.5 times the 300-byte limit and larger than a whole 1,280-byte packet; an ML-DSA-44
record is about 12.7 times the limit and three packets long. Such a record could not travel in a NODES message, in a
discv5 handshake, or in a 512-byte DNS TXT entry. A post-quantum discv5 handshake also needs a key encapsulation
mechanism instead of ECDH, which means new handshake code.

On 20 November 2026 Felix Lange opened network-specs issue #294 with a way around the size limit. It is a proposal,
not a specification:

- The record loses its signature. Where the signature stood, it holds a 32-byte hash of a post-quantum public key
  (the example calls the identity scheme `"mlk7"`), and `qh` holds the hashes of the node's TLS certificates.
- discv5's transport and handshake are replaced by QUIC datagrams and a TLS handshake with the key encapsulation
  ML-KEM-768.
- The price: without a signature, a record that Carol relays about Bob can be altered. A node must fetch Bob's new
  records from Bob, and check them in the handshake. Lange argues that a node visits each record's address anyway to
  check that it is alive.

A related open draft, network-specs PR #340 (15 December 2026), specifies a QUIC transport between nodes with an
ML-DSA-44 node key in the TLS certificate (Chapter 9). Chapter 38 compares the candidate directions: node IDs as hashes
of large keys fetched separately, signature-free KEM-based authentication (the "Tectonic" RLPx proposal of March 2026,
which would even drop signatures from discovery packets), and a move to QUIC with hybrid key exchange.

## 8.13 Back to the home node

The home node in Lisbon now has its fifty peers. Its execution client got its first contacts from bootnodes and a
signed DNS list, filled its tables with discv4 and discv5 lookups, read each candidate's ENR to check the key, the
endpoint and the `eth` fork ID, and dialled only peers that claim to follow mainnet after BPO2. discv5 gave it
clock-free replay protection, an endpoint check without bonding, answers it can verify against requested distances,
and its own external address from PONG.

Three problems remain. The node knows its peers' claims, not their honesty: a fork ID can be copied and a lookup can
still be steered by lying answers (Chapter 24). The topic system that would find specific services is specified but
unused. And the whole identity layer rests on one elliptic curve and a 300-byte record that cannot hold a
post-quantum key (Chapter 38). The next step is the connection itself: the dialer knows a public key and an address,
and Chapter 9 shows how RLPx turns them into an encrypted, authenticated session.

## Summary

- Discovery must deliver peers that are reachable, alive, on the same chain and not all controlled by one party; the
  dialer must know each peer's public key before it connects, because RLPx encrypts to that key.
- One static secp256k1 key is a node's identity; its ID appears as a 64-byte key (discv4, RLPx) or as its 32-byte
  keccak256 hash (discv5, ENR), and the enode URL is an unsigned, obsolete address format.
- discv4 signs every UDP packet (98-byte header) and uses absolute timestamps, so it depends on correct clocks; a
  first FindNode to an unknown node takes 7 packets and about 2.2 kB because of the endpoint proof.
- The endpoint proof exists because an unverified FindNode (171 bytes) would trigger about 1,482 bytes of Neighbors
  towards a spoofed victim, an amplification of about 8.7.
- An ENR is a signed, versioned key/value record of at most 300 bytes; real records are 134 to 185 bytes, of which the
  key and signature take about 110.
- The `eth` entry holds the EIP-2124 fork ID, a 4-byte CRC32 of genesis and past forks plus the next fork, so that
  nodes of other chains can be skipped before any TCP connection; on 23 December 2026 the mainnet hash is
  `0x07c9462e`, and the next fork it announces in up-to-date builds is Glamsterdam (26 January 2027).
- DNS node lists publish a Merkle tree of records under one signature; they are cheap and always reachable, but they
  make new nodes trust one operator and its crawler, which was poisoned with 28 addresses in 2026.
- discv5 replaces per-packet signatures with a WHOAREYOU handshake (95 + 63 + 321 + 103 bytes for a first PING) and
  AES-GCM sessions bound to an IP and port; its first answer is always smaller than the request, and it needs no
  clock, but it is not forward-secure.
- FINDNODE by log-distance lets the requester verify answers; NODES answers are split because 16 records can take up
  to 4,800 bytes; topic advertisement failed twice and was re-specified as TopDisc in June 2026, not deployed.
- Every key and signature in discovery is broken by a quantum computer, and post-quantum records would be 5 to 13
  times the 300-byte limit; the fix needs protocol changes (Chapter 38).

## Check yourself

1. A node's clock is 25 s late. What happens to its discv4 traffic and to its discv5 traffic, and why?
2. Compute the amplification factor of an unverified discv4 FindNode if every returned node had an IPv6 address
   (91-byte entries, 12 and 4 per packet).
3. Why does a discv5 WHOAREYOU never amplify, and what would break if sessions were keyed by node ID only?
4. Bob changes his IP address. How does Alice, who has his old record, learn the new one in discv4 and in discv5?
5. Why is the fork hash a CRC32 and not the first 4 bytes of a Keccak-256 hash? What security property is lost?
6. An attacker records discv5 traffic today and gets a quantum computer in 2035. Which sessions can it read, and what
   would forward secrecy have changed?
7. Why can a discv5 requester detect a responder that invents node positions, but not one that returns real, far-away
   nodes?
8. How many NODES packets does a full 16-record answer need if every record is 234 bytes (a full Fulu record)?
9. Why did the topic radius design never ship, and why did the consensus layer not need it?
10. Why can execution clients not simply drop discv4 at the next hard fork?

### Answers

1. discv4 packets carry an absolute `expiration` about 20 s ahead (geth). The late node's packets expire 5 s before they
   are sent, by its peers' clocks, so peers drop its Pings, Pongs and FindNodes. It still accepts their packets, but it
   cannot bond or query, so it loses discovery. discv5 uses no timestamps (replay protection comes from nonces and
   session keys), so it keeps working.
2. Entries of 91 bytes: 12 entries make a 1,201-byte packet; 4 entries make 98 + 3 + 3 + 4 × 91 + 5 = 473 bytes
   (lists over 255 bytes need 3-byte prefixes). Total 1,674 bytes against 171, a factor of about 9.8.
3. An unknown sender only gets WHOAREYOU (63 bytes), and any triggering packet has at least 71 bytes of headers plus a
   message. With sessions keyed by ID only, Mallory could spoof the IP of a node that already has a session and get
   full answers sent to a victim.
4. discv4: Bob increases `seq` and re-signs; Alice sees the higher `enr-seq` in a Ping or Pong and sends ENRRequest.
   discv5: Alice sees the higher `enr-seq` in PING/PONG (or receives the record in a handshake) and fetches it with
   FINDNODE distance 0; since Bob's endpoint changed, the old session is invalid and a new handshake runs.
5. Nodes can lie, so a cryptographic hash protects nothing; CRC32 uses all input bits and is everywhere available. The
   lost property is collision resistance: someone could build a chain with the same fork hash, but they could also
   just copy the value.
6. Every recorded session: the ephemeral key is in the handshake packet and the recipient key in its ENR, so Shor
   gives `secret`. Forward secrecy would protect against a *stolen* static key, but not against Shor, which also
   breaks ephemeral keys.
7. Every returned ID can be checked against the requested log-distance from the responder; a real node at a requested
   distance passes the check even if a closer one exists.
8. With 71 bytes of headers, a 16-byte tag and a few bytes of type and RLP prefixes (8-byte `request-id`), 5 records
   make a packet of 1,274 bytes and 6 make 1,508, above 1,280. 16 records need 4 packets (5 + 5 + 5 + 1).
9. It "doesn't really work" (Felix Lange, 2020) and its waiting-time formula was still changing in 2021; the consensus
   layer put subnet membership and the fork digest into ENR fields instead.
10. Discovery is not part of consensus, so a fork does not force it; dropping v4 before every client defaults to v5
    loses peers. The switch happens client by client.

## Terms introduced

- **devp2p** - the execution layer's peer-to-peer suite: DNS lists, discv4, discv5, ENR, RLPx and capabilities.
- **bootnode** - a well-known node whose address ships with the client and answers first discovery queries.
- **node ID** - a node's identifier: its 64-byte public key in discv4 and RLPx, or the 32-byte keccak256 of it in
  discv5 and ENR.
- **enode URL** - the unsigned text form `enode://<key>@ip:port?discport=` of a node address.
- **discv4** - Node Discovery Protocol v4: Kademlia-like discovery over UDP with a signature on every packet.
- **expiration** - the absolute UNIX timestamp in discv4 packets that serves as replay protection.
- **endpoint proof (bonding)** - the discv4 rule that a node answers FindNode and ENRRequest only from a sender that
  returned a matching Pong within 12 hours.
- **amplification factor** - the ratio of response bytes to request bytes that an attacker can direct at a spoofed
  victim.
- **Ethereum Node Record (ENR)** - a signed, versioned key/value record of at most 300 bytes that describes a node.
- **sequence number (`seq`)** - the 64-bit counter in an ENR that the owner increases on every change.
- **identity scheme** - the rules for signing an ENR and deriving the node ID; only "v4" (secp256k1, keccak256)
  exists.
- **fork identifier (fork ID)** - `[FORK_HASH, FORK_NEXT]`: a CRC32 of the genesis hash and past forks plus the next
  known fork (EIP-2124).
- **DNS node list** - a signed Merkle tree of ENRs published in DNS TXT records under an `enrtree://` URL (EIP-1459).
- **crawler** - a program that walks the discovery network to collect records, for DNS lists or measurement.
- **discv5** - Node Discovery Protocol v5.1: discovery over UDP with masked headers, a WHOAREYOU handshake and AES-GCM
  sessions.
- **masking** - AES-CTR obfuscation of the discv5 header under the recipient's ID, against static protocol detection.
- **WHOAREYOU** - the 63-byte discv5 challenge sent when a message cannot be decrypted.
- **handshake message packet** - the discv5 packet that answers WHOAREYOU with an identity signature, an ephemeral
  key, an optional ENR and an encrypted message.
- **session keys** - the `initiator-key` and `recipient-key` derived by ECDH and HKDF, cached per node ID and IP/port.
- **log-distance** - the bit length of the XOR of two node IDs, from 0 to 256.
- **TALKREQ / TALKRESP** - the discv5 request/response pair for other protocols built on the discovery network.
- **TopDisc** - topic-based service discovery on discv5 (DISC-NG design), specified in June 2026.
- **advertiser / registrar / discoverer** - the TopDisc roles: offers a service, stores advertisements, searches.
- **ticket** - a TopDisc token that proves how long an advertiser has waited for admission.

## Sources and further reading

Primary sources:

- `ethereum/network-specs`, https://github.com/ethereum/network-specs (commit `42ceb27`, 2026-12-23):
  `discovery/discv4/discv4.md` (packets, endpoint proof, known issues), `discovery/enr.md`, `discovery/dnsdisc.md`,
  `transport/rlpx.md` (node identity).
- discv5 specification set, https://github.com/ethereum/network-specs/tree/master/discovery/discv5: `discv5-wire.md`
  (packets and messages), `discv5-theory.md` (handshake, table, TopDisc), `discv5-rationale.md` (the "why" document:
  UDP, encryption, amplification, Sybil), `discv5-wire-test-vectors.md` (the bytes used in Section 8.8).
- EIP-778, Ethereum Node Records, https://eips.ethereum.org/EIPS/eip-778 - format, the 300-byte limit and its reason.
- EIP-868, Node Discovery v4 ENR Extension, https://eips.ethereum.org/EIPS/eip-868 - ENRRequest, ENRResponse, `enr-seq`.
- EIP-1459, Node Discovery via DNS, https://eips.ethereum.org/EIPS/eip-1459 - the tree format and its security
  considerations.
- EIP-2124, Fork identifier for chain compatibility checks, https://eips.ethereum.org/EIPS/eip-2124 - definition,
  validation rules, and the rationale for 4 bytes and CRC32.
- Geth source (`p2p/discover/v4_udp.go`, `table.go`, `p2p/server.go`, master `b05eff09`, copies in
  `sources/raw/el-networking/geth/`) - timeouts, bond expiry, table limits, dial ratio, the shared UDP port.

Experiments:

- `experiments/wire-formats/` - ENR decoding and signature checks, log-distance, the mainnet fork ID table, the
  post-quantum record sizes.
- `experiments/kademlia-sim/` - discv4-style versus discv5-style lookups, tables and eclipse countermeasures.

Discussions, papers and posts:

- network-specs issue #131, "type confusion of WHOAREYOU and handshake attempt",
  https://github.com/ethereum/network-specs/issues/131 -
  the bug behind the v5.1 packet format; issue #152 (the format proposal) is linked from it.
- zilm, FINDNODE simulation (2020), https://hackmd.io/@zilm/BykU7RRGL - the measurement that started the distance
  debate.
- DISC-NG, "Robust Service Discovery in the Ethereum Global Network", IEEE EuroS&P 2024,
  https://ieeexplore.ieee.org/document/10629017 - the design behind TopDisc.
- Marcus, Heilman, Goldberg, "Low-Resource Eclipse Attacks on Ethereum's Peer-to-Peer Network", 2018,
  https://eprint.iacr.org/2018/236 - why geth's table has /24 limits and 17 buckets.
- Henningsen et al., "Eclipsing Ethereum Peers with False Friends", 2019, https://arxiv.org/abs/1908.10141.
- Shi et al., "Eclipse Attacks on Ethereum's Peer-to-Peer Network", WWW 2026, https://arxiv.org/abs/2601.16560 -
  including the DNS-list poisoning.
- PSE, "Towards a Quantum-Safe P2P for Ethereum" (2025), https://pse.dev/blog/towards_a_quantum-safe_p2p_for_ethereum -
  post-quantum key and record sizes for discovery.
- Santos and Ferrin (Tectonic Labs), signature-free post-quantum RLPx handshake (2026), https://ethresear.ch/t/24413 -
  includes the proposal to drop signatures from discovery packets.
- The Eth R&D Discord channels `#discv5-focus` (2020-2021) and `#el-networking` (2025-2026), summarised in
  `sources/notes/discord-discovery-sync.md` and `sources/notes/el-networking.md` - the decision history quoted in this
  chapter.

# Chapter 10. The `eth` protocol, version by version

> **In one paragraph.** Once two execution clients have an encrypted RLPx connection, they need a common language for
> the chain itself: who are you, which chain do you follow, give me these headers, here is a new transaction. That
> language is the `eth` protocol. Its version number has changed twelve times since 2015, and each change answered a concrete
> problem: wasted bandwidth, ambiguous responses, storage layouts that could not serve a request, the end of
> proof-of-work, expiring history, receipts too large for one message, and blobs too large for every node to hold.
> This chapter walks through the versions as a sequence of decisions and ends with the complete message table of
> eth/72 and the competing eth/73 proposals. Chapter 11 then uses these messages to build the transaction pool, and
> Chapter 12 uses them to synchronise a node.

**You need:** Chapter 3 (RLP), Chapter 8 (the fork ID and the `eth` ENR entry), Chapter 9 (RLPx, the `Hello` message
and capability negotiation). **You will meet again:** Chapter 11 (transaction and blob propagation), Chapter 12
(sync and history), Chapter 13 (the Merge and the Engine API), Chapter 23 (blobs and data availability), Chapter 35
(post-quantum transactions on the execution-layer network).

## 10.1 A language that must change while everybody speaks it

Picture the home node in Lisbon. Its execution client has finished an RLPx handshake with the data-centre node in
Frankfurt (Chapter 9). Both sides have proved their node keys, both have derived session keys, and both have sent a
`Hello` message. The connection is now a pipe of encrypted, authenticated frames. It carries nothing useful yet.

The two nodes now want different things from each other. The Lisbon node may be new and want the whole chain. It
may be synced and want only the transactions that the Frankfurt node has seen in the last second. The Frankfurt node
wants to know first whether Lisbon follows the same chain at all, because a peer on another network, or on the same
network but with old fork rules, wastes one of its limited peer slots.

So the execution layer needs an application protocol with three jobs:

1. **Check compatibility** at the start of a session: same network, same genesis, same fork rules.
2. **Serve chain data on request**: headers, block bodies, receipts and, since 2026, block access lists.
3. **Spread pending transactions**: every new transaction must reach the block producers within a second or two.

This is the `eth` protocol, also called the **Ethereum Wire Protocol**. Its specification is the file `caps/eth.md`
in the `ethereum/devp2p` repository. In November 2026 the file says: "The current protocol version is **eth/72**."

The hard part is not designing such a protocol once. The hard part is changing it. Ethereum has seven
independent execution clients (Geth, Nethermind, Besu, Erigon, Reth, Nimbus EL, Ethrex). They release on their own
schedules. Operators upgrade late. No single person can order all nodes to switch on a given day, and a network
upgrade (a hard fork) is a heavy, slow event that core developers do not want to spend on a message format. Yet the
chain under the protocol changes every year: new transaction types, new header fields, the end of mining, blobs, new
gas limits.

The rest of this chapter is the story of how `eth` went from eth/60 to eth/72 under these conditions. We first look at the
mechanism that makes change possible at all (Section 10.2), then at the handshake (Section 10.3), then at each version
as a decision: the problem, the change, and what it made possible or removed.

## 10.2 How a version is chosen

### 10.2.1 Capabilities in `Hello`

Chapter 9 explained that the RLPx `Hello` message lists the node's **capabilities**. A capability is an application
protocol name plus a version number, for example `eth/72` or `snap/2`. A node lists every version it implements. In
November 2026 the Geth master branch lists the `eth` versions 72, 71, 70 and 69 (file `eth/protocols/eth/protocol.go`,
`ProtocolVersions = []uint{ETH72, ETH71, ETH70, ETH69}`).

When both `Hello` messages have arrived, each side computes the **shared capabilities**. The RLPx specification gives
the rule: a capability is shared if both sides list the same name and the same version; capabilities that are not
shared are ignored; and "if multiple versions are shared of the same (equal name) capability, the numerically highest
wins, others are ignored" (`rlpx.md`). There is no extra round trip and no negotiation message. Both sides apply the
same rule to the same two lists, so both reach the same answer.

> **Example.** The Lisbon node runs a client that offers `eth/69`, `eth/70`, `eth/71`, `eth/72` and `snap/1`,
> `snap/2`. The Frankfurt node runs an older release that offers `eth/69`, `eth/70` and `snap/1`. The shared versions
> of `eth` are 69 and 70; the highest, `eth/70`, wins. For `snap` only `snap/1` is shared. The session therefore runs
> `eth/70` and `snap/1`. Neither node had to know in advance what the other supports.

### 10.2.2 Message IDs on one connection

RLPx has no streams. All capabilities share one sequence of frames, and the receiver tells messages apart by a single
**message ID** at the start of each message. The `rlpx.md` rule is: IDs `0x00`-`0x0f` belong to the base `p2p`
capability (`Hello`, `Disconnect`, `Ping`, `Pong`); from `0x10` onward, each shared capability receives a contiguous
block of IDs, in alphabetical order of the capability names. The size of each block is the number of message IDs the
negotiated version defines.

Geth records these sizes in `protocolLengths = map[uint]uint64{ETH69: 18, ETH70: 18, ETH71: 20, ETH72: 22}`. eth/69
and eth/70 use IDs `0x00`-`0x11` (18 IDs); eth/71 adds `0x12` and `0x13` (20); eth/72 adds `0x14` and `0x15` (22).

> **Example.** Lisbon and Frankfurt now both run the newest software and share `eth/72` and `snap/2`. The name `eth`
> sorts before `snap`, so:
>
> - `p2p` uses connection IDs `0x00`-`0x0f`;
> - `eth/72` uses `0x10`-`0x25` (22 IDs: `0x10` + 22 = `0x26`);
> - `snap/2` starts at `0x26`.
>
> When Lisbon sends `GetCells`, which is `eth` message `0x14`, the frame carries connection ID `0x10 + 0x14 = 0x24`.
> When it sends the `snap/2` message `GetAccountRange` (`snap` ID `0x00`), the frame carries `0x26`. Had the session
> negotiated `eth/70` instead, `snap` would start at `0x10 + 18 = 0x22`. The same `snap` message has a different
> connection ID on different connections, and this is normal.

### 10.2.3 Why this makes change cheap

Three consequences follow from these rules, and the whole history of `eth` depends on them.

- **Versions run side by side.** A client can implement eth/69 to eth/72 at the same time and speak eth/69 with an
  old peer and eth/72 with a new one. Every `eth` EIP since 2019 contains almost the same sentence; EIP-2464 (eth/65)
  says it first: "`devp2p` supports running multiple versions of the same wire protocol side-by-side, so rolling out
  `eth/65` does not require client coordination, since non-updated clients can keep using `eth/64`."
- **A wire change needs no hard fork.** Because the version is chosen per connection, a new `eth` version is a
  software release, not a network upgrade. EIP after EIP states: "This EIP does not change consensus rules of the EVM
  and does not require a hard fork."
- **Old versions die by attrition.** A client drops an old version when its operators see few peers using it. Geth
  removed eth/65 on 2021-08-13 (PR #23120) and eth/68 on 2026-02-28 (PR #33511). Before the second removal a client
  developer wrote in the `#el-networking` channel (2026-02-10): "We are planning to deprecate eth/68 soonish. We are
  not seeing it used in nodes we run."

There is one exception to "no fork needed": a version whose messages carry data that exists only after a fork. eth/71
serves block access lists, which exist only after the Amsterdam fork. The version can be negotiated earlier, but its
new messages return nothing useful until the fork. Fork meta EIPs also set deadlines for versions, to make sure that
nodes can still talk after a fork. The Pectra meta EIP (EIP-7600) said client teams "MAY support EIP-7642 [eth/69] by
the upgrade's activation and MUST support it by the next network upgrade"; the Fusaka meta EIP (EIP-7607) repeats the
MUST for the Fusaka activation (2025-12-03).

> **Common mistake.** "eth/72 activates at the Glamsterdam fork." No version of `eth` activates at a fork. A version
> is in use on a connection as soon as both peers run software that offers it. The fork meta EIPs list "Networking
> EIPs" so that all clients ship them in time, but the fork block does not switch the wire format. What a fork does
> change is the content: new header fields, new transaction types, new objects to serve.

## 10.3 The session starts: `Status`

### 10.3.1 The message

The first `eth` message on a connection must be `Status`. The specification says: "Following the reception of the
peer's Status message, the Ethereum session is active and any other message may be sent." In eth/72 it is:

```text
Status (0x00):
[vsn: P, networkid: P, genesis: B_32, forkid,
 earliest: P, latest: P, latestHash: B_32]

forkid = [fork-hash: B_4, fork-next: P]        (EIP-2124)
```

Here `P` is an RLP integer, `B_32` a 32-byte string (Chapter 3 explains the notation). The fields are:

- `vsn` - the negotiated `eth` version, for example 72;
- `networkid` - an integer that names the network; 1 is mainnet ("Frontier (now mainnet)" in the spec's table);
- `genesis` - the hash of block 0;
- `forkid` - the **fork identifier** of EIP-2124: a 4-byte checksum of the genesis hash and of every fork the node
  has passed, plus the block number or timestamp of the next fork it knows (Chapter 8 explains its computation);
- `earliest`, `latest`, `latestHash` - the range of full blocks the node can serve (added in eth/69, Section 10.9).

### 10.3.2 The checks

Each side compares the peer's `Status` with its own. The specification does not list the checks in one place; EIP-2364
requires the fork ID check ("disconnecting at a detected incompatibility"), and the other fields exist to be compared.
In practice a node disconnects when:

1. `vsn` differs from the negotiated version;
2. `networkid` or `genesis` differs from its own;
3. `forkid` fails the EIP-2124 validation rules. In short: if both fork hashes are equal, the peers are
   compatible unless the remote node announces a next fork that the local node has already passed without it. If the
   remote hash is a subset of the local fork history, the remote node is still syncing and is accepted only if its
   `fork-next` matches the local next fork. If the remote hash is a superset that the local node will reach, the local
   node is the one syncing. Anything else is rejected.

> **Example.** On 2025-12-03 at 21:49:11 UTC, mainnet activated Fusaka. Its fork hash became `0x5167e2a6`; the
> first blob-parameter fork six days later changed it to `0xcba2a1c0` (EIP-7607). A node that had not upgraded for
> Fusaka still announced the pre-Fusaka fork hash with `fork-next` = 0, because it did not know about Fusaka. From the
> moment of the fork, an upgraded node sees a peer whose fork history stops one fork short and whose `fork-next` does
> not match. The subset rule requires the peer's `fork-next` to equal the Fusaka timestamp. It is 0, so the peer is
> rejected. The outdated node is cut off from the upgraded network at the handshake, before it can send a single block
> request.

```text
Lisbon (eth/72)                                     Frankfurt (eth/72)
   |== RLPx handshake, Hello (shared: eth/72, snap/2) ==|
   |--- Status [72, 1, 0xd4e5..8fa3, forkid, E, L, H] ->|  check vsn, network,
   |<-- Status [72, 1, 0xd4e5..8fa3, forkid, E',L',H'] -|  genesis, fork ID
   |=========== session active: any eth message ========|
   |--- NewPooledTransactionHashes -------------------->|
   |<-- GetPooledTransactions [request-id, hashes] -----|
```

(`0xd4e5..8fa3` abbreviates the mainnet genesis hash.)

> **Design decision: the fork ID in the `eth` handshake**
>
> - **The question.** How do two nodes find out, before they waste resources, that they follow different fork rules?
>   Decided in 2019 for eth/64 (EIP-2364, building on EIP-2124).
> - **The options.** (a) Keep the old check of network ID and genesis hash only. (b) Put the fork ID only in discovery
>   (the `eth` entry of the ENR, Chapter 8). (c) Put it in the `eth` handshake as well. (d) Send the full list of forks
>   or a cryptographic hash of it.
> - **The choice and the reason.** (c). Discovery filtering is cheaper, because it avoids a TCP connection and an RLPx
>   handshake. But the authors of EIP-2364 (Péter Szilágyi and Tim Beiko) argued that "discovery is a bit fuzzy": records can be
>   stale, ENR support was not mandatory in 2019, and peers found through DNS lists or other means still need a
>   filter. Against (d), EIP-2124 keeps the identifier at 4 bytes (a CRC32, not a cryptographic hash, because "nodes
>   can lie at any time") so that it fits in the 300 bytes that discovery allows for all ENR entries, and it announces only the next fork, because future forks
>   can be postponed.
> - **If we had chosen differently.** With (a), a node that missed an upgrade keeps its connections until the first
>   block it cannot validate; it occupies peer slots of upgraded nodes, and they must detect the split by failed
>   imports, which costs execution time. EIP-2364 names the macro effect: keeping incompatible nodes apart "ensures
>   that disjoint clusters retain more resources for maintaining their own chain". With (b) only, every peer found
>   outside discv4/discv5 would be unfiltered. With (d), the ENR would lose space that other entries need.
> - **Status.** Mainnet since eth/64 (November 2019); timestamps for post-Merge forks added by EIP-6122.

The first versions of `Status` also carried the **total difficulty** (`td`), the sum of the proof-of-work difficulty
of all blocks up to the node's best block, and that block's hash. eth/64 sent
`[protocolVersion, networkId, td, bestHash, genesisHash, forkid]`. Under proof-of-work the heaviest chain was the
canonical chain, so `td` told a node at once whether a peer had a better chain than its own. Section 10.9 explains
why eth/69 removed it.

## 10.4 The first versions: eth/60 to eth/63

Version numbers below 60 belonged to the proof-of-concept phase before launch (the spec lists PoC-1 to PoC-6). Mainnet
started in July 2015 with the eth/60-61 generation. We pass through the early versions quickly, because only their
lessons survive.

**eth/60 and eth/61: download hashes, then blocks.** A syncing node asked a peer for a chain of block hashes
(`GetBlockHashes [hash, max-blocks]`, answered by `BlockHashes`), then fetched whole blocks by hash (`GetBlocks`,
answered by `Blocks [[header, transactions, ommers], ...]`). The hashes were walked backwards from a head the node
could not yet verify, so a peer could make it download a long invented chain before the lie became visible. eth/61
added `BlockHashesFromNumber [number, max-blocks]` to fetch hashes in ascending order, and put the latest block number
into `Status`.

**eth/62 (2015): headers first.** eth/62 replaced all four messages with the pairs that still exist today:
`GetBlockHeaders`/`BlockHeaders` and `GetBlockBodies`/`BlockBodies`. The point is that a header is small and checkable
on its own: under proof-of-work its seal can be verified without the body. A node can download the header chain
first, check that it is a real chain, and only then fetch the bodies, from many peers in parallel, checking each body
against the `txs-root` and `ommers-hash` of its header. The `skip` field of `GetBlockHeaders` lets a node fetch a
sparse "skeleton" of headers from one peer and fill the gaps from others. `NewBlockHashes` gained block numbers, and
the block number left `Status` again.

**eth/63 (2016): state and receipts.** eth/63 added `GetNodeData`/`NodeData` (fetch any trie node or contract code by
its Keccak-256 hash) and `GetReceipts`/`Receipts`. Together they made **fast sync** possible: download headers and
bodies, but instead of executing every block since genesis, download the state trie of a recent block node by node,
plus the receipts that execution would otherwise produce. Section 10.7 tells how `GetNodeData` became a liability.

After eth/63, IDs `0x00`-`0x07` and `0x0d`-`0x10` were taken: `Status`, `NewBlockHashes`, `Transactions`, the four
header and body messages, `NewBlock` (`0x07`), the node-data pair (`0x0d`, `0x0e`) and the receipts pair (`0x0f`,
`0x10`). `0x08` was free again after eth/62 removed `BlockHashesFromNumber`, and `0x09`-`0x0c` were unused. Later
versions filled `0x08`-`0x0a` and then appended from `0x11` upward.

## 10.5 Moving transactions: eth/65 and eth/68

### 10.5.1 The problem: every transaction crosses every link

Until eth/64, the only way to pass on a transaction was the `Transactions (0x02)` message: `[tx₁, tx₂, ...]`, complete
transaction objects. To make sure a transaction reached every node, even in badly connected parts of the network, each
node sent each new transaction to every peer that might not have it.

EIP-2464 (Szilágyi, Rong, Beiko, January 2020) describes the cost: "With N peers, each node will transfer the same
transaction N times (counting both directions), whereas 1 would be enough in a perfect world." A second cost appeared
on every new connection: the two pools had to be synchronised, and "a naive transfer amounts to 10s-100s MB, most of
which is useless."

Blocks did not have this problem, because block propagation already had two tiers: a node sent the full block
(`NewBlock`) to about √N peers and only the hash (`NewBlockHashes`) to the rest. "The square root broadcast is enough
to reach all well connected nodes, but the linear announce is needed to get across degenerate topologies" (EIP-2464).

### 10.5.2 The change: announce, then fetch

eth/65 copied the block design for transactions with three new messages:

```text
eth/65:
NewPooledTransactionHashes (0x08): [txhash₁: B_32, txhash₂: B_32, ...]
GetPooledTransactions      (0x09): [txhash₁: B_32, ...]
PooledTransactions         (0x0a): [tx₁, tx₂, ...]
```

A node now sends a new transaction in full to a small subset of its peers and announces only its 32-byte hash to the
others. A peer that receives an announcement for an unknown hash requests the transaction. On a new connection, both
sides announce their whole pool instead of sending it, in chunks of up to 4,096 hashes. One chunk is 4,096 × 32 bytes
= 131,072 bytes, which EIP-2464 calls "a sane chunk (128KB)". Even a full pool of thousands of transactions costs a few
such chunks, instead of tens of megabytes.

> **Example.** The home node has 50 peers and receives a new 500-byte transaction. Assume, for this sketch, that none
> of the peers has it yet.
>
> - Before eth/65: 50 × 500 = 25,000 bytes sent.
> - With eth/65 and the √N rule used by Geth (`ceil(sqrt(len(peers)))`): ⌈√50⌉ = 8 full copies, 8 × 500 = 4,000
>   bytes, plus 42 announcements. In a batched announcement a hash costs 33 bytes (1 byte of RLP prefix plus 32
>   bytes), so 42 × 33 = 1,386 bytes. Total 5,386 bytes, about 4.6 times less.
>
> The saving grows with the transaction size. For a 128 KiB blob transaction, sending to all 50 peers would cost
> 50 × 131,072 = 6,553,600 bytes, about 6.25 MiB, from one node for one transaction. This is why blob transactions are
> never pushed at all (Section 10.5.4).

The design has details that still matter:

- **The response keeps the request order.** `PooledTransactions` "must be in same order as in the request, but it is
  OK to skip transactions which are not available". The requester learns which hashes to ask again (everything after
  the last returned item, when the response hit a size limit) and which are gone (the gaps before it).
- **Serving is from the pool only, never from disk.** EIP-2464 explains that lookups of included transactions "would
  expose costly database reads into the network", which an attacker could use to load a node's disk.
- **A separate response message.** The first draft answered requests with `Transactions`. That made it "hard to match
  up which of the many messages is the actual reply to the request", because `Transactions` messages also arrive as
  unsolicited broadcasts. A separate `PooledTransactions` also left room "for future optimizations (e.g. adding request
  IDs, which are meaningless for gossip broadcasts)". eth/66 used that room one year later (Section 10.6).

> **Design decision: announce-then-fetch for transactions**
>
> - **The question.** How should a node pass a new transaction to its peers without sending the same bytes over every
>   link? Decided in January 2020 (eth/65, EIP-2464).
> - **The options.** (a) Full broadcast to every peer, as before. (b) Announce to every peer, push to nobody; peers
>   pull what they lack. (c) Push in full to about √N peers and announce to the rest.
> - **The choice and the reason.** (c), with (b) added later for large transactions. EIP-2464 argues from the block
>   design: the square-root push reaches the well-connected nodes, and the announcements cross degenerate topologies.
>   A later Geth pull request (#29034, 2024) restates the rationale: the push "ripples through well connected peers
>   very fast and any degenerate part of the network is covered by announcements". Pure pull (b) adds a request round
>   trip at every hop; the push part keeps the common path fast.
> - **If we had chosen differently.** With (a), every node uploads each transaction about N times; with 50 peers and
>   the 500-byte example above, that is about 4.6 times the bytes of (c), and a new connection still costs megabytes
>   of pool exchange. With (b) everywhere, each hop costs at least one extra round trip: with the 50-100 ms links of
>   the reference network and several hops, a transaction would reach a builder hundreds of milliseconds later. (b) is
>   better for large objects, where duplicate bytes cost more than the extra round trip; this is why blob
>   transactions and, in Geth since 2023, any transaction larger than 4,096 bytes are announced only.
> - **Status.** Mainnet since eth/65 (2020). Chapter 11 explains the fetch scheduling that clients built on top.

### 10.5.3 Typed transactions without a new version (2021)

In April 2021 the Berlin fork introduced **typed transactions** (EIP-2718): a transaction is either a legacy RLP list
or `tx-type || tx-data`, a type byte followed by bytes whose format the type defines. The question was whether every
new transaction type should require a new `eth` version.

EIP-2976 said no. The wire protocol treats `tx-data` as opaque bytes. "The authors felt that it would be too much
maintenance burden long term to have every new transaction type require an update to devp2p." Two rules protect the
network instead: a node "SHOULD disconnect" a peer that sends an unknown type (otherwise an attacker could send
undefined types to avoid being disconnected for spam), and nodes "MUST NOT send new transaction types before they
believe the fork block is reached". The devp2p change log records the decision as "eth/65 with typed transactions":
"client implementers decided to accept the new transaction and receipt formats in the wire protocol without
increasing the protocol version."

Blob transactions (type 3, EIP-4844, March 2024) entered the wire the same way, and so would frame transactions (type
6, EIP-8141, Scheduled for Hegotá): no version change for the type itself.

### 10.5.4 eth/68: announcements that say what they announce

**The problem.** In 2022 blob transactions were being designed. A blob is 131,072 bytes (128 KiB). An eth/67
announcement carried only hashes, so a receiving node could not know whether a hash stood for a small transfer or a
blob transaction of several hundred kilobytes until it had fetched it. It could not prioritise, throttle or spread
large downloads over peers.

**The change.** eth/68 (EIP-5793, Marius van der Wijden, October 2022) added the type and the size of each
transaction:

```text
NewPooledTransactionHashes (0x08):                                   (eth/68)
[txtypes: B, [txsize₁: P, txsize₂: P, ...],
 [txhash₁: B_32, txhash₂: B_32, ...]]
```

The three elements are parallel lists. `txtypes` is a byte string with one byte per transaction (EIP-5793: "because
early implementations of this EIP erroneously implemented it that way. It was later decided to keep this behavior in
order to minimize work"). `txsize` is the length of the consensus encoding, `tx-type || tx-data`.

**What it made possible.** EIP-5793 named the goal: the metadata "will also enable future - upgradeless - protocol
tweaks to prevent certain transaction type (e.g. blob transactions) or certain transaction sizes (e.g. 128KB+) from
being blindly broadcast to many peers." That is what happened, without further wire changes. EIP-4844 ruled: "Nodes
MUST NOT automatically broadcast blob transactions to their peers. Instead, those transactions are only announced
using `NewPooledTransactionHashes` messages, and can then be manually requested via `GetPooledTransactions`." Geth in
2023 also stopped pushing any transaction larger than 4,096 bytes (PR #27618). The fetcher on the receiving side caps
each request at 128 KiB, about one blob transaction at a time (Chapter 11).

> **Example.** An eth/68 announcement of two transactions: a 112-byte EIP-1559 transaction (type 2) and a blob
> transaction (type 3) whose `txsize` is 300 bytes:
>
> ```text
> [ 0x0203,                      txtypes: 2 bytes, one per transaction
>   [112, 300],                  txsize
>   [0x5a1e..., 0x9c07...] ]     txhash, 32 bytes each
> ```
>
> Bob's node sees type 3. It knows that the pooled form, with blobs, commitments and proofs, will be far larger than
> 300 bytes, and that this transaction will never arrive as a push. It schedules the fetch on its own.

The example is invented for illustration. Note one open point: what `txsize` should mean for a type 3 transaction,
whose pooled form carries a wrapper that the consensus encoding does not, is the subject of an open devp2p pull
request (#281) in November 2026.

## 10.6 Requests that know their answers: eth/66

### 10.6.1 The problem

Up to eth/65, a request carried no identifier. A node that sent three `GetBlockHeaders` requests to one peer received
three `BlockHeaders` responses and had to work out which response belonged to which request. Responses can arrive out
of order when the peer serves them concurrently. Worse, an empty response (`[]`) matches any request. EIP-2481
(Christoph Burgdorf, 2020) describes the cost: the client "has to loop through all pending requests trying to match it
with the incoming response based on its contents", which is "particular tricky for responses that are ambiguous such
as empty responses." The light-client protocol `les` already had request IDs.

### 10.6.2 The change

eth/66 (April 2021) added a 64-bit **request ID** to every request/response pair. The rule of EIP-2481 was mechanical:
wrap the old message as the second element of a list whose first element is the ID.

```text
GetBlockHeaders (0x03)
  eth/65: [startblock: {P, B_32}, limit: P, skip: P, reverse: {0, 1}]
  eth/66: [request-id: P,
          [startblock: {P, B_32}, limit: P, skip: P, reverse: {0, 1}]]
BlockHeaders (0x04)
  eth/65: [header₁, header₂, ...]
  eth/66: [request-id: P, [header₁, header₂, ...]]
```

The requester chooses the ID; the responder copies it. EIP-2481 answers the obvious questions: IDs need not be
sequential, because counters restarting after a reconnect would create confusion; duplicates are allowed, so a client
"could even decide to not rely on request ids at all"; and 64 bits keep compatibility with `les`. Broadcasts
(`Transactions`, announcements, `NewBlock`) have no ID, because nobody waits for them.

> **Design decision: request IDs in every request/response pair**
>
> - **The question.** How does a node match responses to requests on one connection? Decided in 2020-2021 (eth/66,
>   EIP-2481).
> - **The options.** (a) No IDs; match by content and order. (b) Allow only one outstanding request per message type.
>   (c) An ID chosen by the requester and echoed by the responder. (d) Use the `les` protocol, which had IDs.
> - **The choice and the reason.** (c): "a single integer per command while at the same time reducing code complexity
>   and improving networking efficiency" (EIP-2481). (d) was rejected because "peers that serve the `les` protocol are
>   much harder to find in the network".
> - **If we had chosen differently.** With (a), every client keeps heuristic matching code, and an empty response
>   cannot be attributed at all: a peer that has none of three requested ranges sends three `[]`, and the requester
>   cannot tell which request failed. With (b), a syncing node must wait one round trip per request type: at 100 ms
>   round-trip time, that is at most 10 header requests per second per peer, and pipelining is lost. The cost of (c)
>   is about a dozen bytes per message at most: an integer of up to 8 bytes with its 1-byte RLP prefix, plus the
>   1-3-byte header of the extra list that wraps the old body.
> - **Status.** Mainnet since eth/66 (April 2021); every request/response message defined since then has an ID.

### 10.6.3 A later inconsistency: nested or flat

EIP-2481's rule nests the old message body. Later EIPs did not always follow it. eth/70 (Section 10.10) writes
`GetReceipts` flat: `[request-id: P, firstBlockReceiptIndex: P, [blockhash₁, ...]]`. The devp2p text for eth/72 also
writes `GetCells` flat: `[request-id: P, [txhash₁, ...], cells: B_16]`. But EIP-8070, which defines eth/72, wrote
`GetCells` without any request ID.

The result appeared in November 2026. A post in the EIP-8070 discussion thread (2026-11-05) reported that Geth,
Nethermind and Besu implement the flat layout, and Reth the nested EIP-2481 shape `[request_id, [[hash, ...],
cell_mask]]`. The post shows one request (ID 42, one hash ending in `0x1234`, cells 0, 8 and 127) in both forms:

```text
flat   (53 B): f4 2a e1 a0 <32-byte hash> 90 01 01 00 .. 00 80
nested (54 B): f5 2a f3 e1 a0 <32-byte hash> 90 01 01 00 .. 00 80
```

Read the flat form byte by byte. `0xf4` is the prefix of a list with a 52-byte payload (`0xf4` - `0xc0` = 52). The
payload holds the ID (`0x2a` = 42, 1 byte), the hash list (`0xe1` list prefix, `0xa0` string prefix, 32 bytes: 34
bytes) and the mask (`0x90` string prefix, 16 bytes: 17 bytes); 1 + 34 + 17 = 52. The nested form adds one more list
prefix (`0xf3`) around the hash list and the mask. In the mask, cell `i` is bit `i mod 8` of byte `i / 8` in this
encoding: byte 0 = `0x01` (cell 0), byte 1 = `0x01` (cell 8), byte 15 = `0x80` (cell 127). The post notes that the two
layouts "do not decode into each other, in either direction", and asks the EIP authors to confirm the flat layout of
the devp2p text, which three clients already use.

> **Common mistake.** "The request ID is always followed by one nested list." That is the eth/66 rule for the ten
> messages EIP-2481 changed. For messages added or changed later (`GetReceipts` since eth/70, `GetCells`, `Cells`),
> read the exact layout in `caps/eth.md`. When an EIP and the devp2p text disagree on a wire format, clients have
> converged on the devp2p text, but the conflict should be reported and fixed in both places.

## 10.7 Removing what clients cannot serve: eth/67

### 10.7.1 The problem

`GetNodeData` asks: "give me the value whose Keccak-256 hash is h". A server can answer only if it stores trie nodes in
a table keyed by their hash. In 2015 every client did. By 2022 several did not. Clients had moved to flat or
path-based state storage, where a trie node is found by its position in the trie, not by its hash, because hash-keyed
storage spreads related nodes randomly over the disk and makes every state access slow.

Fast sync over `GetNodeData` was also slow by design. The Geth v1.10.0 announcement (2021) gave the arithmetic for
mainnet: about 675 million trie nodes, fetched in batches of 384, is about 1.75 million round trips
(675,000,000 / 384 ≈ 1,757,800). At 50 ms per round trip spread over 10 peers, that is about 1,757,800 × 0.05 s / 10 ≈
8,800 s, about 150 minutes of pure waiting, before counting disk reads on the serving side. The trie can only be
walked one level at a time, because a node learns the hashes of the next level only from the nodes of the current
one. Chapter 12 tells the full story, including the replacement, snap sync.

### 10.7.2 The change

eth/67 (EIP-4938, van der Wijden, Lange, Rong, March 2022) removed the two messages:

```text
removed in eth/67:
GetNodeData (0x0d): [request-id: P, [hash₁: B_32, hash₂: B_32, ...]]
NodeData    (0x0e): [request-id: P, [value₁: B, value₂: B, ...]]
```

The IDs `0x0d` and `0x0e` were not reused. The replacement already existed in a separate capability: `snap/1`
(November 2020), whose `GetTrieNodes` addresses nodes by path and whose range requests download the flat state with
Merkle proofs (Section 10.14). Since eth/67 the specification says: "the Ethereum state tree can no longer be retrieved
using the eth protocol".

> **Design decision: removing `GetNodeData`**
>
> - **The question.** Should `eth` keep a message that some clients cannot implement efficiently? Decided in March
>   2022 (eth/67).
> - **The options.** (a) Keep it as an optional message that a client may refuse. (b) Keep it mandatory and force
>   every client to maintain a hash-to-node index. (c) Remove it and leave state sync to `snap`.
> - **The choice and the reason.** (c). EIP-4938: "some client implementations cannot serve `GetNodeData` requests
>   because they do not store the state in a compatible way. The Ethereum Wire Protocol should accurately reflect the
>   capabilities of clients, and should not contain messages which are impossible to implement in some clients."
>   Avoiding the hash-to-node mapping in the database is "the main motivation".
> - **If we had chosen differently.** With (a), a syncing node cannot know in advance which peers will answer; it
>   learns by failed requests, one peer at a time, and the message stays in every client's code. With (b), every
>   client pays for a second index of hundreds of millions of trie nodes only to serve a sync method that the benchmark
>   in the snap/1 text of `snap.md` showed to be about five times slower (10 h 50 min against 2 h 6 min at block 11,177,000).
>   The honest cost of (c): a node that implements only `eth` can no longer sync state at all; state sync now depends
>   on a second capability.
> - **Status.** Mainnet since eth/67 (2022). The IDs `0x0d`-`0x0e` remain unused in eth/72.

## 10.8 The Merge: block propagation leaves `eth`

### 10.8.1 What block propagation was

Under proof-of-work, `eth` carried new blocks. A miner's node sent the full block in `NewBlock (0x07)`, `[block, td]`,
to about √N of its peers, after checking only the proof-of-work seal of the header. After it had executed the block and
found it valid, it sent `NewBlockHashes (0x01)`, `[[blockhash, number], ...]`, to the peers it had not yet notified.
The `td` in `NewBlock` let the receiver see at once whether the block made a heavier chain.

### 10.8.2 The problem and the change

From 15 September 2022 the beacon chain decides which execution block is canonical. An execution client alone cannot
check whether a block is valid under proof-of-stake: it lacks the proposer's signature, the votes and the fork choice.
Gossiping execution blocks on devp2p would have meant forwarding blocks that the forwarder cannot validate. EIP-3675
called such gossip unsafe and set the rules: nodes SHOULD NOT send `NewBlockHashes` or `NewBlock` after the transition,
MUST discard them from the first finalized block, MUST remove the handlers after that, and SHOULD disconnect peers that
keep sending them. Blocks now reach the execution client through the Engine API (`engine_newPayload`, Chapter 13).

No new version number was created. The devp2p change log calls the state "eth/67 with the merge": "No new wire protocol
version was created for this change, and the message codes stay assigned." In November 2026, eth/72 still lists both
messages with the note "deprecated", and since devp2p PR #280 (2026-08-27) the text says "Peers that keep sending it
should be disconnected." The section on block propagation in the spec starts with a warning that it "only applies to
PoW and PoA (clique) networks".

> **Design decision: deprecate block propagation without a version bump**
>
> - **The question.** How should `eth` stop carrying blocks at the Merge? Decided in 2021-2022 (EIP-3675); revisited in
>   2024 during the eth/69 work.
> - **The options.** (a) A new `eth` version without `0x01` and `0x07`, required at the Merge. (b) Keep the version,
>   deprecate the messages by rule, keep the codes assigned. (c) Remove them later in an unrelated version.
> - **The choice and the reason.** (b). The Merge was already the largest coordinated change in Ethereum's history; a
>   behaviour rule needed no wire coordination at the fork, and old and new nodes could keep their connections. Early
>   drafts of EIP-7642 (eth/69) planned (c), but the removal was dropped on 2024-12-20 ("don't remove NewBlock(Hashes)"),
>   so eth/69 changed only what its own problem required.
> - **If we had chosen differently.** With (a), every client would have needed a new `eth` version in the same release
>   as the Merge code, and a node with the wrong version at the transition would have lost its peers at the worst
>   moment. With (c), every later version would have carried a second, unrelated change, which makes reviews and
>   rollouts harder. The cost of (b) is small but permanent: two dead message codes and a long text section that
>   applies only to proof-of-work networks, which new implementers must learn to ignore.
> - **Status.** Deprecated on mainnet since the Merge (2022-09-15); codes still assigned in eth/72.

Two things survived the Merge on the execution-layer network: transaction exchange and the serving of chain data for
sync. Every version since then has improved one of the two.

## 10.9 eth/69: a handshake for a chain without difficulty and with expiring history

eth/69 (EIP-7642, van der Wijden, Lange, Bitar) bundles three changes. Clients could ship it from the Pectra fork
(May 2025) and had to support it by Fusaka (December 2025). A client developer reported on 2025-10-24: "AFAIK eth/69 is
implemented by all clients at this point."

### 10.9.1 Status without total difficulty

**The problem.** After the Merge, post-Merge blocks have difficulty 0, so the `td` field in `Status` stopped growing
at the transition. It could not tell which peer had the better chain. EIP-7642: "After the merge, the `TD` field of the
`Status` message became meaningless."

**The change.**

```text
Status (0x00)
  eth/68: [version: P, networkid: P, td: P, blockhash: B_32,
          genesis: B_32, forkid]
  eth/69: [version: P, networkid: P, genesis: B_32, forkid,
           earliestBlock: P, latestBlock: P, latestBlockHash: B_32]
```

`td` is gone. The best-block hash moved to the end, next to the new range fields ("to match `BlockRangeUpdate`").

### 10.9.2 Announcing the history a node serves

**The problem.** The history expiry working group decided that clients may drop pre-Merge history after 2025-05-01
(EIP-7642 cites the decision). The specification now says that "early chain history must be obtained in other ways,
outside of the eth protocol". A node that still wants old bodies and receipts over `eth` must find the peers that keep
them. Without a signal, it can only send requests and treat failures as absence.

**The change.** `Status` carries `earliestBlock`, `latestBlock` and `latestBlockHash`, the range of full blocks (bodies
and receipts) the node can serve. Headers are assumed available from genesis. A new notification updates the range:

```text
BlockRangeUpdate (0x11): [earliest: P, latest: P, latestHash: B_32]
```

The receiver checks it: "If `earliest > latest`, the peer should be disconnected." Clients can use the updates to
"detect the condition where a node is surrounded by syncing peers", but "must take care to not disconnect all syncing
peers purely on the basis of their BlockRangeUpdate".

The two texts disagree on how often to send the update. EIP-7642 says "at most once per epoch (32 blocks)", which is
32 × 12 s = 384 s, about 6.4 minutes. The devp2p text recommends "about once every two minutes". The devp2p text also
writes the range condition as `earliest >= b >= latest`, which reads backwards; the intended meaning is
`earliest <= b <= latest`. Implementers should follow the devp2p frequency and the obvious meaning of the range.

> **Example.** In November 2026 the Lisbon node keeps bodies and receipts only after the Merge. Its `Status` announces
> `earliest` near the Merge boundary (block 15,537,393 in the text of EIP-7639), and `latest` and `latestHash` for its
> current head. Carol's node runs an archive configuration and announces `earliest` = 0. A new node that wants to
> backfill pre-Merge receipts over `eth` connects to Carol's node and does not waste requests on Lisbon.

> **Design decision: announce the served history range in the handshake**
>
> - **The question.** How do peers learn which part of history a node serves, once nodes may drop old blocks? Decided
>   in 2024-2025 (eth/69).
> - **The options.** (a) EIP-7542 (an earlier "eth/70"): a block range in `Status` plus new request and response
>   messages. (b) EIP-7639 (another "eth/70"): stop serving bodies and receipts before the Merge, with no signal.
>   (c) EIP-7801, `etha`: a separate capability whose handshake carries a 10-bit bitmask, each bit standing for a
>   106,496-block span of every 1,064,960 blocks. (d) EIP-7642: a range in `Status` and a pushed `BlockRangeUpdate`.
> - **The choice and the reason.** (d). (a) was withdrawn "because a political decision on history expiry had not been
>   reached at the time" (EIP-7642). (d) is the smallest change that matches the decision actually taken: drop a
>   prefix of history. EIP-7642 adds that `earliestBlock` helps peer finding, allows a crawler census of how many nodes
>   keep history, and "prepares us for a future where the history expiry window is dynamic".
> - **If we had chosen differently.** With (b), a client looking for old history learns about each peer by a failed
>   request; with about 100 peers that is up to 100 wasted round trips per search. With (c), nodes could store
>   scattered spans of history (sharded history) and still be found, which (d) cannot express: a range has one start
>   and one end. If the network later moves to sharded history, (c) or something like it will be needed.
> - **Status.** (d) Mainnet since Pectra/Fusaka (2025); EIP-7542 Withdrawn; EIP-7639 Stagnant; EIP-7801 Draft.

### 10.9.3 Receipts without the bloom filter

**The problem.** A receipt contains a 256-byte **bloom filter**, a bit array that summarises the log addresses and
topics of the transaction. It can always be recomputed from the logs. EIP-7642 reports: "none of the clients store the
`Bloom` field of the receipts as it can be recomputed on demand. However the networking spec requires the `Bloom` field
to be sent over the network." So a serving node regenerated the blooms, sent them, and the syncing node checked them
and threw them away. EIP-7642 puts the waste at "roughly 530GB of bloom filters (2.3B txs * 256 byte)" per sync, "or
(at least) 95GiB snappy compressed". (The product 2.3 × 10⁹ × 256 bytes is about 589 GB, or 548 GiB. The
EIP's figure of 530 is somewhat lower than either, but the order of magnitude is the same: hundreds of gigabytes.)

The second problem was encoding. In consensus, a typed receipt is `tx-type || rlp(legacy-receipt)`, an opaque byte
string, while a legacy receipt is a plain list. All receipt types have the same four fields, but the wire format had to
copy this "weird and expensive encoding" (EIP-7642).

**The change.** On the wire, eth/69 sends every receipt as one flat list, with no bloom:

```text
eth/68: receipt = {legacy-receipt, typed-receipt}
        typed-receipt  = tx-type || rlp(legacy-receipt)
        legacy-receipt = [post-state-or-status, cumulative-gas,
                          bloom: B_256, logs]
eth/69: receipt = [tx-type: P, post-state-or-status: B,
                   cumulative-gas: P, logs]
```

The receiver must rebuild the consensus encoding and recompute the blooms before it checks the list against the
header's `receipts-root`. The recomputation "is not very CPU intensive" (EIP-7642).

> **Example.** A successful type 2 transfer with no logs is the first transaction of its block, so its cumulative gas
> is 21,000 (`0x5208`). In eth/69 the receipt is `[0x02, 0x01, 0x5208, []]`. RLP: `0x02` (1 byte), `0x01` (1 byte),
> `0x825208` (3 bytes), `0xc0` (1 byte): a 6-byte payload behind the list prefix `0xc6`, **7 bytes** in total. In
> eth/68 the same receipt was `0x02 || rlp([0x01, 0x5208, bloom, []])`. The inner list holds 1 + 3 + 259 (256 bytes
> plus a 3-byte string prefix) + 1 = 264 bytes behind a 3-byte prefix: 267 bytes. With the type byte that is 268
> bytes, and as an RLP byte string inside the receipts list it gains another 3-byte prefix: **271 bytes**. Almost all
> of the difference is the empty bloom.

> **Design decision: drop total difficulty and blooms from the wire**
>
> - **The question.** Should the wire keep fields that the consensus no longer uses (`td`) or that no client stores
>   (receipt blooms)? Decided in 2024-2025 (eth/69).
> - **The options.** (a) Keep both for compatibility. (b) Keep `td` as a sync-progress hint, drop blooms. (c) Drop
>   both, and replace the sync-progress role with the block range and the fork ID.
> - **The choice and the reason.** (c). For `td`, EIP-7642 argues that the remaining use, telling synced from unsynced
>   peers, "can be accomplished with the forkid as well". For blooms, the authors chose bandwidth over a byte-identical
>   copy of the consensus encoding: the receiver pays a cheap recomputation.
> - **If we had chosen differently.** With (a), each full-history receipt sync still moves about 530 GB of
>   regenerated blooms (at least 95 GiB after Snappy), and serving nodes still spend CPU to rebuild them. With (b),
>   `Status` keeps a frozen number that every implementer must still parse and that can mislead naive peer-selection
>   code into treating all post-Merge peers as equal. The real cost of (c): the wire format of receipts now differs
>   from the consensus format, so every client needs a conversion step before it can check `receipts-root`.
> - **Status.** Mainnet since Pectra/Fusaka (2025).

## 10.10 eth/70: receipts that no longer fit in one message

### 10.10.1 The problem

`Receipts` must contain the complete receipt list of each block, because only a complete list can be checked against
the header's `receipts-root`. Clients reject messages above about 10 MiB ("typically 10 MiB" in the spec; Geth uses
`maxMessageSize = 10 * 1024 * 1024`), because a message can only be validated after it has arrived in full.

How large can one block's receipts be? Logs dominate, and log data costs 8 gas per byte. EIP-7975 (Lange, Brouwer,
Rebuffo, June 2025) derives two numbers from this:

- one transaction is capped at 16,777,216 gas by EIP-7825, so it can produce at most 16,777,216 / 8 = 2,097,152 bytes
  = 2 MiB of log data;
- a whole block can do more: at a block gas limit of 10 MiB × 8 = 83,886,080 gas, "~83M", the `Receipts` message for
  one block "could exceed 10MiB".

At the 200 million gas that Glamsterdam targets (Sepolia went to 200M at its fork on 2026-10-06), the worst case is
200,000,000 / 8 = 25,000,000 bytes of log data, about 23.8 MiB in one block. Normal blocks are far smaller: a
measurement of 100 mainnet blocks in February 2026 found 212.13 KB of receipts per block on average and 534.66 KB at
most. The limit matters because an attacker or an unusual transaction can create the worst case. A client developer reported on 2026-02-16 that, according to a core developers' testing
call, blocks with too-large receipts broke networking in tests. One of the EIP authors wrote on 2025-11-28: "we need
this EIP to scale beyond 80M gas so it is somewhat urgent to get it launched in clients."

### 10.10.2 The change

eth/70 lets a server stop in the middle of a block's list and lets the client continue from there:

```text
GetReceipts (0x0f)
  eth/69: [request-id: P, [blockhash₁: B_32, blockhash₂: B_32, ...]]
  eth/70: [request-id: P, firstBlockReceiptIndex: P, [blockhash₁: B_32, ...]]
Receipts (0x10)
  eth/69: [request-id: P, [[receipt₁, receipt₂, ...], ...]]
  eth/70: [request-id: P, lastBlockIncomplete: {0,1},
          [[receipt₁, receipt₂, ...], ...]]
```

When `lastBlockIncomplete` is 1, the last list is cut, because sending it whole "would overflow a message size of
10MB". The client asks again with `firstBlockReceiptIndex` set to the number of receipts it already has; the server
omits the earlier ones from the first list.

A partial list cannot be checked against `receipts-root`. EIP-7975 therefore requires sanity checks on it: the total
number of receipts must equal the number of transactions; each receipt must be at most `gaslimit/8` bytes for its
transaction's gas limit; and the total size must not exceed what the block gas limit allows. When the last piece
arrives, the client checks the complete list against the root as usual.

> **Example.** Bob's node syncs receipts and asks Carol's node for blocks X and Y. X has 300 KB of receipts; Y is an
> extreme block with 23 MiB of logs in 900 receipts.
>
> ```text
> Bob                                                         Carol
>  |-- GetReceipts [id=7, 0, [X, Y]] ----------------------------->|
>  |<- Receipts [id=7, 1, [[X: all], [Y: 0..k-1]]] ----------------|  cut at
>  |                                                               |  10 MB
>  |-- GetReceipts [id=8, k, [Y]] -------------------------------->|
>  |<- Receipts [id=8, 1, [[Y: receipts k..m-1]]] -----------------|
>  |-- GetReceipts [id=9, m, [Y]] -------------------------------->|
>  |<- Receipts [id=9, 0, [[Y: receipts m..899]]] -----------------|  complete
> ```
>
> Bob checks X against its root at once. For Y he applies the sanity checks to each piece, keeps the pieces (more
> than 10 MB of not yet verified data, which EIP-7975 admits "cannot be avoided"), and checks the root when the third
> response completes the list.

> **Design decision: paginate receipts with a flag, not with proofs**
>
> - **The question.** How can a block's receipts cross several messages and still be verified? Decided in 2025-2026
>   (eth/70).
> - **The options.** (a) Keep complete lists and raise the message limit. (b) Paginate with a flag and sanity checks,
>   verify the root at the end. (c) Paginate and attach a Merkle range proof to each partial list, so every piece is
>   verified on arrival (proposed by a client developer on 2026-02-15: "reconstructing the trie and just attaching a
>   range proof there").
> - **The choice and the reason.** (b). One of the EIP authors replied (2026-02-15) that "the downside of attaching a
>   proof is that it slows down the delivery. The receipt trie is not stored by any client, it always has to be
>   reconstructed in memory for hashing", while the flag lets clients "use the same verifier that we use for all the
>   other block body constituents". The proposer of (c) agreed: "This is simpler and less viable for DoS."
> - **If we had chosen differently.** With (a), the limit protects memory: at 200M gas a node would need to accept
>   24 MiB messages from any peer before validating them, and the next gas increase would push the limit again. With
>   (c), every partial response costs the server a full rebuild of the block's receipt trie; the gain is that a lying
>   peer is caught after the first piece instead of after the last, so (c) would limit unverified buffering better.
> - **Status.** Mainnet since Geth v1.17.3 (2026-05-11), whose release notes say eth/70 "is now live on the
>   network": eth/70 needs no fork, so two peers that both offer it use it. The EIP itself is still in Last Call
>   (deadline 2026-11-01); the devp2p text was merged on 2026-03-30; Besu also implements it; it is listed among the
>   Glamsterdam networking EIPs.

One developer noted (2026-02-16) that receipts are "not strictly necessary" for snap sync and that, with history
expiry, "the demand to sync historical receipts will decrease significantly". eth/70 fixes a worst case that
normal operation rarely meets, but a protocol must not fail on its worst case.

## 10.11 eth/71: block access lists

**The problem.** The Amsterdam half of the Glamsterdam fork adds **block-level access lists (BALs)**, EIP-7928: for
each block, a list of every account and storage slot that execution touched, with the values after each change. BALs
let a client read state in parallel, execute transactions in parallel, and update state without executing at all.
During normal operation the consensus client hands the BAL to the execution client through the Engine API. A node
that syncs, or that needs the BAL of an older block, must get it from peers. Without wire support, "historical BALs
and peer-based sync" are impossible (EIP-8159).

**The change.** eth/71 (EIP-8159, Toni Wahrstätter, February 2026) adds a header field and a request pair:

```text
header (after Amsterdam):
  [..., requests-hash: B_32, block-access-list-hash: B_32]
        block-access-list-hash = keccak256(rlp(block_access_list))

GetBlockAccessLists (0x12): [request-id: P, [blockhash₁: B_32, ...]]
BlockAccessLists    (0x13): [request-id: P, [block-access-list₁, ...]]
```

The response is positional: element `i` answers hash `i`, and an unavailable BAL is the RLP empty string `0x80`. The
receiver hashes each BAL and compares it with the header. BALs exist only after the fork and only within the
retention period of EIP-7928. A BAL is a list of per-account entries, sorted by address, each with storage changes,
storage reads, balance, nonce and code changes; a `block-access-index` of 0 marks pre-execution system calls, 1 to n
the transactions, and n+1 post-execution calls and withdrawals (Chapter 12 shows how snap/2 applies them).

> **Design decision: BALs in their own messages**
>
> - **The question.** How should peers exchange BALs? Discussed from November 2025 to March 2026 (eth/71).
> - **The options.** (a) Do not serve BALs over `eth` at all; one client team said in 2025-11 that the "most logical
>   things for us is to not serve it over eth p2p, to not store it at all". (b) Put BALs into the block body, so that
>   `BlockBodies` carries them. (c) Separate request messages. (d) A request for only the state diff, without reads,
>   to save bytes.
> - **The choice and the reason.** (c). Against (a), another developer answered that "if it's not served over devp2p,
>   then BALs cannot be used for the removal of snap sync healing phase" (snap/2, Chapter 12). Against (b), EIP-8159
>   lists three reasons: size ("BALs average ~70 KiB"), optional retrieval ("Not all sync strategies require BALs"),
>   and a separate retention policy. Against (d), the EIP author judged it "not worth the complexity for saving a few
>   KiB over the wire".
> - **If we had chosen differently.** With (b), a node backfilling 100,000 bodies would also download about
>   100,000 × 70 KiB ≈ 6.7 GiB of BALs it may not need, and a node keeping full history of bodies would also have to
>   keep BALs forever. With (a), snap/2 could not exist and sync would keep its slow healing phase. With (c) the
>   protocol gains two messages, and BALs are now defined in two capabilities (eth/71 and snap/2), which some
>   developers questioned (Section 10.14).
> - **Status.** Specified: EIP-8159 Last Call; devp2p text merged 2026-06-04; implemented by several clients; listed
>   among the Glamsterdam networking EIPs. Its messages carry data only after Amsterdam, which is on the Sepolia
>   testnet (since 2026-10-06; the Hoodi fork was postponed) and not yet scheduled on mainnet (November 2026).

## 10.12 eth/72: cells instead of blobs

### 10.12.1 The problem

Since Dencun (March 2024) every execution node keeps every pending blob transaction in its **blob pool**, with all its
blobs. On the consensus layer, PeerDAS (Fusaka, December 2025) lets a node download only some columns of the blob
data. The execution layer had no such sampling. EIP-8070 reports that on Fusaka devnet 5 "the average bandwidth
consumption of the EL is ~4-5x that of the CL", dominated by the blob pool. Every increase of the blob count makes
this worse.

The design answer is the **sparse blob pool**: for each blob transaction, a node fetches the full blobs only with a
probability p (at least 0.15); otherwise it fetches only the **cells** it is responsible for. A cell is a 2,048-byte
piece of an erasure-extended blob: each 128 KiB blob is extended at rate 1/2 to 256 KiB, split into 128 cells, and any
64 cells are enough to rebuild it. Chapter 11 explains the roles, the probability and the attacks; Chapter 23 places
it in data availability. This section covers only the wire.

### 10.12.2 The change

eth/72 (EIP-8070, July 2026 in the devp2p text) changes two messages and adds two:

```text
NewPooledTransactionHashes (0x08):
  [txtypes: B, [txsize₁: P, ...], [txhash₁: B_32, ...], cells: B_16]

PooledTransactions (0x0a): [request-id: P, [tx₁, tx₂, ...]]
  type 3 entries: 0x03 || rlp([tx_payload_body, wrapper_version, [],
                               commitments, cell_proofs])

GetCells (0x14): [request-id: P, [txhash₁: B_32, ...], cells: B_16]
Cells    (0x15): [request-id: P, [txhash₁: B_32, ...],
                  [[cell₁: B_2048, cell₂: B_2048, ...], ...], cells: B_16]
```

- The **cell mask** `cells` is a 128-bit bitmap (16 bytes). In an announcement, a set bit `i` means: "for every blob of
  every blob transaction in this message, I hold cell `i`". All ones means the announcer has the full blobs.
- `PooledTransactions` no longer carries blobs for type 3. The `blobs` field is the empty list `0xc0` (EIP-8070 adds:
  "MUST NOT be encoded as the RLP empty byte string (`0x80`)"). Commitments and cell proofs still travel, because the
  receiver needs them to check each cell.
- `GetCells` applies one mask to all listed transactions; the specification recommends at most 64 hashes per request.
  `Cells` returns, per transaction, one group of cells in **blob-major order**: "the cell of blob `b` at the `i`-th
  index set in the bitmap is at position `b * popcount(cells) + i`" (devp2p PR #291, 2026-10-30). The response mask
  must be a subset of the requested mask; a peer that sends cells inconsistent with it "must be disconnected".

> **Example.** Bob's node is a sampler for a 2-blob transaction announced by Carol's node with an all-ones mask. Its
> consensus client has a validator attached and custodies 8 columns: 3, 17, 30, 64, 77, 90, 101, 120. Following EIP-8070, it adds one random extra
> column as "sampling noise", say 45, so its mask has 9 bits set:
>
> ```text
> set indices in order:  i = 0  1  2  3  4  5  6  7   8
> cell index:                3 17 30 45 64 77 90 101 120
> ```
>
> Carol's `Cells` response holds 2 × 9 = 18 cells for this transaction, 18 × 2,048 = 36,864 bytes. Cell 30 of blob 1
> is the set index i = 2, so it sits at position 1 × 9 + 2 = 11. A full fetch of the same transaction as blobs would
> be 2 × 131,072 = 262,144 bytes, about 7 times more.

### 10.12.3 What the format cannot say

One mask covers a whole message. EIP-8070 states the limit itself: "fully and partially available txs cannot be
announced together", and a node that sampled random columns cannot announce them, "only custody columns can be
consistently announced". The authors accepted this: a sender can split announcements into several messages, the
"per-message dispatch overhead is minimal (one uint64 request_id and one uint8 message_type)", and more expressive
designs (an array of masks, union types, run-length encoding) were judged not worth their complexity "at this time".
The same limit applies to `GetCells`: transactions that need different cells must go into different requests. eth/73
proposals start from here (Section 10.13).

Two smaller conflicts remain between the EIP and the devp2p text in November 2026. The EIP says a provider requests
with an "all-ones" mask; the devp2p text says "more than half of the total cell indices". The EIP fixes p = 0.15 and
requires the sampling-noise column; the devp2p text makes p a local value of at least `MIN_P` = 0.15 and does not
mention the noise column. For wire formats, follow the devp2p text; for behaviour, the EIP is more detailed.

**Rollout.** eth/72 changes the meaning of the blob pool, so peers on different versions must still cooperate. Geth's
design note (about 2026-03-30) proposes to "always full-fetch from eth/71 peers" and to announce to them only
transactions the node holds in full. EIP-8070 says it "does not strictly require a hard fork", but recommends deploying
it "within the context of a hard fork".

> **Status (November 2026).** EIP-8070 is in Last Call (deadline 2026-11-01). The devp2p text was merged on
> 2026-07-02 and Geth's implementation on 2026-07-15; other clients are implementing it. It ran on Glamsterdam devnets
> (optional on devnet 7) and is listed among the Glamsterdam networking EIPs, not among the EIPs scheduled for the
> fork. Glamsterdam itself has run on the Sepolia testnet since 6 October 2026 (its Hoodi fork was postponed); the sources do not say
> whether clients enable the sparse blob pool there. Status label: **Devnet** (Glamsterdam devnets); not in use on
> mainnet. Open: the request-ID layout (Section 10.6.3), the Engine API field that tells the execution client its
> custody columns, and the effect of replace-by-fee.

## 10.13 eth/73 and beyond: three proposals for one number

In November 2026 three different drafts call themselves eth/73. Two of them define nothing but wire messages; the
third changes the wire as a side effect of a larger change.

**EIP-8408, "eth/73 - Indexed Cell Requests"** (Vikram Bhattacharjee, Draft, 2026-09-01). It answers the limit of
Section 10.12.3. `GetCells` and `Cells` gain a second, "indexed" form; the RLP list length tells the forms apart:

```text
GetCells shared:  [request_id, [hash₀, hash₁, ...], cell_mask: B_16]
GetCells indexed: [request_id, [hash₀, hash₁, ...],
                  [mask₀: B_16, mask₁: B_16, ...], mask_ids: B]
```

`mask_ids` holds one byte per hash, an index into a table of distinct masks. Both lists are limited to 1-64 entries,
and masks must appear in order of first reference, so each mapping has one canonical encoding. A sender "MUST use the
shared form when all transaction hashes require the same mask". A table is smaller than one mask per hash when masks
repeat: 64 hashes with 3 distinct masks cost 3 × 17 + 64 + about 3 bytes of prefixes, about 118 bytes, against
64 × 17 = 1,088 bytes for a parallel mask array. The authors are frank about the evidence: "In one corrected
sparse-node observation, 92 scheduling batches contained zero fragmented batches", so the EIP is "a draft for
evaluating a conditional optimization, not a claim that current network traffic requires a new protocol version". It
also notes a privacy cost: per-transaction masks "reveal more information about a requester's missing data".

**EIP-8437, "eth/73 - Proof wrapper propagation"** (Harvey-Hill, Ankushin, Arto; Draft, EIPs pull request #12423,
2026-10-05). It serves a different future: EIP-8288, in which post-quantum transaction signatures and proofs are
separated from the transactions and aggregated in the mempool into "proof wrappers". Three new messages announce
(1-64 entries) and fetch (1-32 hashes per request) them:

```text
NewProofWrapperHashes (0x16): [[mode, length, hash, deps-hash, txs-hash], ...]
GetProofWrappers      (0x17): [request-id: P, compact: P, [hash₀: B_32, ...]]
ProofWrappers         (0x18): [request-id: P, [[hash₀: B_32, wrapper₀], ...]]
```

Its text says "the protocol version and new message IDs are provisional" and that clients should advertise it "once
EIP-8288 is scheduled".

**EIP-8479, "Post-Quantum PeerDAS and Variable-Size Blobs"** (Risitano, Coratger, Wambsgans, Wagner; Draft, EIPs pull
request #12604, 2026-10-26). It replaces KZG commitments by hash-based Merkle commitments (Chapter 36). Its section
on the sparse blob pool says "This EIP introduces `eth/73`, extending the EIP-8070 `eth/72` protocol": `GetCells`
keeps its form, but `Cells` returns cells of variable size together with Merkle authentication paths instead of
fixed 2,048-byte cells checked against KZG proofs.

A fourth draft, **EIP-8498, "eth/74 - Dependency Proof Exchange"** (Wahrstätter, Coratger, Buterin; pull request
#12551, opened 2026-10-20; an earlier revision was titled "STARK Proof Exchange"), adds `GetDependencyProofs (0x19)`
and `DependencyProofs (0x1a)` for the block-level recursive proof of EIP-8288,
and declares `requires: 8288, 8408`, so it assumes EIP-8408 is eth/73. Its message IDs leave `0x16`-`0x18` free for
EIP-8437. The ID ranges are coordinated; the version number is not.

Two more drafts change announcements without a number yet. EIP-8077 ("eth/XX", Considered for Inclusion for Hegotá)
adds the sender address and nonce of each announced transaction, so that a fetcher can schedule around nonce gaps.
EIP-8094 ("eth/vhash") would send blob transactions without sidecars and fetch blobs by versioned hash, so that a
fee replacement does not resend unchanged blobs; it was Declined for Inclusion in Hegotá.

> **Status (November 2026).** eth/73 has no agreed content. EIP-8408 is a merged Draft (**Specified**); EIP-8437 and
> EIP-8479 are Drafts in unmerged pull requests (**Proposed**); eth/74 (EIP-8498) is also an unmerged Draft. Which one
> becomes eth/73 depends on things the sources do not settle: whether measurements show fragmented cell requests in
> practice (for 8408), whether EIP-8288 is scheduled (for 8437 and 8498), and whether post-quantum data availability
> is scheduled (for 8479).

## 10.14 Companion capabilities: `snap` and the retired ones

`eth` is not alone on a connection. Other capabilities share the RLPx session and the message-ID space.

**`snap`** (snap/1 November 2020; snap/2 EIP-8189, devp2p text merged 2026-07-01) serves state for sync. Its
specification calls it a "dependent satellite" of `eth`: "to run `snap`, you need to run `eth` too". It has no
handshake of its own; it relies on the `eth` `Status` for chain and fork checks. Its messages are:

Table 10.1 - `snap` messages (snap/2, devp2p master, November 2026)

| ID | Message | In snap/1 | In snap/2 |
|---|---|---|---|
| `0x00`/`0x01` | `GetAccountRange` / `AccountRange` | yes | yes |
| `0x02`/`0x03` | `GetStorageRanges` / `StorageRanges` | yes | yes |
| `0x04`/`0x05` | `GetByteCodes` / `ByteCodes` | yes | yes |
| `0x06`/`0x07` | `GetTrieNodes` / `TrieNodes` (trie nodes by path, for "healing") | yes | removed, IDs reserved |
| `0x08`/`0x09` | `GetBlockAccessLists [reqID, hashes, bytes]` / `BlockAccessLists` | no | yes |

snap/2 replaces trie healing by applying BALs to a downloaded flat state; Chapter 12 explains both algorithms. Two wire
decisions of snap/2 belong here. First, it defines its own BAL messages instead of reusing eth/71's, "following the
'sync primitives belong in satellite protocols' philosophy", as its author put it; a client developer questioned the
duplication. Second, the new messages got new IDs (`0x08`/`0x09`) rather than the freed `0x06`/`0x07`, because, as a
Besu developer argued, "aliasing message IDs across versions is more error prone, whereas gaps are operationally
harmless and ID space is abundant". snap/2 is not tied to a fork; clients roll it out on their own schedules.

**Retired capabilities.**

- **`les`** (Light Ethereum Subprotocol, les/1 to les/4): servers answered light clients, with buffer-based flow
  control and, from 2021, payment ideas. Few nodes served it, and after the Merge an execution-layer light client
  cannot follow the head without the consensus layer. Geth removed it on 2023-11-23 (PR #28586): "Since the merge the
  light client has been broken and it is hard to maintain it alongside the normal client."
- **`pip`** (Parity Light Protocol): a `les` variant of the Parity client; it disappeared with OpenEthereum.
- **`wit/0`** (Trinity, October 2020): `GetBlockWitnessHashes`/`BlockWitnessHashes`, the hashes of the trie nodes a
  block reads, for "beam sync". The hashes cannot be checked before the block is executed; Trinity was discontinued.
- **`shh`** (Whisper) and **`bzz`** (Swarm): messaging and storage capabilities of the early "world computer" vision.
  Geth removed Whisper on 2020-09-08; Swarm moved to its own network.

> **Design decision: one growing `eth` versus many small capabilities**
>
> - **The question.** When a new feature needs messages, should it extend `eth` with a new version, or become its own
>   capability? Decided case by case since 2015; debated explicitly in 2026.
> - **The options.** (a) One linear `eth` version sequence, each version containing all previous features. (b) Separate
>   capabilities per feature (`snap`, `les`, the proposed `etha`), each negotiated independently. (c) Feature flags
>   inside `eth` ("partial receipts on/off, BALs on/off, sparse blobpool on/off").
> - **The choice and the reason.** A mix. Features that every full node needs went into (a): announcements, request
>   IDs, history ranges, receipt pagination, BALs, cells. Features that depend on a client's storage design or serve a
>   minority went into (b): `snap` because "it relies on the availability of a *snapshot* acceleration structure" and
>   "keeping `snap` as a separate protocol permits every client to decide to pursue it or not" (`snap.md`); `les`
>   because few nodes serve it. In April 2026 a client developer proposed (c): EIP-8070 was written before eth/71, "so
>   based on introductions EIP-8070 should be eth/71... it feels like 'protocol capabilities' active or not would be
>   better here", adding "(But of course this somewhat blow up the complexity...)". Linear versions were kept, so
>   EIP-8070 requires EIP-8159.
> - **If we had chosen differently.** With (c), a peer would have to describe a combination of flags; three binary
>   features already give 2³ = 8 combinations that every client must test against each other, instead of 4 linear
>   versions (eth/69 to eth/72). With (b) for everything, each small feature would need its own handshake or
>   dependence rules, and a session would carry many capabilities. The cost of (a) is visible today: an unrelated
>   feature cannot ship before the one ahead of it in the sequence, and three unrelated proposals now compete for the
>   number eth/73 (Section 10.13). The cost of (b) is visible in `les`: separate capabilities can die quietly when
>   nobody serves them.
> - **Status.** Linear `eth` plus satellite `snap` on mainnet; `etha` (EIP-7801) Draft; feature flags not proposed as
>   an EIP.

## 10.15 The complete picture

### 10.15.1 Every message of eth/72

Table 10.2 is the full message catalogue of the current specification. "Kind" says whether a message is a request,
a response, or a push that nobody answers. The soft limits are the recommendations of `caps/eth.md`; the hard limit
for any message is 16 MiB of uncompressed data in RLPx ("should be rejected", `rlpx.md`) and typically 10 MiB in
clients.

Table 10.2 - The `eth` messages in eth/72 (devp2p master, November 2026)

| ID | Message | Encoding | Kind | Added / last changed | Soft limit |
|---|---|---|---|---|---|
| `0x00` | `Status` | `[vsn, networkid, genesis: B_32, forkid, earliest, latest, latestHash: B_32]` | handshake | first versions / eth/69 | - |
| `0x01` | `NewBlockHashes` | `[[blockhash: B_32, number], ...]` | push | eth/62 / deprecated at the Merge | - |
| `0x02` | `Transactions` | `[tx₁, tx₂, ...]` | push | first versions / typed txs 2021 | - |
| `0x03` | `GetBlockHeaders` | `[request-id, [startblock: {P, B_32}, limit, skip, reverse: {0,1}]]` | request | eth/62 / eth/66 | - |
| `0x04` | `BlockHeaders` | `[request-id, [header₁, ...]]` | response | eth/62 / eth/66 | 2 MiB |
| `0x05` | `GetBlockBodies` | `[request-id, [blockhash₁: B_32, ...]]` | request | eth/62 / eth/66 | - |
| `0x06` | `BlockBodies` | `[request-id, [[transactions, ommers, withdrawals], ...]]` | response | eth/62 / withdrawals 2023 | 2 MiB |
| `0x07` | `NewBlock` | `[block, td]` | push | first versions / deprecated at the Merge | - |
| `0x08` | `NewPooledTransactionHashes` | `[txtypes: B, [txsize, ...], [txhash: B_32, ...], cells: B_16]` | push | eth/65 / eth/72 | 4,096 items (~150 KiB) |
| `0x09` | `GetPooledTransactions` | `[request-id, [txhash: B_32, ...]]` | request | eth/65 / eth/66 | 256 hashes (8 KiB) |
| `0x0a` | `PooledTransactions` | `[request-id, [tx₁, ...]]`, type 3 without blobs | response | eth/65 / eth/72 | - |
| `0x0b`-`0x0e` | (unused; `0x0d`/`0x0e` were `GetNodeData`/`NodeData`) | - | - | removed in eth/67 | - |
| `0x0f` | `GetReceipts` | `[request-id, firstBlockReceiptIndex, [blockhash: B_32, ...]]` | request | eth/63 / eth/70 | - |
| `0x10` | `Receipts` | `[request-id, lastBlockIncomplete: {0,1}, [[receipt, ...], ...]]` | response | eth/63 / eth/70 | 2 MiB |
| `0x11` | `BlockRangeUpdate` | `[earliest, latest, latestHash: B_32]` | push | eth/69 | - |
| `0x12` | `GetBlockAccessLists` | `[request-id, [blockhash: B_32, ...]]` | request | eth/71 | - |
| `0x13` | `BlockAccessLists` | `[request-id, [bal₁, ...]]`, `0x80` if unavailable | response | eth/71 | 2 MiB |
| `0x14` | `GetCells` | `[request-id, [txhash: B_32, ...], cells: B_16]` | request | eth/72 | 64 hashes |
| `0x15` | `Cells` | `[request-id, [txhash: B_32, ...], [[cell: B_2048, ...], ...], cells: B_16]` | response | eth/72 | 2 MiB |

Integers without a type are `P`. Twenty-two IDs, of which four are unused and two deprecated: sixteen messages do real
work in November 2026.

### 10.15.2 The versions as decisions

Table 10.3 - `eth` versions, the problem each solved, and status (November 2026)

| Version | Year | EIP | Change | Problem it solved | Status |
|---|---|---|---|---|---|
| eth/61 | 2015 | - | ascending hash download | unverifiable backward hash chains | Abandoned |
| eth/62 | 2015 | - | headers and bodies | verify headers before bodies; parallel fetch | Mainnet (messages live on) |
| eth/63 | 2016 | - | node data, receipts | fast sync without execution | Mainnet (receipts live on) |
| eth/64 | 2019 | 2364 | fork ID in `Status` | incompatible peers found too late | Mainnet |
| eth/65 | 2020 | 2464 | announce and fetch transactions | each transaction crossed every link | Mainnet |
| (eth/65) | 2021 | 2976 | typed transactions, no bump | a version per transaction type | Mainnet |
| eth/66 | 2021 | 2481 | request IDs | ambiguous responses | Mainnet |
| eth/67 | 2022 | 4938 | remove `GetNodeData` | storage layouts that cannot serve it | Mainnet |
| (eth/67) | 2022 | 3675 | block messages deprecated | unvalidatable block gossip after the Merge | Mainnet |
| eth/68 | 2022 | 5793 | types and sizes in announcements | blind fetching of large transactions | Mainnet until 2026; Geth dropped it 2026-02-28 |
| eth/69 | 2025 | 7642 | history range, no `td`, no bloom | history expiry; dead fields | Mainnet (required since Fusaka) |
| eth/70 | 2025-26 | 7975 | paginated receipts | receipts above 10 MiB at high gas limits | Mainnet since Geth v1.17.3 (2026-05-11); EIP in Last Call |
| eth/71 | 2026 | 8159 | block access lists | BALs needed for sync | Specified (Last Call); data after Amsterdam |
| eth/72 | 2026 | 8070 | cell masks, `GetCells`/`Cells` | full blob replication in the EL | Devnet (Glamsterdam devnets) |
| eth/73 | - | 8408, 8437 or 8479 | indexed masks, proof wrappers, or Merkle-authenticated cells | fragmented cell requests; PQ proofs; PQ data availability | Specified (8408) / Proposed (8437, 8479): three competing Drafts |

## 10.16 What changes in the post-quantum era

The `eth` protocol itself contains almost no public-key cryptography. Peer authentication happens below it, in the
RLPx handshake with secp256k1 keys (Chapter 9); that layer is the part a quantum computer breaks first, and Chapter 34
treats its replacement. The fork ID is a CRC32 checksum with no security role. Block, transaction and BAL identifiers
are Keccak-256 hashes, which Grover's algorithm weakens only modestly (Chapter 25).

What breaks is the content that `eth` carries:

- **Transaction signatures.** Every pool rule of Section 10.5 assumes that the sender "can be determined from their
  signature", today an ECDSA signature on secp256k1. Shor's algorithm breaks it.
- **Blob commitments and proofs.** `PooledTransactions` carries KZG commitments and cell proofs, and every cell in
  `Cells` is checked against them. KZG uses pairings on BLS12-381; it is not post-quantum. EIP-8479 (a draft for
  post-quantum data availability, Chapter 36) would change what travels with each cell.

The size problem is easy to compute. The post-quantum signature that the transaction track currently prefers,
leanSPHINCS, is 7,740 bytes (Chapter 26). By our own arithmetic, not a published analysis: a single-signature
transaction then exceeds Geth's 4,096-byte push threshold, so under today's rules every such transaction would be
announced only and fetched with an extra round trip; and the fetcher's 128 KiB request cap would hold at most
131,072 / 7,740 ≈ 16 such transactions per request, where today it holds hundreds of small ones.

The drafts of Section 10.13 show the direction the protocol is taking instead. EIP-8288 separates signatures and
proofs from transactions and aggregates them in the mempool; EIP-8437 (eth/73 candidate) adds messages to announce and
fetch the aggregated proof wrappers, and EIP-8498 (eth/74) adds messages to fetch the block-level proof. The
pattern of eth/65, eth/68 and eth/72 repeats: when an object becomes large, the protocol stops pushing it and gives it
its own announce-and-fetch messages. Chapter 35 follows this thread.

## Summary

- The `eth` protocol is chosen per connection: both peers list capabilities in `Hello`, and the highest shared version
  wins, so a new version is a software release that needs neither a hard fork nor a coordinated switch.
- Message IDs of all capabilities share one space on an RLPx connection, starting at `0x10` in alphabetical order of
  capability names; eth/72 occupies 22 IDs, so `snap` starts at `0x26` on an eth/72 connection.
- `Status` checks network ID, genesis and the EIP-2124 fork ID before any other message, so that nodes with
  incompatible fork rules separate at once; since eth/69 it also announces the range of blocks the node serves.
- eth/65 replaced full broadcast of transactions by a √N push plus hash announcements, because full broadcast sent
  every transaction over every link; eth/68 added types and sizes so that large and blob transactions could be
  announced only.
- eth/66 added request IDs because responses without them were ambiguous; later messages do not all follow the
  nested layout of EIP-2481, which in 2026 split implementations of `GetCells`.
- eth/67 removed `GetNodeData` because clients with flat or path-based storage could not serve it, and the Merge
  deprecated `NewBlock` and `NewBlockHashes` without a version change because execution clients can no longer validate
  blocks alone.
- eth/69 removed total difficulty and receipt blooms, saving hundreds of gigabytes per full receipt sync, and eth/70
  paginated receipts because one block's receipts can exceed 10 MiB above about 83 million gas.
- eth/70 is in mainnet use between clients that offer it (Geth since May 2026). eth/71 serves block access lists in
  their own messages, and eth/72 replaces blob transfer in the pool by cell requests with 128-bit masks; both are
  specified and implemented in Geth, but their content is not in mainnet use in November 2026.
- eth/73 has three competing Draft definitions (indexed cell masks, EIP-8408; post-quantum proof wrappers, EIP-8437;
  Merkle-authenticated cells, EIP-8479), a direct cost of keeping one linear version sequence instead of feature
  capabilities.

## Check yourself

1. A node offers `eth/68`, `eth/69`, `eth/70` and `snap/1`; its peer offers `eth/69` to `eth/72` and `snap/1`,
   `snap/2`. Which versions run, and at which connection ID does the `snap` capability start?
2. Why did eth/64 put the fork ID into `Status` although the same value is already in the ENR?
3. Compute the bytes a node with 30 peers sends for one new 400-byte transaction, (a) before eth/65 and (b) with a
   √N push and 33-byte announcements. Assume no peer has it.
4. What would go wrong if `Cells` responses were not required to keep the mask a subset of the request's mask?
5. A peer sends `BlockRangeUpdate [100, 50, h]`. What should the receiver do, and why?
6. At what block gas limit can one block's log data exceed 10 MiB, and why does eth/70 not attach Merkle proofs to
   partial receipt lists?
7. Why are `NewBlock` and `NewBlockHashes` still in the eth/72 table?
8. Why is the wire format of a receipt in eth/69 different from its consensus encoding, and what must the receiver do
   before checking `receipts-root`?

### Answers

1. `eth/70` (highest shared) and `snap/1`. eth/70 uses 18 IDs, so `eth` occupies `0x10`-`0x21` and `snap` starts at
   `0x10` + 18 = `0x22`.
2. Discovery is "fuzzy": records can be stale, ENR support was not mandatory in 2019, and peers found through DNS
   lists or other paths are not filtered by discovery. The handshake is the last reliable point before a peer slot is
   given away.
3. (a) 30 × 400 = 12,000 bytes. (b) ⌈√30⌉ = 6 pushes, 6 × 400 = 2,400 bytes, plus 24 × 33 = 792 bytes of
   announcements: 3,192 bytes, about 3.8 times less.
4. The requester could receive cells it did not ask for and cannot map them to its sampling plan; it would spend
   download bandwidth and verification work on unrequested data. The rule lets it disconnect such a peer at once.
5. Disconnect the peer: the spec says "If `earliest > latest`, the peer should be disconnected." The update is
   internally inconsistent, so the peer is faulty or malicious.
6. Log data costs 8 gas per byte, so 10 MiB × 8 = 83,886,080 gas, about 83 million. Proofs would force the server to
   rebuild the receipt trie for every partial response, because no client stores it, and would need a special
   verifier; the flag plus sanity checks reuses the normal root check at the end.
7. They were deprecated at the Merge without a new version, and the codes "stay assigned"; a removal planned for
   eth/69 was dropped in December 2024. Peers that keep sending them should be disconnected.
8. eth/69 drops the 256-byte bloom and the opaque typed-receipt wrapping, sending a flat four-field list. The receiver
   recomputes the blooms and rebuilds the consensus encoding, then computes the receipt trie root and compares it with
   the header.

## Terms introduced

- **`eth` protocol (Ethereum Wire Protocol)** - the devp2p capability through which execution clients exchange chain
  data and pending transactions; specified in `caps/eth.md`.
- **Capability** - an application protocol name and version (for example `eth/72`) listed in the RLPx `Hello`
  message; peers run the highest version both list.
- **Shared capability** - a capability name and version listed by both peers of a connection.
- **Message ID offset** - the start of a capability's block of message IDs on a connection, from `0x10` upward in
  alphabetical order of the shared capabilities.
- **`Status`** - the first `eth` message; carries version, network ID, genesis hash, fork ID and the served block range.
- **Network ID** - an integer in `Status` that names the network (1 for mainnet); not necessarily equal to the chain ID.
- **Fork identifier (fork ID)** - the EIP-2124 pair of a CRC32 checksum over genesis and past forks and the next known
  fork, used to reject peers with incompatible rules.
- **Total difficulty (`td`)** - the sum of proof-of-work difficulties up to a block; removed from `Status` in eth/69.
- **Two-tier propagation** - pushing full objects to about √N peers and announcing hashes to the rest.
- **Transaction announcement** - a `NewPooledTransactionHashes` message: hashes, types, sizes and, since eth/72, a cell
  mask, without transaction bodies.
- **Typed transaction** - a transaction encoded as `tx-type || tx-data` (EIP-2718), carried by `eth` as opaque bytes.
- **Request ID** - a 64-bit integer chosen by the requester and copied into the response (eth/66).
- **Fast sync** - a sync method that downloads the state trie node by node with `GetNodeData` instead of executing all
  blocks; obsolete.
- **Receipt bloom** - a 256-byte bloom filter summarising a receipt's log addresses and topics; recomputable, not sent
  since eth/69.
- **Served block range** - the `earliest`, `latest`, `latestHash` triple in `Status` and `BlockRangeUpdate`, telling
  peers which bodies and receipts a node can serve.
- **Partial receipt list** - a block's receipt list split across `Receipts` messages with `lastBlockIncomplete` and
  `firstBlockReceiptIndex` (eth/70).
- **Block-level access list (BAL)** - the EIP-7928 per-block list of accessed accounts and storage with post-values;
  exchanged with `GetBlockAccessLists`/`BlockAccessLists` (eth/71).
- **Cell** - a 2,048-byte piece of an erasure-extended blob; a blob has 128 cells, any 64 of which rebuild it.
- **Cell mask** - a 128-bit bitmap (`B_16`) of cell indices, applying to every blob of every blob transaction in an
  `eth/72` message.
- **Blob-major order** - the order of cells in a `Cells` group: all selected cells of blob 0, then of blob 1, and so on.
- **Satellite capability** - a capability, such as `snap`, that can only run next to `eth` and relies on its handshake.

## Sources and further reading

**Specifications**

- `ethereum/devp2p`, `caps/eth.md` - https://github.com/ethereum/devp2p/blob/master/caps/eth.md - the authoritative
  wire formats of eth/72, the transaction and cell exchange rules, and the change log back to the PoC versions.
- `ethereum/devp2p`, `caps/snap.md` - https://github.com/ethereum/devp2p/blob/master/caps/snap.md - the satellite
  rationale and the snap/1 and snap/2 messages.
- `ethereum/devp2p`, `rlpx.md` (local copy `sources/_clones/devp2p/rlpx.md`) - the capability-sharing and message-ID
  rules of Section 10.2.
- go-ethereum `eth/protocols/eth/protocol.go` -
  https://github.com/ethereum/go-ethereum/blob/master/eth/protocols/eth/protocol.go - supported versions and
  `protocolLengths` (read on 2026-11-18).

**EIPs, in version order**

- EIP-2124, fork identifier - https://eips.ethereum.org/EIPS/eip-2124 - computation and validation rules.
- EIP-2364, eth/64 - https://eips.ethereum.org/EIPS/eip-2364 - why the fork ID is in the handshake as well.
- EIP-2464, eth/65 - https://eips.ethereum.org/EIPS/eip-2464 - the case for announce-then-fetch, with its Q&A.
- EIP-2976, typed transactions over gossip - https://eips.ethereum.org/EIPS/eip-2976 - why types need no new version.
- EIP-2481, eth/66 - https://eips.ethereum.org/EIPS/eip-2481 - request IDs and the nesting rule.
- EIP-4938, eth/67 - https://eips.ethereum.org/EIPS/eip-4938 - removing `GetNodeData`.
- EIP-3675, the Merge - https://eips.ethereum.org/EIPS/eip-3675 - the network rules for block messages.
- EIP-5793, eth/68 - https://eips.ethereum.org/EIPS/eip-5793 - types and sizes in announcements.
- EIP-4844, blob transactions - https://eips.ethereum.org/EIPS/eip-4844 - the announce-only rule for blobs.
- EIP-7642, eth/69 - https://eips.ethereum.org/EIPS/eip-7642 - history range, `td` and bloom removal.
- EIP-7975, eth/70 - https://eips.ethereum.org/EIPS/eip-7975 - receipt pagination and its sanity checks.
- EIP-8159, eth/71 - https://eips.ethereum.org/EIPS/eip-8159 - BAL exchange and why BALs are not in bodies.
- EIP-8070, eth/72 - https://eips.ethereum.org/EIPS/eip-8070 - sparse blob pool; read "devp2p message schema choices".
- EIP-8189, snap/2 - https://eips.ethereum.org/EIPS/eip-8189 - BAL-based healing.
- EIP-8408, eth/73 indexed cell requests (Draft; `sources/_clones/EIPs/EIPS/eip-8408.md`) - an honest example of an
  EIP that states its own weak evidence.
- EIP-8437, eth/73 proof wrapper propagation (Draft) - https://github.com/ethereum/EIPs/pull/12423 - the competing
  eth/73; discussion at https://ethereum-magicians.org/t/eip-8437-eth-73-proof-wrapper-propagation/29934.
- EIP-8498, eth/74 dependency proof exchange (Draft, EIPs pull request #12551; `sources/raw/el-networking/eips/prs/`).
- EIP-8479, post-quantum PeerDAS (Draft, EIPs pull request #12604; `sources/raw/el-networking/eips/prs/`) - the
  third eth/73, with Merkle-authenticated `Cells`.
- EIP-7542, EIP-7639 and EIP-7801 (`sources/_clones/EIPs/EIPS/`) - the alternatives to eth/69's history range.

**Discussions**

- EIP-8070 discussion thread - https://ethereum-magicians.org/t/eip-8070-sparse-blobpool/26023 - includes the
  2026-11-05 report on the `GetCells` request-ID layout split.
- Eth R&D Discord, `#el-networking` and `#block-access-lists` (archive in `sources/discord/archive/`), summarised in
  `sources/notes/discord-el-networking-blobs-slots.md` - the eth/69 to eth/73 debates quoted in this chapter.

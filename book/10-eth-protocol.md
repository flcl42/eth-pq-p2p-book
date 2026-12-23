# Chapter 10. The `eth` protocol, version by version

> **In one paragraph.** Once two execution clients have an encrypted RLPx connection, they need a common language for
> the chain itself: who are you, which chain do you follow, give me these headers, here is a new transaction. That
> language is the `eth` protocol. Its version number has changed twelve times since 2015, each time to answer a
> concrete problem, from wasted bandwidth to blobs too large for every node to hold. This chapter walks through the
> versions as decisions, gives the message table of eth/72 and the drafts queued as eth/73 to eth/76, and ends with
> the complete list of 79 measures, from the specifications and five clients, that protect a node speaking `eth`
> against denial of service. Chapter 11 uses these messages to build the transaction pool, and Chapter 12 to
> synchronise a node.

**You need:** Chapter 3 (RLP), Chapter 4 (Sybil and eclipse attacks, for Section 10.17), Chapter 8 (the fork ID and
the `eth` ENR entry), Chapter 9 (RLPx, the `Hello` message, capability negotiation and disconnect reasons). **You will
meet again:** Chapter 11 (transaction and blob propagation, and the fetcher behind the measures of Section 10.17.6),
Chapter 12 (sync and history), Chapter 13 (the Merge and the Engine API), Chapter 23 (blobs and data availability),
Chapter 24 (attacks, privacy and measurement), Chapter 39 (post-quantum transactions on the execution-layer network).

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

This is the `eth` protocol, also called the **Ethereum Wire Protocol**. Its specification is the file `execution/eth.md`
in the `ethereum/network-specs` repository. Until December 2026 the repository was called `ethereum/devp2p` and the
file `caps/eth.md`; this chapter still says "the devp2p text" for this document, and "devp2p PR" for the repository's
pull requests, whose numbers did not change. The files `rlpx.md` (now `transport/rlpx.md`) and `snap.md` (now
`execution/snap.md`) are cited by name. On 23 December 2026 `eth.md` says: "The current protocol version is **eth/72**."

The hard part is not designing such a protocol once. The hard part is changing it. Ethereum has seven
independent execution clients (Geth, Nethermind, Besu, Erigon, Reth, Nimbus EL, Ethrex). They release on their own
schedules. Operators upgrade late. No single person can order all nodes to switch on a given day, and a network
upgrade (a hard fork) is a heavy, slow event that core developers do not want to spend on a message format. Yet the
chain under the protocol changes every year: new transaction types, new header fields, the end of mining, blobs, new
gas limits.

The rest of this chapter is the story of how `eth` went from eth/60 to eth/72 under these conditions. We first look at
the mechanism that makes change possible at all (Section 10.2), then at the handshake (Section 10.3), then at each
version as a decision: the problem, the change, and what it made possible or removed.

## 10.2 How a version is chosen

### 10.2.1 Capabilities in `Hello`

Chapter 9 explained that the RLPx `Hello` message lists the node's **capabilities**. A capability is an application
protocol name plus a version number, for example `eth/72` or `snap/2`. A node lists every version it implements. On
23 December 2026 the Geth master branch lists the `eth` versions 72, 71, 70 and 69 (file
`eth/protocols/eth/protocol.go`, `ProtocolVersions = []uint{ETH72, ETH71, ETH70, ETH69}`).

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

1. `vsn` differs from the negotiated version - in some clients only. Geth and reth require equality, Erigon checks a
   range but passes the negotiated version as both of its ends (so equality in effect), Nethermind ignores the field on
   purpose and uses the negotiated version for every decision, and no such check was found in Besu (measure A4 in
   Section 10.17.1, at the commits of November 2026);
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

```mermaid
sequenceDiagram
    participant Lis as Lisbon (eth/72)
    participant Fra as Frankfurt (eth/72)
    Note over Lis,Fra: RLPx handshake, Hello (shared: eth/72, snap/2)
    Lis->>Fra: Status [72, 1, 0xd4e5..8fa3, forkid, E, L, H]
    Fra->>Lis: Status [72, 1, 0xd4e5..8fa3, forkid, E', L', H']
    Note over Lis,Fra: each side checks vsn, network, genesis, fork ID
    Note over Lis,Fra: session active: any eth message
    Lis->>Fra: NewPooledTransactionHashes
    Fra->>Lis: GetPooledTransactions [request-id, hashes]
```

(`0xd4e5..8fa3` abbreviates the mainnet genesis hash.) Time runs from top to bottom. The two `Status` messages are
the first `eth` messages on the connection, and only after them may other `eth` messages follow.

> **Design decision: the fork ID in the `eth` handshake**
>
> - **The question.** How do two nodes find out, before they waste resources, that they follow different fork rules?
>   Decided in 2019 for eth/64 (EIP-2364, building on EIP-2124).
> - **The options.** (a) Keep the old check of network ID and genesis hash only. (b) Put the fork ID only in discovery
>   (the `eth` entry of the ENR, Chapter 8). (c) Put it in the `eth` handshake as well. (d) Send the full list of forks
>   or a cryptographic hash of it.
> - **The choice and the reason.** (c). Discovery filtering is cheaper, because it avoids a TCP connection and an RLPx
>   handshake. But the authors of EIP-2364 (Péter Szilágyi and Tim Beiko) argued that "discovery is a bit fuzzy":
>   records can be stale, ENR support was not mandatory in 2019, and peers found through DNS lists or other means still
>   need a filter. Against (d), EIP-2124 keeps the identifier at 4 bytes (a CRC32, not a cryptographic hash, because
>   "nodes can lie at any time") so that it fits in the 300 bytes that discovery allows for all ENR entries, and it
>   announces only the next fork, because future forks can be postponed.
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
against the `txs-root` and `ommers-hash` of its header. The `skip` field of `GetBlockHeaders`, the number of blocks left
out between two returned headers, lets a node fetch a sparse "skeleton" of headers from one peer and fill the gaps from
others. `NewBlockHashes` gained block numbers, and the block number left `Status` again.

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
> The push set is a client choice, not part of the protocol: reth and Besu round √50 to 7 peers, Nethermind pushes
> relayed transactions to nobody, and Erigon pushes them to 3 peers (Section 10.17.5, measure E2).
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
>   transactions and, in Geth since 2023, any transaction larger than 4,096 bytes are announced only (Nethermind and
>   Erigon copied the 4 KiB rule; reth and Besu did not, Section 10.17.5).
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
2023 also stopped pushing any transaction larger than 4,096 bytes (PR #27618), a client rule that Nethermind and
Erigon later copied. On the receiving side, the fetchers of Geth and reth cap each request at 128 KiB, about one blob
transaction at a time (Chapter 11); other clients use other caps (Section 10.17.6, measure F3).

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
whose pooled form carries a wrapper that the consensus encoding does not, is the subject of a devp2p pull
request (#281) that is still open on 23 December 2026.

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
> read the exact layout in `execution/eth.md`. When an EIP and the devp2p text disagree on a wire format, clients have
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
> - **If we had chosen differently.** With (a), a syncing node cannot know in advance which peers will answer; it learns
>   by failed requests, one peer at a time, and the message stays in every client's code. With (b), every client pays
>   for a second index of hundreds of millions of trie nodes only to serve a sync method that the benchmark in the
>   snap/1 text of `snap.md` showed to be about five times slower (10 h 50 min against 2 h 6 min at block 11,177,000).
>   The honest cost of (c): a node that implements only `eth` can no longer sync state at all; state sync now depends on
>   a second capability.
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
version was created for this change, and the message codes stay assigned." eth/72 still lists both
messages with the note "deprecated", and since devp2p PR #280 (2026-08-27) the text says "Peers that keep sending it
should be disconnected." The section on block propagation in the spec starts with a warning that it "only applies to
PoW and PoA (clique) networks". The clients apply these rules in four ways: Geth disconnects at the first such message,
Nethermind and Besu discard them and disconnect once a finalized block is known, Erigon disconnects on eth/69 and later,
and reth ignores them without disconnecting (Section 10.17.9, measure I1).

> **Design decision: deprecate block propagation without a version bump**
>
> - **The question.** How should `eth` stop carrying blocks at the Merge? Decided in 2021-2022 (EIP-3675); revisited in
>   2024 during the eth/69 work.
> - **The options.** (a) A new `eth` version without `0x01` and `0x07`, required at the Merge. (b) Keep the version,
>   deprecate the messages by rule, keep the codes assigned. (c) Remove them later in an unrelated version.
> - **The choice and the reason.** (b). The Merge was already the largest coordinated change in Ethereum's history; a
>   behaviour rule needed no wire coordination at the fork, and old and new nodes could keep their connections. Early
>   drafts of EIP-7642 (eth/69) planned (c), but the removal was dropped on 2024-12-20 ("don't remove
>   NewBlock(Hashes)"), so eth/69 changed only what its own problem required.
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
32 × 12 s = 384 s, about 6.4 minutes. The devp2p text recommends "about once every two minutes". Implementers
should follow the devp2p frequency. (Until December 2026 the devp2p text also wrote the range condition backwards, as
`earliest >= b >= latest`; it now says `earliest <= b <= latest`, pull request #304.)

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
the header's `receipts-root`. Most clients reject messages above about 10 MiB ("typically 10 MiB" in the spec; Geth,
reth, Erigon and Besu use 10 MiB, for example Geth's `maxMessageSize = 10 * 1024 * 1024`, while Nethermind accepts up
to the 16 MiB RLPx cap), because a message can only be validated after it has arrived in full.

How large can one block's receipts be? Logs dominate, and log data costs 8 gas per byte. EIP-7975 (Lange, Brouwer,
Rebuffo, June 2025) derives two numbers from this:

- one transaction is capped at 16,777,216 gas by EIP-7825, so it can produce at most 16,777,216 / 8 = 2,097,152 bytes
  = 2 MiB of log data;
- a whole block can do more: at a block gas limit of 10 MiB × 8 = 83,886,080 gas, "~83M", the `Receipts` message for
  one block "could exceed 10MiB".

At the 200 million gas of Glamsterdam (Sepolia since its fork on 6 October 2026; mainnet from the fork on 26 January
2027), the worst case is 200,000,000 / 8 = 25,000,000 bytes of log data, about 23.8 MiB in one block. Normal blocks are
far smaller: a measurement of 100 mainnet blocks in February 2026 found 212.13 KB of receipts per block on average and
534.66 KB at most. The limit matters because an attacker or an unusual transaction can create the worst case. A client
developer reported on 2026-02-16 that, according to a core developers' testing call, blocks with too-large receipts
broke networking in tests. One of the EIP authors wrote on 2025-11-28: "we need this EIP to scale beyond 80M gas so it
is somewhat urgent to get it launched in clients."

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
10 MiB". The client asks again with `firstBlockReceiptIndex` set to the number of receipts it already has; the server
omits the earlier ones from the first list.

A partial list cannot be checked against `receipts-root`. EIP-7975 therefore requires sanity checks on it: the total
number of receipts must equal the number of transactions; each receipt must be at most `gaslimit/8` bytes for its
transaction's gas limit; and the total size must not exceed what the block gas limit allows. When the last piece
arrives, the client checks the complete list against the root as usual.

> **Example.** Bob's node syncs receipts and asks Carol's node for blocks X and Y. X has 300 KB of receipts; Y is an
> extreme block with 23 MiB of logs in 900 receipts.

```mermaid
sequenceDiagram
    participant B as Bob
    participant C as Carol
    B->>C: GetReceipts [id=7, 0, [X, Y]]
    C-->>B: Receipts [id=7, 1, [[X: all], [Y: 0..k-1]]]
    Note right of C: cut at 10 MB
    B->>C: GetReceipts [id=8, k, [Y]]
    C-->>B: Receipts [id=8, 1, [[Y: receipts k..m-1]]]
    B->>C: GetReceipts [id=9, m, [Y]]
    C-->>B: Receipts [id=9, 0, [[Y: receipts m..899]]]
    Note right of C: complete
```

> In each request the second value is `firstBlockReceiptIndex`; in each response it is `lastBlockIncomplete`. Bob
> checks X against its root at once. For Y he applies the sanity checks to each piece, keeps the pieces (more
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

Amsterdam also adds `slot-number` to the header (EIP-7843). On 23 December 2026 `eth.md` does not list that field
yet; devp2p pull request #305, which adds it, is open.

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
>   among the Glamsterdam networking EIPs. Its messages carry data only after Amsterdam, which runs on the
>   Sepolia testnet (since 6 October 2026) and on Hoodi (since 15 December 2026) and is scheduled on mainnet for
>   26 January 2027, 14:40:23 UTC.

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
> consensus client has a validator attached and custodies 8 columns: 3, 17, 30, 64, 77, 90, 101, 120. Following
> EIP-8070, it adds one random extra column as "sampling noise", say 45, so its mask has 9 bits set:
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
The same limit applies to `GetCells`: transactions that need different cells must go into different requests. The
eth/73 draft starts from here (Section 10.13).

Two smaller conflicts remain between the EIP and the devp2p text on 23 December 2026. The EIP says a provider requests
with an "all-ones" mask; the devp2p text says "more than half of the total cell indices". The EIP fixes p = 0.15 and
requires the sampling-noise column; the devp2p text makes p a local value of at least `MIN_P` = 0.15 and does not
mention the noise column. For wire formats, follow the devp2p text; for behaviour, the EIP is more detailed.

**Rollout.** eth/72 changes the meaning of the blob pool, so peers on different versions must still cooperate. Geth's
design note (about 2026-03-30) proposes to "always full-fetch from eth/71 peers" and to announce to them only
transactions the node holds in full. EIP-8070 says it "does not strictly require a hard fork", but recommends deploying
it "within the context of a hard fork".

> **Status (23 December 2026).** EIP-8070 is in Last Call; its deadline (2026-11-01) has passed without a change of
> status. The devp2p text was merged on 2026-07-02 and Geth's implementation on 2026-07-15. On their main branches,
> Nethermind offers eth/72 when its blob pool is enabled; reth offers it only with the flag `--eth.v72` (off by
> default) and now samples cells; Besu serves and fetches cells but does not advertise eth/72 yet; Erigon has no
> eth/72. It ran on Glamsterdam devnets (optional on devnet 7) and is listed among the Glamsterdam networking EIPs,
> not among the EIPs scheduled for the fork. Glamsterdam runs on Sepolia (since 6 October 2026) and Hoodi (since
> 15 December 2026) and is scheduled on mainnet for 26 January 2027; the sources do not say whether clients enable
> the sparse blob pool there. Status label: **Devnet** (Glamsterdam devnets); not in use on mainnet. Open: the
> request-ID layout (Section 10.6.3), the Engine API field that tells the execution client its custody columns, and
> the effect of replace-by-fee.

## 10.13 eth/73 and beyond: drafts that queue for numbers

For most of the autumn of 2026, three different drafts called themselves eth/73. By 27 November 2026 their authors
had arranged them in a chain instead: eth/73, eth/74, eth/75, and two candidates for eth/76 (only one of them has
remained since 30 November, see below). Two of the drafts define nothing but wire messages; the others change the
wire as a side effect of a larger change.

**EIP-8408, "eth/73 - Indexed Cell Requests"** (Vikram Bhattacharjee, Draft, created 2026-09-01, merged 2026-10-21
through EIPs pull request #12287). It answers the limit of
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

EIP-8408 is the base of everything that follows. The wire types of reth already define `Eth73` as "Indexed cell
requests and responses (EIP-8408)" (`crates/net/eth-wire-types/src/version.rs` at commit `856ba66e`), although reth's
default version list still ends at eth/71 (also on 23 December).

**From three claims to a chain.** Until late November 2026, two other drafts also called themselves eth/73: EIP-8437
(proof wrapper propagation, EIPs pull request #12423, opened 2026-10-05) and EIP-8479 (post-quantum PeerDAS, created
2026-10-26, pull request #12604, opened 2026-11-01). A fourth, opened as EIP-8498 in pull request #12551 (2026-10-20),
called itself eth/74 and assumed EIP-8408 as eth/73. Between 22 and 26 November 2026 the authors put the drafts in a
row, each version extending the one before. This is the state on 2026-11-27, checked in each EIP and pull request:

- **eth/74: EIP-8512, "eth/74 - Dependency Proof Exchange"** (Wahrstätter, Coratger, Buterin; Draft; created
  2026-11-22 and merged on 2026-11-23 through pull request #12551, which replaced the EIP-8498 text). It "extends
  `eth/73` as defined in EIP-8408" with two messages for the block-level recursive proof of EIP-8288, and takes "the
  next two IDs, 0x16 and 0x17, so message IDs stay sequential across protocol versions":

  ```text
  GetDependencyProofs (0x16): [request-id: P, [blockhash₁: B_32, ...]]
  DependencyProofs    (0x17): [request-id: P, [dependency-proof₁, ...]]
  ```

- **eth/75: EIP-8437, "eth/75 - Proof Wrapper Propagation"** (Harvey-Hill, Ankushin, Arto, Kiraly; Draft; merged on
  2026-11-23). It serves EIP-8288, in which post-quantum transaction signatures and proofs are separated from the
  transactions and aggregated in the mempool into "proof wrappers". Its text says: "`eth/75` extends `eth/74`, which
  extends `eth/73`", and "the protocol version and new message IDs are provisional". Messages announce 1-64 wrappers
  and fetch 1-32 hashes per request; a wrapper is at most `MAX_WRAPPER_BYTES = 2**21` (2 MiB):

  ```text
  NewProofWrapperHashes    (0x18): [[mode, length, hash, deps-hash,
                                     txs-hash, txs-meta], ...]
  GetProofWrappers         (0x19): [request-id: P, compact: P, [hash₀, ...]]
  ProofWrappers            (0x1a): [request-id: P, [[hash₀, wrapper₀], ...]]
  GetProofWrapperManifests (0x1b): [request-id: P, [hash₀, ...]]
  ProofWrapperManifests    (0x1c): [request-id: P, [[hash₀, txs-meta₀], ...]]
  ```

  On 2026-11-27 an open pull request (#12712, 2026-11-24) would have narrowed EIP-8437 to "LeanSPHINCS Signature
  Propagation", keeping `0x18`-`0x1a` and moving the rest to eth/76. Its author closed it on 2026-11-30. On
  2026-12-01 the same author opened pull request #12784, "Update EIP-8437: eth/75 aggregate-only propagation", which
  would make EIP-8437 an aggregate-only mempool transport over eth/74. It is open (Proposed). A second pull request,
  #12787, adapts EIP-8288 to the proof frames of EIP-8141. Both were still open on 23 December 2026.
- **eth/76: claimed twice on 2026-11-27, once since 2026-11-30.** Pull request #12713 (opened 2026-11-24) proposed
  EIP-8518, "eth/76 - Aggregated Proof Propagation", which extends eth/75 and adds the manifest messages `0x1b`/`0x1c`.
  Its author closed it unmerged on 2026-11-30, a few seconds after #12712. Pull request #12784 (above), opened the next
  day from a branch named `eip8518-aggregate-only`, treats aggregate transport as an eth/75 text, not as a new version.
  EIP-8479, now titled "Post-Quantum PeerDAS" (pull request #12604, head `3df20cb`, last commit 2026-12-08, open), says:
  "This EIP introduces `eth/76` for the post-quantum transaction and cell formats below." `GetCells` keeps its forms,
  but `Cells` returns the 2,048-byte cells with Merkle authentication paths instead of KZG proofs. When at least 64
  cells per blob are returned, the paths are left empty and the receiver rebuilds the blob to check them (Chapter 40).
  Blobs of variable size, a part of its first draft, moved to EIP-8521 (pull request #12720). Its text admits that "the
  coordinated version/message identifiers remain pending". Since 30 November 2026 it is the only candidate for eth/76.

The devp2p repository follows the same order: pull requests #322 (eth/74, EIP-8512, "built on eth/72"), #323 (eth/75,
EIP-8437 as narrowed in #12712, stacked on #322) and #324 (eth/76, aggregated proof propagation, stacked on #323) were
opened on 2026-11-26. All three were still open on 23 December 2026, with no change of their text since 2026-11-27. The
EIP pull requests that they follow were closed on 2026-11-30, so the text of #323 and #324 may be out of date. An
earlier pull request, #288, which added proofs to block bodies for EIP-8288, was closed without merging on 2026-11-27.

The history teaches the cost of a linear sequence (Section 10.14): unrelated features must queue for numbers, and a
draft that is not scheduled (EIP-8408 itself says it is "not a claim that current network traffic requires a new
protocol version") still holds the place that every later draft builds on.

Two more drafts change announcements without a number yet. EIP-8077 ("eth/XX") adds the sender address and nonce of
each announced transaction, so that a fetcher can schedule around nonce gaps. The core developers declined it for
Hegotá on 17 December 2026 (ACDE #251); the pull request that records this in the fork's meta-EIP (#12989) is open.
EIP-8094 ("eth/vhash") would send blob transactions without sidecars and fetch blobs by versioned hash, so that a fee
replacement does not resend unchanged blobs; it was also Declined for Inclusion in Hegotá.

The change to `eth` that Hegotá does bring comes from frame transactions (EIP-8141, scheduled; Chapter 39). The
current text of the EIP says that in the `eth` version of that fork their receipts have their own shape,
`[tx-type, cumulative-gas, payer, [[status, [execution-gas-used, state-gas-used], logs], ...]]` (devp2p pull request
#283, open), and that announcements and requests name a frame transaction by a separate **payload hash**,
`keccak256(0x06 || payload)`. The sources give this version no number.

> **Status (23 December 2026).** eth/73 (EIP-8408), eth/74 (EIP-8512) and eth/75 (EIP-8437) are merged Drafts
> (**Specified**); none is scheduled. eth/76 had two unmerged candidates, EIP-8518 and EIP-8479. EIP-8518 was closed
> on 2026-11-30, so EIP-8479 (**Proposed**) is the only one left. The devp2p texts for eth/74 to eth/76 are open pull
> requests. The chain depends on things the sources do not settle: whether measurements show fragmented cell requests
> in practice (for EIP-8408, on which all later versions build), whether EIP-8288 is scheduled (for eth/74 to
> eth/76), and whether post-quantum data availability is scheduled (for EIP-8479).

## 10.14 Companion capabilities: `snap` and the retired ones

`eth` is not alone on a connection. Other capabilities share the RLPx session and the message-ID space.

**`snap`** (snap/1 November 2020; snap/2 EIP-8189, devp2p text merged 2026-07-01) serves state for sync. Its
specification calls it a "dependent satellite" of `eth`: "to run `snap`, you need to run `eth` too". It has no
handshake of its own; it relies on the `eth` `Status` for chain and fork checks. Its messages are:

Table 10.1 - `snap` messages (snap/2, `execution/snap.md`, 23 December 2026)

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
harmless and ID space is abundant". snap/2 is not tied to a fork; clients roll it out on their own schedules. A draft
snap/3 is open as devp2p pull request #341.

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
>   feature cannot ship before the one ahead of it in the sequence. In the autumn of 2026 three unrelated proposals
>   competed for the number eth/73; in November they were put in a queue from eth/73 to eth/76, and two competed
>   for eth/76 until 30 November 2026 (Section 10.13). The cost of (b) is visible in `les`: separate capabilities can
>   die quietly when nobody serves them.
> - **Status.** Linear `eth` plus satellite `snap` on mainnet; `etha` (EIP-7801) Draft; feature flags not proposed as
>   an EIP.

## 10.15 The complete picture

### 10.15.1 Every message of eth/72

Table 10.2 is the full message catalogue of the current specification. "Kind" says whether a message is a request,
a response, or a push that nobody answers. The soft limits are the recommendations of `execution/eth.md`; the hard limit
for any message is 16 MiB of uncompressed data in RLPx ("should be rejected", `rlpx.md`), and `execution/eth.md` calls
the practical `eth` limit "typically 10 MiB". Geth, reth, Erigon and Besu enforce 10 MiB on inbound messages; Nethermind
enforces only the 16 MiB RLPx cap, and Besu serves responses up to 10 MiB instead of stopping at the 2 MiB soft limit
(measures B4 and D1 in Section 10.17).

Table 10.2 - The `eth` messages in eth/72 (`execution/eth.md`, 23 December 2026)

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
work on 23 December 2026.

### 10.15.2 The versions as decisions

Table 10.3 - `eth` versions, the problem each solved, and status (23 December 2026)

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
| eth/73 | - | 8408 | indexed cell masks | fragmented cell requests | Specified (Draft, merged 2026-10-21) |
| eth/74 | - | 8512 | dependency proof exchange | block-level proofs of EIP-8288 | Specified (Draft, merged 2026-11-23) |
| eth/75 | - | 8437 | proof wrapper propagation | post-quantum signatures and proofs in the mempool | Specified (Draft, merged 2026-11-23) |
| eth/76 | - | 8479 (8518 closed) | Merkle-authenticated cells (8518: aggregated proofs, closed) | proof aggregation; post-quantum data availability | Proposed: one unmerged candidate (EIP-8518 closed 2026-11-30) |

## 10.16 What changes in the post-quantum era

The `eth` protocol itself contains almost no public-key cryptography. Peer authentication happens below it, in the
RLPx handshake with secp256k1 keys (Chapter 9); that layer is the part a quantum computer breaks first, and Chapter 38
treats its replacement. The fork ID is a CRC32 checksum with no security role. Block, transaction and BAL identifiers
are Keccak-256 hashes, which Grover's algorithm weakens only modestly (Chapter 25).

What breaks is the content that `eth` carries:

- **Transaction signatures.** Every pool rule of Section 10.5 assumes that the sender "can be determined from their
  signature", today an ECDSA signature on secp256k1. Shor's algorithm breaks it.
- **Blob commitments and proofs.** `PooledTransactions` carries KZG commitments and cell proofs, and every cell in
  `Cells` is checked against them. KZG uses pairings on BLS12-381; it is not post-quantum. EIP-8479 (a draft, still an
  open pull request, for post-quantum data availability and the only candidate for eth/76 since 30 November 2026,
  Chapter 40) would change what travels with each cell.

The size problem is easy to compute. The post-quantum signature that the transaction track currently prefers,
leanSPHINCS, is 6,772 bytes (state of 22 December 2026, Chapter 26); a simple transfer that carries it has about 7,012
bytes (Section 39.4.2). By our own arithmetic, not a published analysis: a single-signature transaction then exceeds
the 4,096-byte push threshold that Geth, Nethermind and Erigon apply (reth and Besu have none; Section 10.17.5,
measure E3), so under their rules every such transaction would be announced only and fetched with an extra round trip;
and the 128 KiB request cap of the Geth and reth fetchers would hold at most 131,072 / 7,012 ≈ 18 such transactions
per request, where today it holds hundreds of small ones.

The drafts of Section 10.13 show the direction the protocol is taking instead. EIP-8288 separates signatures and
proofs from transactions and aggregates them in the mempool; EIP-8437 (eth/75) adds messages to announce and fetch the
proof wrappers, and EIP-8512 (eth/74) adds messages to fetch the block-level proof. The
pattern of eth/65, eth/68 and eth/72 repeats: when an object becomes large, the protocol stops pushing it and gives it
its own announce-and-fetch messages. Chapter 39 follows this thread.

## 10.17 Security measures of the `eth` protocol: the complete list

The Lisbon node accepts connections from strangers. Its client keeps about 50 peer slots, and most of them go to
nodes that dialled in (Section 10.17.11 gives the numbers). The node knows nothing about these peers except a public
key and an IP address. Any one of them may be Mallory. And every message that arrives costs the receiver something:
bytes on a 100 Mbit/s line, memory to hold the message until it is checked, CPU to decode and validate it, disk reads
to answer it, and one of the few peer slots for as long as the connection lasts.

The previous sections describe what honest peers do. The specification says much less about what a node must do when
a peer is not honest. Most of the protection lives in the clients: limits, timeouts, counters, caches and penalties
that each team added over ten years, often after an incident. This section lists all of them: 79 measures, taken from
`execution/eth.md`, `rlpx.md`, the EIPs that changed `eth`, and the code of five execution clients (go-ethereum,
Nethermind, reth, Erigon and Besu). A **security measure** here is any rule, limit or penalty that protects a node
speaking `eth` (or the RLPx layer directly under it) against denial of service, resource exhaustion, useless or lying
peers, or privacy leaks. **Denial of service (DoS)** means making a node unable to serve honest peers, usually by making
it spend bandwidth, memory, CPU or slots on the attacker.

**How to read the list.** The measures are grouped by threat, from the first message of a session (group A) to privacy
(group L). Each group opens with a short visible text: the threat, an example, and the idea behind the defences. The
measures themselves are folded. Open one to see the threat, the exact rule, where a specification asks for it, how each
client implements it, and what goes wrong without it. The identifiers (A1, B3, ...) are stable, so you can cite a
measure by its identifier. Decision boxes, visible between the folded blocks, explain the places where the clients
chose differently. Section 10.17.13 compares the five clients in one table and lists what remains open.

Four conventions apply to every block:

- **"not found"** means that the files examined for this section do not contain the measure; it may exist elsewhere in
  the code. **"not read"** means that the relevant code was not examined. Neither means "absent".
- **Values describe the commits in Table 10.4.** Clients change these numbers often; re-check before you rely on one.
  Line numbers (l.) point into these commits.
- **Wire reason codes** are the `Disconnect` reasons of `rlpx.md` (Chapter 9): 0x00 disconnect requested, 0x02 breach
  of protocol, 0x03 useless peer, 0x04 too many peers, 0x0b ping timeout, 0x10 "some other reason specific to a
  subprotocol". A **kick** is Erigon's word for a disconnect it starts itself (wire reason 0x00).
- **"Implementation only"** means that no specification text requires the measure.

Table 10.4 - Commits read for this section (research date 2026-11-27)

| Repository | Commit | Commit date | Paths in the tables are relative to |
|---|---|---|---|
| ethereum/devp2p | `277ceb399c15df86efb17d51eb58200c26879784` | 2026-11-20 | repository root (`caps/eth.md`, `rlpx.md`) |
| ethereum/EIPs | `68db81b0a75edb0e16d8f181241f994875eba52d` | 2026-11-27 | `EIPS/` |
| go-ethereum | `6fe8b63d41be9218808adb9b25d6b21c55b37b54` | 2026-11-27 | repository root |
| Nethermind | `9f7193e51602998742c2dae5bdea6dfc464cfd1e` | 2026-11-27 | file name only (each name is unique under `src/Nethermind/`) |
| reth | `856ba66e1478c880436355f80102a4c99a310180` | 2026-11-26 | `crates/net/` |
| Erigon | `bb867db342292c231e43a2af319824eb348683a2` | 2026-11-27 | repository root |
| Besu | `b26bf7ff4a1e9158c89b7c2c511485095c2bc406` | 2026-11-27 | file name only (each name is unique in the repository) |

**What changed by 23 December 2026.** The tables keep the commits of Table 10.4, so their line numbers stay valid.
The main branches were read again on 23 December (go-ethereum `9c1288e`, Nethermind `e891d126`, reth `df02194`,
Erigon `06e6448`, Besu `7c0b305`). This was a search of the new commits, not a new reading of all 79 measures. These
changes of behaviour were found; "not in the tables" means that only this list records them:

- reth: it bans a peer that sends another message in place of `Status` (A1); it accepts `Hello` versions above 5
  (A10); it caps the items of one `Transactions` message at 6,144 (B5); it disconnects a peer whose delivery does
  not match the announced type or size (F5); it fetches cells and disconnects a peer whose transaction fails its own
  cell proofs (D7, F10, G6). Not in the tables: it now backs off instead of banning a useless peer on an established
  session, and it serves `eth` requests one peer at a time.
- Besu: it serves and fetches cells, at most 64 transactions per `GetCells` (D7). Not in the tables: a cap on
  transaction tasks in flight per peer, and a bound on block bodies when they are decoded.
- Erigon (not in the tables): it paces `GetPooledTransactions` per peer (a burst of 32 requests, then 10 a second)
  and announces at most 4,096 executable transactions to a new peer.
- Nethermind (not in the tables): it asks the next announcer at once for transactions that a response left out (F6).
- Specification (`rlpx.md`): the node key in `Hello` must now equal the static key of the handshake, else disconnect
  with 0x09. Whether the clients check this was not examined. A further open devp2p pull request (#336) would
  require a disconnect for a typed transaction whose data does not decode (B9), and EIP-8141 requires one for a
  provably invalid frame transaction.

Table 10.5 - The threat groups

| Group | What the attacker tries | The idea of the defence | Measures |
|---|---|---|---|
| A. Handshake (10.17.1) | hold a slot from the wrong chain, or without ever saying who it is | check chain identity first, within seconds | 10 |
| B. Size, allocation, decoding (10.17.2) | make the node allocate or decode far more than the message is worth | check sizes and counts before allocating | 10 |
| C. Pairing and timeouts (10.17.3) | inject responses nobody asked for, or take requests and never answer | track every request; give up after a deadline | 6 |
| D. Serving (10.17.4) | send small requests that cost large responses or many disk reads | cap each response by bytes and by lookups | 9 |
| E. Propagation (10.17.5) | make transactions loop or multiply across links | remember what each peer knows; push to few peers | 6 |
| F. Announcements and fetching (10.17.6) | flood announcements, then deliver something else or nothing | cap what is tracked; check each delivery against its announcement | 10 |
| G. Rate limits (10.17.7) | send cheap messages very fast | budgets per peer and per second | 9 |
| H. Reputation (10.17.8) | come back after being dropped, or hide among exempt peers | scores, bans, reconnect delays | 5 |
| I. After the Merge (10.17.9) | send block gossip that no execution client can validate | discard it, then disconnect | 1 |
| J. Sync (10.17.10) | feed a fake or broken chain to a syncing node | anchor at the consensus-layer head; check every piece against its header | 5 |
| K. Connections (10.17.11) | fill the slots, eclipse a node | peer limits, an inbound share, per-address throttles | 7 |
| L. Privacy (10.17.12) | learn which node first sent a transaction | none in the protocol | 1 |
| Total | | | 79 |

### 10.17.1 Group A: the handshake

Mallory does not need data to hurt the Lisbon node; slots are enough. A Geth node with default settings accepts at
most 34 inbound peers (measure K1). If Mallory fills 30 of them with connections that never become useful, honest
nodes cannot dial in, and the home node sees the network mostly through Mallory. The cheapest way is a connection that
completes RLPx and `Hello` and then waits, or a node from another chain that looks like a neighbour. The defences check
chain identity before anything else and give the peer only a few seconds to prove it. They must also decide how hard
to punish a failure: a wrong genesis is permanent, but a wrong fork ID may be fixed by an upgrade tomorrow.

<details>
<summary><strong>A1. Status first, exactly once</strong> - a peer that talks before it is checked</summary>

**Threat.** Mallory skips `Status` and sends requests or floods at once, or sends a second `Status` in the middle of a
session to change its claimed chain or head. The victim then serves a peer whose chain it never checked.

**Measure.** The first `eth` message must be `Status`. Any other message before it, or a second `Status`, ends the
session.

**Specified in.** `execution/eth.md`, Status: "This message should be sent just after the connection is established and
prior to any other eth protocol messages." The specification has no rule for a second `Status`.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | first message must be `StatusMsg` (`errNoStatusMsg`); a later `Status` has no handler (`errInvalidMsgCode`) | disconnect, 0x10 | `eth/protocols/eth/handshake.go` l.102; `eth/protocols/eth/handler.go` l.308 |
| Nethermind | `SubprotocolException` "No StatusMessage received prior to communication"; a second `Status` also throws | disconnect | `Eth62ProtocolHandler.cs` l.204-219 |
| reth | a second `Status` is a `BadMessage` | disconnect, `ProtocolBreach` 0x02 | `network/src/session/active.rs` l.321 |
| Erigon | first message must be `Status` (`DiscProtocolError` 0x02); later `Status` -> `DiscSubprotocolError` 0x10 ("Status messages should never arrive after the handshake") | disconnect | `p2p/sentry/eth_handshake.go` l.46-48; `p2p/sentry/sentry_grpc_server.go` l.484-487 |
| Besu | `BREACH_OF_PROTOCOL_RECEIVED_OTHER_MESSAGE_BEFORE_STATUS`; a second `Status` is not rejected: it runs the checks again and registers the status again | disconnect, 0x02 | `EthProtocolManager.java` l.262-273, l.419-472 |

**Without it.** Every other check of this group runs on `Status`. A peer that may speak before it could bypass the
fork ID filter (A3) and the network check (A2) altogether.

</details>

<details>
<summary><strong>A2. Network ID and genesis must match</strong> - a peer from another network</summary>

**Threat.** A node from another network (a testnet, Ethereum Classic, a private chain) takes a slot. Everything it
sends is useless and fails validation later.

**Measure.** Compare `networkid` and `genesis` with the local values; disconnect on any difference.

**Specified in.** Not stated as a rule. `execution/eth.md` defines the fields but does not list the checks (Section
10.3.2); the motivation of EIP-2124 assumes them.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `errNetworkIDMismatch`, `errGenesisMismatch` | disconnect, 0x10 | `eth/protocols/eth/handshake.go` l.71, l.77 |
| Nethermind | `InvalidNetworkId`, `InvalidGenesis`; node marked `FailedCompatibilityValidation`, not dialled again | disconnect, 0x02 | `ProtocolValidator.cs` l.81-133; `PeerManager.cs` l.635-640 |
| reth | `MismatchedChain`, `MismatchedGenesis`: fatal, "merits discovery ban" | disconnect, `ProtocolBreach` 0x02 | `eth-wire/src/handshake.rs` l.135-160; `network/src/error.rs` l.108-182 |
| Erigon | `checkCompatibility` | disconnect, `DiscUselessPeer` 0x03 | `p2p/sentry/eth_handshake.go` l.33-95 |
| Besu | `SUBPROTOCOL_TRIGGERED_MISMATCHED_NETWORK`, `..._GENESIS_HASH`; peer added to the 500-entry denylist | disconnect, 0x10 | `EthProtocolManager.java` l.418-482; `PeerDenylistManager.java` |

**Without it.** A peer from another chain holds a slot until its first block or transaction fails validation, and
the victim pays for that validation. Nethermind's comment explains why it uses 0x02 here: "Chain-identity mismatches
are protocol breaches so that even static nodes are disconnected from a wrong network".

</details>

<details>
<summary><strong>A3. Fork ID filter (EIP-2124)</strong> - a node that missed a hard fork</summary>

**Threat.** A node that did not upgrade for a fork stays connected to upgraded nodes. It holds their slots, and its
data fails validation only later (the Fusaka example of Section 10.3.2).

**Measure.** Validate the remote `forkid` with the rules of EIP-2124 and reject incompatible peers.

**Specified in.** EIP-2364: "each peer must validate the remote `forkid`, disconnecting at a detected
incompatibility." EIP-2124: "If a hard fork passes, upgraded nodes should reject non-upgraded ones, but **NOT**
before."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `forkFilter(status.ForkID)` -> `errForkIDRejected` | disconnect, 0x10 | `eth/protocols/eth/handshake.go` l.80 |
| Nethermind | `InvalidForkId`, `MissingForkId`, checked against the negotiated version | disconnect, 0x02; node not dialled again | `ProtocolValidator.cs` l.90-103 |
| reth | `InvalidFork`: deliberately not fatal and no discovery ban | disconnect, `ProtocolBreach` 0x02; then backoff medium (3 min) | `eth-wire/src/handshake.rs` l.173-180; `network/src/error.rs` l.123-127, l.237-240; `network-types/src/peers/config.rs` l.86 |
| Erigon | fork filter in `checkCompatibility` | disconnect, 0x03 | `p2p/sentry/eth_handshake.go` l.33-95 |
| Besu | `SUBPROTOCOL_TRIGGERED_MISMATCHED_FORKID` | disconnect, 0x10; not denylisted | `EthProtocolManager.java` l.418-482 |

**Without it.** EIP-2124 describes the result: stale nodes "latch on to good nodes, but don't accept upgraded
blocks. This causes valuable peer slots and bandwidth to be lost until the stale nodes finally update."

</details>

> **Design decision: how hard to punish a peer with the wrong fork ID**
>
> - **The question.** A peer fails the fork ID check. Should the node only disconnect, wait before trying again, or
>   exclude the peer for good? The specification says only "disconnecting"; each client team decided for itself.
> - **The options.** (a) Disconnect and allow an immediate return (Geth; Besu, which does not denylist fork ID
>   failures although it denylists network and genesis failures). (b) Disconnect with a backoff (reth: medium
>   backoff of 3 min, because "the node can come back online with an updated version any time"). (c) Mark the node as
>   incompatible and stop dialling it (Nethermind, `FailedCompatibilityValidation`).
> - **The choice and the reason.** The clients split. reth states the reason in a code comment: a fork ID mismatch is
>   often temporary, a genesis mismatch never is. Besu's denylist makes the same distinction (`PeerDenylistManager.java`
>   lists the network and genesis reasons, not the fork ID reason), but its code gives no reason. Nethermind treats all
>   chain-identity failures alike, as protocol breaches.
> - **If we had chosen differently.** With (a) everywhere, a stale node may redial as often as the inbound throttle
>   allows: one attempt per 30 s per IP in Geth (K2), so up to 24 × 3,600 / 30 = 2,880 full RLPx handshakes per day
>   per stale node, each one rejected only after `Status`. With (c) everywhere, an operator who upgrades one hour after
>   a fork stays outside the dial lists of the nodes that saw the old fork ID; at a fork, when many operators upgrade
>   late, this removes a large share of honest nodes from those lists. Option (b) costs a little of both: about 20
>   rejected attempts per hour (3,600 / 180) and a 3-minute wait after an upgrade.
> - **Status.** Mainnet: client behaviour at the commits of Table 10.4. Not specified.

<details>
<summary><strong>A4. The version field in Status</strong> - two version numbers that disagree</summary>

**Threat.** A peer writes a `vsn` in `Status` that differs from the version negotiated in `Hello`, for example to be
treated under the rules of an older version.

**Measure.** Require `vsn` to equal the negotiated version (or ignore the field and use only the negotiated version).

**Specified in.** Not stated as a check. `execution/eth.md` defines `vsn` only as "the current protocol version".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `ProtocolVersion == p.version` else `errProtocolVersionMismatch` | equality; disconnect, 0x10 | `eth/protocols/eth/handshake.go` l.74 |
| Nethermind | field not compared, by design; the negotiated version is used | not checked | `ProtocolValidator.cs` l.90-91 |
| reth | `MismatchedProtocolVersion` | equality; disconnect, `ProtocolBreach` 0x02; fatal | `eth-wire/src/handshake.rs` l.145-151 |
| Erigon | `checkCompatibility` tests `minVersion <= vsn <= version`, but `runPeer` passes the negotiated version as both bounds | equality in effect; disconnect, 0x03 | `p2p/sentry/eth_handshake.go` l.82-87; `p2p/sentry/sentry_grpc_server.go` l.736, l.744 |
| Besu | not found | - | `EthProtocolManager.java` l.418-482 (checks read) |

**Without it.** The danger is not an unchecked field but code that trusts it. Nethermind's comment names the attack:
"that field is unvalidated, so gating on it would let a peer opt out of fork ID validation by claiming an older
version".

</details>

> **Design decision: check the `vsn` field of `Status`, or ignore it**
>
> - **The question.** `Status` repeats the version that `Hello` already negotiated. What should a node do with the
>   copy? Each client decided alone; the specification is silent.
> - **The options.** (a) Require equality and disconnect otherwise (Geth, reth, and Erigon in effect: its check accepts
>   a range, but Erigon passes the negotiated version as both ends of the range). (b) Accept any version in a range
>   the client supports (no client at the commits of Table 10.4). (c) Ignore the field and base every decision on the
>   negotiated version (Nethermind). Besu does not compare the field.
> - **The choice and the reason.** No common choice. Nethermind gives its reason in a code comment: "The negotiated
>   version, not the one the peer put in its status - that field is unvalidated, so gating on it would let a peer opt
>   out of fork ID validation by claiming an older version". The sources record no written argument for (a); its
>   effect is that a peer whose two numbers disagree is treated as broken.
> - **If we had chosen differently.** (a) and (c) are both safe, because neither lets the field steer anything. The
>   unsafe variant is the one nobody chose: reading `vsn` to decide which rules apply. The fork ID entered `Status` in
>   eth/64, so code that skipped the fork check for "versions below 64" would let Mallory write 63 and pass. The cost of
>   (a) is fragility: an honest client with a bug in this one field loses every Geth, reth and Erigon peer. (b) is
>   harmless as long as the claimed number is not used.
> - **Status.** Mainnet: client behaviour at the commits of Table 10.4. Not specified.

<details>
<summary><strong>A5. Status timeout</strong> - a peer that never says who it is</summary>

**Threat.** Mallory completes RLPx and `Hello`, then never sends `Status`. The connection holds a socket, memory and,
in some clients, a slot.

**Measure.** Close the connection if `Status` does not arrive within a few seconds.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `handshakeTimeout` -> `DiscReadTimeout` | 5 s; 0x0b | `eth/protocols/eth/handshake.go` l.33, l.124-126 |
| Nethermind | `Timeouts.Eth62Status` -> `ProtocolInitTimeout` | 3 s; 0x0b (the 5-min reconnect delay in `StatsParameters.cs` is keyed to the internal reason `ReceiveMessageTimeout`, not to `ProtocolInitTimeout`, so it does not apply here) | `Timeouts.cs` (Nethermind.Network) l.14; `Eth62ProtocolHandler.cs` l.85 |
| reth | `HANDSHAKE_TIMEOUT` (for `Hello` and `Status`) | 10 s | `eth-wire/src/p2pstream.rs` l.65 |
| Erigon | `handshakeTimeout` -> `DiscReadTimeout` | 5 s | `p2p/sentry/sentry_grpc_server.go` l.64 |
| Besu | expiry of the `incompleteConnections` cache, at most `max(2 x peerUpperBound, 10)` entries; close with `TIMEOUT` | 20 s | `EthPeers.java` l.96-108, l.163-170, l.815-835 |

**Without it.** Besu advisory GHSA-6r9q-wjp4-34gh (published 2026-10-02, a CertiK audit finding, fixed in 26.8.0):
connections waiting for `Status` were not counted against `--max-peers`, and on cache eviction a lone pre-Status
connection was not closed. "A single peer using distinct node identities per connection can therefore hold far more
connections than --max-peers permits, consuming file descriptors and heap unbounded."

</details>

<details>
<summary><strong>A6. Block range must be possible (eth/69)</strong> - impossible history claims</summary>

**Threat.** A peer announces a served range that cannot exist (`earliest` above `latest`, or a zero block hash). A
node that looks for history (Section 10.9.2) wastes requests on it or mis-ranks its peers.

**Measure.** Validate the range in `Status` and in every `BlockRangeUpdate`; disconnect if it is impossible.

**Specified in.** `execution/eth.md`, BlockRangeUpdate: "If `earliest > latest`, the peer should be disconnected." The
same section warns that clients "must take care to not disconnect all syncing peers purely on the basis of their
BlockRangeUpdate". The zero-hash rule is client practice.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `BlockRangeUpdatePacket.Validate()`: `EarliestBlock > LatestBlock` or zero `LatestBlockHash` -> `errInvalidBlockRange` | disconnect, 0x10 | `eth/protocols/eth/handshake.go` l.89, l.155-163 |
| Nethermind | `InvalidBlockRangeUpdate` for both rules | disconnect, 0x02 | `Eth69ProtocolHandler.cs` l.125-136 |
| reth | `EarliestBlockGreaterThanLatestBlock`, `BlockhashZero`; an invalid update is a `BadMessage` | disconnect, `ProtocolBreach` 0x02 | `eth-wire/src/handshake.rs`; `network/src/session/active.rs` l.413-433 |
| Erigon | `blockRange.Validate()` in the handshake (`DiscUselessPeer` 0x03); invalid update -> kick | disconnect | `p2p/sentry/eth_handshake.go` l.69-75; `p2p/protocols/eth/protocol.go` l.444-452; `p2p/sentry/sentry_multi_client/sentry_multi_client.go` l.514-526 |
| Besu | `Status`: `isValidEth69Status` -> `SUBPROTOCOL_TRIGGERED_INVALID_STATUS_MESSAGE`; update: `SUBPROTOCOL_TRIGGERED_INVALID_BLOCK_RANGE` | disconnect, 0x10 | `EthProtocolManager.java` l.414-462; `BlockRangeBroadcaster.java` l.79-89 |

**Without it.** History lookup depends on these ranges. A lying range costs at least one wasted request per lookup,
and a peer that can send any range can steer requests away from honest archive nodes.

</details>

<details>
<summary><strong>A7. Total difficulty sanity (legacy Status)</strong> - an impossible chain weight</summary>

**Threat.** In `Status` of eth/68 and older, a peer from a proof-of-work fork, or a liar, announces a huge total
difficulty (`td`, Section 10.3.1).

**Measure.** Reject `td` values that no honest post-Merge mainnet peer can have.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | not found | - | - |
| Nethermind | not found | - | - |
| reth | `TotalDifficultyBitLenTooLarge` | `td` above 160 bits rejected; disconnect, `ProtocolBreach` 0x02 | `eth-wire/src/handshake.rs` l.162-171 |
| Erigon | not found | - | - |
| Besu | `MergePeerFilter.disconnectIfPoW`: `td` above the terminal total difficulty -> `SUBPROTOCOL_TRIGGERED_POW_DIFFICULTY` | disconnect, 0x10 | `MergePeerFilter.java` l.40-57; `EthProtocolManager.java` l.448-454 |

**Without it.** The sources record no incident. A peer above the terminal total difficulty is on a chain that kept
mining after the Merge, so it is useless to a mainnet node. The measure disappears with eth/68: eth/69 removed `td`
(Section 10.9.1).

</details>

<details>
<summary><strong>A8. Required-block challenge</strong> - a chain split that the fork ID cannot see</summary>

**Threat.** After a contentious split, two chains can share genesis and fork history, and so the fork ID. A peer on
the other side passes A2 and A3.

**Measure.** Ask each new peer for the header at a configured block number and compare its hash with a known value.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `--eth.requiredblocks`; `syncChallengeTimeout`; wrong hash or more than one header -> drop; timeout -> `Disconnect(DiscUselessPeer)`; an empty answer is accepted ("Required blocks are allowed to be missing if the remote node is not yet synced") | 15 s | `eth/handler.go` l.68, l.389-432, l.461-467 |
| Nethermind | not found | - | - |
| reth | `RequiredBlockFilter`: asks for the header by hash; an error or an empty answer -> `ReputationChangeKind::BadProtocol` (the log says "banning"); skipped while the peer's latest block is below the required number | no timer of its own | `network/src/required_block_filter.rs` l.81-147 |
| Erigon | not found | - | - |
| Besu | `--required-blocks`; `RequiredBlocksPeerValidator`: header hash must equal the configured hash; checked once the peer's estimated height passes the block plus a buffer of 10 blocks | disconnect, 0x10 (`SUBPROTOCOL_TRIGGERED`) | `RequiredBlocksPeerValidator.java` l.55-62; `AbstractPeerBlockValidator.java` l.37; `PeerValidator.java` l.58-59 |

**Without it.** The node needs a slower signal: the first block from that peer that fails validation. The sources
record no incident; the measure is an operator tool for networks that may split.

</details>

<details>
<summary><strong>A9. Usefulness right after the handshake</strong> - a valid peer that cannot help</summary>

**Threat.** A peer passes `Status` but cannot serve anything useful: it has no reachable head, it is far behind, or it
lacks `snap` when the node needs `snap`. It still holds a slot.

**Measure.** Test the peer right after the handshake, or limit how many such peers the node keeps.

**Specified in.** Implementation only: no specification requires it. `execution/eth.md` warns against the opposite
error: clients "must take care to not disconnect all syncing peers".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | during snap sync, peers without a usable `snap` version are refused when `all-snp > snp+5` ("Reserve roughly half the slots for usable peers") | `DiscTooManyPeers` 0x04 | `eth/handler.go` l.334-356 |
| Nethermind | a new peer whose head is unknown locally is asked for its head header; a null answer or a wrong header hash -> `PeerRefreshFailed`; a timeout only marks the peer weak | disconnect, 0x00; reconnect delay 5 min | `SyncPeerPool.cs` l.267-278, l.628-746; `StatsParameters.cs` l.30 |
| reth | not found | - | - |
| Erigon | not found | - | - |
| Besu | requests the peer's head header; failure -> `USELESS_PEER_FAILED_TO_RETRIEVE_CHAIN_HEAD`; too many peers behind -> `USELESS_PEER_EXCEEDS_TRAILING_PEERS` | disconnect, 0x03 | `EthPeers.java` l.610-650 |

**Without it.** A syncing node surrounded by peers that cannot serve it makes no progress, although every peer passed
every check of `Status`.

</details>

<details>
<summary><strong>A10. The p2p version in Hello</strong> - a peer that speaks another framing</summary>

**Threat.** The `protocolVersion` field of `Hello` decides the framing of every later message: from version 5 on, both
sides compress with Snappy (EIP-706, Chapter 9). A peer that announces a version the node does not expect may send
frames the node misreads, or hold a slot while speaking a protocol variant nobody tested.

**Measure.** Check `protocolVersion` in `Hello` and disconnect with reason 0x06, "Incompatible P2P protocol version",
when it is not supported.

**Specified in.** No specification requires it; `rlpx.md` asks for the opposite: "Implementations must ignore any
difference in protocol version for forward-compatibility reasons. When communicating with a peer of lower version,
implementations should try to mimic that version." EIP-706 asks clients to keep serving version 4 peers without
compression.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | no check found; the version only switches Snappy on (`their.Version >= snappyProtocolVersion`) | - | `p2p/transport.go` l.170 |
| Nethermind | `ValidateP2PVersion`: only 4 or 5 accepted, else `IncompatibleP2PVersion` (15 min reconnect delay, -10,000 reputation) | 4 or 5; disconnect, 0x06 | `ProtocolValidator.cs` l.60, l.125; `DisconnectReason.cs` l.85; `StatsParameters.cs` l.36 |
| reth | the peer's version must equal the node's own, else `IncompatibleP2PProtocolVersion` and `MismatchedProtocolVersion` | 5 only; disconnect, 0x06 | `eth-wire/src/p2pstream.rs` l.195-201 |
| Erigon | no check found; the version only switches Snappy on | - | `p2p/transport.go` l.154 |
| Besu | no check found; the version only switches Snappy on | - | `DeFramer.java` l.194 |

**Without it.** At the commits of Table 10.4, the two clients that check break the forward-compatibility rule of
`rlpx.md`: reth refuses version 4 peers and any future version 6 (since December it refuses only versions below 5),
and Nethermind refuses versions above 5, so a future p2p version could not be rolled out without a client release
first. Geth, Erigon and Besu follow the rule and decide only whether to compress. The
sources record no attack through this field. Nethermind's client-ID filter, which runs in the same validator, is
measure K4.

</details>

### 10.17.2 Group B: size, allocation and decoding

A message costs memory before it costs anything else. RLPx can carry up to 16 MiB of uncompressed data in one message,
and a node can judge a message only after it has received and decoded all of it. Mallory's cheapest weapon is a
message that is small on the wire and large in memory: a few kilobytes of Snappy data that claim 16 MiB, or an RLP list
header that claims a million items. If each of the Lisbon node's 34 inbound peers could make it hold 16 MiB at once,
that would be 34 × 16 MiB = 544 MiB of buffers before a single check has run. The defences read the declared size
before allocating, cap each `eth` message far below the transport limit, and do not trust an item count until the
bytes can hold that many items.

<details>
<summary><strong>B1. 16 MiB RLPx limit, Snappy length checked first</strong> - a decompression bomb</summary>

**Threat.** Mallory sends a few kilobytes of Snappy-compressed data whose header claims a huge uncompressed size. A
node that allocates the claimed size before checking it can be made to allocate almost any amount.

**Measure.** Read the varint length header of the Snappy data and reject the message above 16 MiB, before allocating
or decompressing.

**Specified in.** `rlpx.md` (from EIP-706): "implementations should check for the uncompressed size of the data before
decoding the message ... Messages carrying uncompressed data larger than 16 MiB should be rejected by closing the
connection."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `snappy.DecodedLen` compared with `maxUint24` before decoding -> `errPlainMessageTooLarge` | 16,777,215 B | `p2p/rlpx/rlpx.go` l.149-155 |
| Nethermind | `SnappyParameters.MaxSnappyLength`; compressed size and declared length both checked before decompression -> `BreachOfProtocol` "Max message size exceeded" | 16 MiB | `SnappyParameters.cs` l.10; `ZeroNettyP2PHandler.cs` l.42-57 |
| reth | `MAX_PAYLOAD_SIZE`; `snap::raw::decompress_len` read before decompression | 16 MiB | `eth-wire/src/p2pstream.rs` l.37, l.659-667 |
| Erigon | `snappy.DecodedLen` compared with `maxUint24` before decoding -> `errPlainMessageTooLarge` (same code as Geth) | 16,777,215 B | `p2p/rlpx/rlpx.go` l.153-158 |
| Besu | `uncompressedLength >= 0xFFFFFF` -> `FramingException` -> disconnect | 0xFFFFFF | `Framer.java` l.325-337; `RlpxFrameConstants.java` l.21 |

**Without it.** The node allocates first and checks later. One message per connection would then be enough to exhaust
memory. All five clients have the check; it has been part of RLPx since Snappy was added (EIP-706, 2017).

</details>

<details>
<summary><strong>B2. Authenticate before processing</strong> - forged frames and poisoned handshake keys</summary>

**Threat.** Injected or corrupted frames reach the decoder, or a malformed key in the RLPx handshake crashes the node
or leaks its secret.

**Measure.** Verify the header MAC and the frame MAC before decrypting and decoding; validate the remote ephemeral
public key before using it.

**Specified in.** `rlpx.md`: MAC verification "should be done before decrypting `header-ciphertext` and
`frame-ciphertext`"; "Either side may disconnect if authentication of the first framed packet fails."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `hmac.Equal` on header MAC and frame MAC before use | yes | `p2p/rlpx/rlpx.go` l.170-197 |
| Nethermind | `FrameDecoder.ReadHeader` checks the header MAC before decrypting the header; `CheckPayloadMac` runs before a payload is passed on -> `InvalidFrameException` | yes | `FrameDecoder.cs` l.28-34, l.58-62; `ZeroFrameDecoder.cs` l.100, l.134, l.168 |
| reth | `read_header`: header tag checked before decryption (`TagCheckHeaderFailed`); `read_body`: frame tag checked before decryption (`TagCheckBodyFailed`) | yes | `ecies/src/algorithm.rs` l.648-666, l.709-725 |
| Erigon | `hmac.Equal` on header MAC and frame MAC before use (same code as Geth) | yes | `p2p/rlpx/rlpx.go` l.181, l.203 |
| Besu | `Framer` checks the header MAC and the frame MAC | yes | `Framer.java` l.234-243, l.300-310 |

**Without it.** Geth CVE-2025-24883 (GHSA-q26p-9cq4-7fc2, fixed in 1.14.13): the handshake did not check that the
remote key is on the secp256k1 curve, so a peer could crash the node by "sending an all-zero public key". Geth
CVE-2026-26315 (GHSA-m6j8-rg6r-7mv8, fixed in 1.16.9 and 1.17.0): "an attacker may be able to extract bits of the p2p
node key"; operators were told to rotate node keys. Besu GHSA-v5gq-r843-8f73 concerns "RLPx AES CTR keystream reusage",
the known RLPx design flaw of Chapter 9.

</details>

<details>
<summary><strong>B3. Hello and Disconnect limits</strong> - a huge base-protocol message from an unchecked peer</summary>

**Threat.** `Hello` arrives before any `eth` check. Mallory fills it with thousands of capabilities or a long client
name, so that the node parses and stores a large message from a peer it knows nothing about.

**Measure.** Cap `Hello` at 2 KiB and bound the number of capabilities. Some clients cap every base-protocol message
(`Hello`, `Disconnect`, `Ping`, `Pong`) at 2 KiB; reth caps a `Disconnect` at the 2 bytes that its reason needs.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `baseProtocolMaxMsgSize`, for the first message (`Hello` or `Disconnect`) | 2 KiB | `p2p/peer.go` l.44; `p2p/transport.go` l.204 |
| Nethermind | `BaseProtocolMaxMsgSize`, for every base-protocol message; `MaxCapabilityCount` -> `MessageLimitsBreached` | 2 KiB; 64 capabilities | `P2PProtocolHandler.cs` l.38-42, l.212, l.241 |
| reth | `MAX_INITIAL_HANDSHAKE_SIZE` for the ECIES handshake; `Hello` itself falls under the 16 MiB payload limit; `MAX_DISCONNECT_PAYLOAD_SIZE`: a `Disconnect` whose declared decompressed size is larger -> `MessageTooBig` | 2,048 B; 2 B | `ecies/src/codec.rs` l.11-14; `eth-wire/src/p2pstream.rs` l.39-41, l.669-676 |
| Erigon | `baseProtocolMaxMsgSize` | 2 KiB | `p2p/peer.go` l.49; `p2p/transport.go` l.164 |
| Besu | `MAX_HELLO_MESSAGE_SIZE` | 2 KiB | `DeFramer.java` l.66 |

**Without it.** The sources record no incident. A `Hello` without its own limit is bounded only by the 16 MiB of B1,
which is a large budget for a message that normally needs a few hundred bytes.

</details>

<details>
<summary><strong>B4. The eth message limit (about 10 MiB)</strong> - a message too big to judge cheaply</summary>

**Threat.** A 16 MiB message must be buffered and decoded in full before the node can tell whether it is valid. Many
such messages from many peers fill memory.

**Measure.** Reject any `eth` message above about 10 MiB and disconnect the sender.

**Specified in.** `execution/eth.md`, Basic Operation: "Client implementations should enforce limits on protocol message
sizes. The underlying RLPx transport limits the size of a single message to 16.7 MiB. The practical limits for the eth
protocol are lower, typically 10 MiB. If a received message is larger than the limit, the peer should be
disconnected."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxMessageSize`, checked for every message and for `Status` | 10 MiB | `eth/protocols/eth/protocol.go` l.52; `eth/protocols/eth/handler.go` l.275 |
| Nethermind | no separate inbound `eth` limit found; only the RLPx cap applies | 16 MiB | `SnappyParameters.cs` l.10 |
| reth | `MAX_MESSAGE_SIZE` -> `EthStreamError::MessageTooBig` | 10 MiB | `eth-wire-types/src/message.rs` l.30; `eth-wire/src/ethstream.rs` l.163-164 |
| Erigon | `maxMessageSize` -> `DiscSubprotocolError` | 10 MiB | `p2p/protocols/eth/protocol.go` l.55-57 |
| Besu | `maxMessageSize` in `DeFramer` after `Hello`; `Transactions` capped separately | 10 MiB; 1 MiB for `Transactions` | `DeFramer.java` l.133-162; `EthProtocolConfiguration.java` l.24-25 |

**Without it.** The limit is old client practice: EIP-2464 (2020) already speaks of "the 10MB `devp2p` network packet
limit", and the specification wrote it down later. The limits do not agree everywhere. Nethermind may send block-body
responses up to its `HardOutgoingBodiesMessageSizeLimit` of 15 MiB, which Geth and Erigon would reject; whether such a
response ever happens depends on a single body exceeding the 2 MiB soft limit.

</details>

<details>
<summary><strong>B5. Item-count limits per inbound message</strong> - one message, a million lookups</summary>

**Threat.** One message carries hundreds of thousands of small items. A 10 MiB announcement holds about
10,485,760 / 33 ≈ 317,750 hashes, and each may cost a lookup, an allocation and a scheduling decision.

**Measure.** Cap the number of items per message. Requests above the cap are clamped (served partly) or punished.

**Specified in.** Only soft recommendations: 4,096 items for `NewPooledTransactionHashes`, 256 hashes for
`GetPooledTransactions`, 64 hashes for `GetCells`. For requests, `execution/eth.md` adds: "The recipient may enforce an
arbitrary limit on the response (size or serving time), which must not be considered a protocol violation." Treating a
larger message as a violation is client policy beyond the specification.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `Transactions` above `maxTransactionAnnouncements` -> "too many transactions", disconnect; announcements: no limit in the handler (the fetcher keeps 4,096 per peer, F2); `GetBlockHeaders` clamped | 5,000 transactions; 1,024 headers | `eth/protocols/eth/protocol.go` l.55; `eth/protocols/eth/handlers.go` l.689-691 |
| Nethermind | `RlpLimit` per message: `MaxHashesFetch` for `Transactions`, `GetPooledTransactions`, eth/68 announcements, `GetReceipts`, `GetCells`, `NewBlockHashes`; eth/72 announcements `MaxCount`; `MaxBodyHashesPerRequest` for `GetBlockBodies`; incoming `BlockHeaders` `MaxHeaderFetch`, `BlockBodies` `MaxBodyFetch`; more than 1,024 headers requested -> `EthSyncException` | 16,384; 4,096; 1,024; 512; 256; violations disconnect | `NethermindSyncLimits.cs` l.8-12; `NewPooledTransactionHashesMessage72.cs` l.17; `SyncPeerProtocolHandlerBase.cs` l.345-348 |
| reth | no count limit on `Transactions` (decode budget, B8); none in the announcement decoder (fetcher 4,096 per peer); `GetPooledTransactions` truncated; headers and bodies clamped | 256 hashes; 1,024 | `network/src/transactions/mod.rs` l.1150-1172; `network/src/eth_requests.rs` l.50-120 |
| Erigon | announcement above `maxHashesPerMsg` -> kick; `NewBlockHashes` above `maxBlockHashesPerMsg` -> disconnect; `GetPooledTransactions` serves at most 256; headers and bodies clamped | 4,096; 4,096; 256; 1,024 | `txnprovider/txpool/fetch.go` l.1023-1068, l.1096-1098; `p2p/sentry/sentry_grpc_server.go` l.387-421, l.577-593 |
| Besu | `DEFAULT_MAX_TRANSACTIONS_PER_MESSAGE`, `DEFAULT_MAX_ANNOUNCEMENTS_PER_MESSAGE` (rejected when decoding; an announcement message larger than the encoding of 4,096 entries -> disconnect, 0x02); serving clamps headers, bodies, receipts, pooled transactions | 4,096; 4,096; 512 / 128 / 256 / 256 | `EthProtocolConfiguration.java` l.24-34; `TransactionAnnouncementDecoder.java` l.89-92; `NewPooledTransactionHashesMessageHandler.java` l.61-69 |

**Without it.** The 10 MiB limit of B4 still bounds each message, but 317,750 lookups per message, repeated by every
peer, cost far more CPU and disk than any honest exchange needs. The sources record no incident.

</details>

> **Design decision: clamp an oversized message, or treat it as a violation**
>
> - **The question.** A request asks for more than the node will serve, or a push carries more items than the node
>   wants to accept. Serve or accept part of it, or disconnect? Decided client by client; the specification speaks only
>   to the responder.
> - **The options.** (a) Clamp: serve what the limit allows and ignore the rest (all five for `GetPooledTransactions`;
>   Geth, reth, Erigon and Besu for `GetBlockHeaders`). (b) Disconnect above a threshold (Nethermind for more than 1,024
>   requested headers and more than 16,384 hashes; Erigon and Besu for more than 4,096 announcements; Geth for more than
>   5,000 transactions in one `Transactions` message).
> - **The choice and the reason.** For responses, the specification chose (a) in 2020. EIP-2464: "the recipient may
>   enforce an arbitrary cap on the reply (size or serving time), which **must not** be considered a protocol
>   violation." It says nothing about punishing the sender of a large message, so clients chose (b) where they judged
>   that no honest client exceeds the number. The sources give no written argument for each threshold.
> - **If we had chosen differently.** With (a) everywhere, Mallory may send 10 MiB announcements of about 317,750
>   hashes, one after another, and the node parses each one before it drops the excess. With (b), the thresholds must
>   agree, and they do not: an eth/68 announcement of 5,000 hashes is accepted by Nethermind (limit 16,384) and by Geth
>   (no handler limit), but disconnects the sender at Erigon and Besu (limit 4,096). The soft limit of 4,096 in
>   `execution/eth.md` is a recommendation, so a client that sends 5,000 breaks no rule and still loses peers.
> - **Status.** Mainnet: client behaviour at the commits of Table 10.4. No normative inbound item limit exists
>   (Section 10.17.13).

<details>
<summary><strong>B6. Count versus bytes before allocation</strong> - a list header that lies</summary>

**Threat.** An RLP list header, or a count inside a message, claims N items. A naive decoder allocates room for N
objects before it reads them.

**Measure.** Check that N items can fit in the bytes actually present (each item has a minimum encoded size), or cap
every array, before allocating.

**Specified in.** Earlier specifications are silent. Two drafts now require it: EIP-8408 (eth/73) says implementations
"MUST validate the transaction count, mask count, identifiers, and canonical mask-table ordering before allocating
cell-response storage"; EIP-8479 (a draft still in EIPs pull request #12604, not merged at the commit of Table 10.4)
says clients must "enforce fixed-width deserialization and list bounds before allocating or hashing".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `checkBodyItemCounts`, `checkReceiptItemCounts`: the claimed count must fit in the encoded size; lists stay `rlp.RawList` until checked | `minTxEncodedSize = 1 + 9`, `minWithdrawalEncodedSize = 1 + 3 + 21`, `minReceiptEncodedSize = 1 + 4` | `eth/protocols/eth/handlers.go` l.410-439; `eth/protocols/eth/protocol.go` l.110-350 |
| Nethermind | `Rlp.GuardLimit`: a count may not exceed the bytes left (one byte per item) nor the limit; `RlpLimit` per field; `RlpLimit.DefaultLimit` per array ("We shouldn't allocate any single array bigger than 4M"); transactions per body `MaxBlockGas / GasCostOf.TransactionEip2780 + 1`, logs per receipt `MaxBlockGas / GasCostOf.Log + 1`, uncles 2, withdrawals 64,000 | default 4,194,304 elements per array (written `4.MiB`); `MaxBlockGas` default 1,000,000,000 | `RlpLimit.cs` l.11-12, l.20, l.47; `BlockBodyDecoder.cs` l.21-30 |
| reth | responses: item count compared with the request before decoding (C4); other messages: decode memory budget (B8) | - | `eth-wire/src/ethstream.rs` l.220-263 |
| Erigon | not found beyond the RLP library's length checks | - | - |
| Besu | not found beyond the RLP library's length checks | - | - |

**Without it.** Allocation is driven by a number the attacker writes. A body that claims 10 million transactions in
1 KiB of data would make the decoder reserve memory for 10 million objects. Geth's minimum sizes turn the claim into a
simple test: 1 KiB can hold at most 1,024 / 10 = 102 transactions.

</details>

<details>
<summary><strong>B7. Length prefixes within the input; canonical RLP only</strong> - lengths that point past the end</summary>

**Threat.** An RLP length prefix larger than the message forces a large read or allocation. A non-canonical encoding
gives one value two encodings, so that hashes computed over the bytes and over the decoded value disagree.

**Measure.** Check every declared length against the remaining input; reject non-canonical sizes and integers; make
the decoder consume exactly the bytes that were verified.

**Specified in.** Implementation only: no `eth` text requires it. RLP's canonical form is explained in Chapter 3.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `rlp.NewStream(msg.Payload, uint64(msg.Size))`: `ErrValueTooLarge`, `ErrCanonSize`, `ErrCanonInt`, `ErrElemTooLarge` | bad RLP -> disconnect, 0x02 | `p2p/message.go` l.55; `rlp/decode.go` l.42-53 |
| Nethermind | RLP reader with limit checks: `RlpLimitException` -> `MessageLimitsBreached`; other decoding exceptions -> `Exception`; static and trusted peers are not disconnected for exceptions | 0x02 for limits; 0x10 for other bad RLP | `Rlp.cs` l.711-780; `ZeroNettyP2PHandler.cs` l.173-197 |
| reth | `alloy_rlp` 0.3.16 `Header::decode`: payload length checked against the remaining input (`InputTooShort`), `NonCanonicalSize`, `NonCanonicalSingleByte`, `LeadingZero` in length prefixes; a message that leaves bytes unread -> `UnexpectedLength`; decode errors are protocol breaches | disconnect, `ProtocolBreach` 0x02 | alloy-rs/rlp v0.3.16 `crates/rlp/src/header.rs` l.21-75, `crates/rlp/src/decode.rs` l.251-265; `eth-wire-types/src/message.rs` l.813-814; `eth-wire/src/errors/eth.rs` l.97-112 |
| Erigon | same library as Geth (fork) | bad RLP -> 0x02 | `rlp/` |
| Besu | `RLPException` -> `BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED` | disconnect, 0x02 | `EthProtocolManager.java` l.315-336 |

**Without it.** Besu advisory GHSA-mp5j-q856-vvx7 (published 2026-11-18, fixed in 26.11.0): the eth/69 receipt
decoders "did not close the receipt list", so "data appended to a receipt was not covered by the root check and still
reached storage". A malicious peer could make a syncing Besu node's receipts for some blocks unreadable, and the damage
persisted across restarts.

</details>

<details>
<summary><strong>B8. Memory budgets while decoding</strong> - many maximal messages at once</summary>

**Threat.** Many peers send maximal transaction messages at the same moment. Decoded transactions take more memory
than their encoding, and they wait in queues before the pool processes them.

**Measure.** Charge decoded or queued bytes against a budget per message, per peer or per node; drop what exceeds it.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | eth/72 blob buffer: `maxBufferedPeerBytes`, `maxBufferedBytes`, `bufferLifetime` | 16 MiB per peer, 128 MiB in total, 2 min | `core/txpool/blobpool/buffer.go` l.50-62 |
| Nethermind | `InboundTransactionBudget`: each `Transactions` or `PooledTransactions` message reserves max(uncompressed bytes, 768 B per transaction, 4,096 B minimum) until its transactions are submitted; over budget -> message ignored ("inbound byte budget exhausted") | `PeerLimit` 16 MiB, `GlobalLimit` 64 MiB | `InboundTransactionBudget.cs` l.22-51; `Eth62ProtocolHandler.cs` l.253-262 |
| reth | `TX_MEMORY_BUDGET_MULTIPLIER`: decoding of `Transactions` and `PooledTransactions` stops at 2 x 10 MiB decoded, the rest is "silently dropped"; `DEFAULT_TX_MANAGER_CHANNEL_MEMORY_LIMIT_BYTES` on the channel to the transaction manager (events dropped when full); `DEFAULT_MAX_COUNT_PENDING_POOL_IMPORTS` and `DEFAULT_MAX_BYTE_SIZE_PENDING_POOL_IMPORTS` (at the limit, fetching pauses and pushed transactions beyond the remaining capacity are skipped; one request's worth stays reserved for fetched ones) | 20 MiB per message; 1 GiB; 4,096 transactions / 256 MiB | `eth-wire-types/src/message.rs` l.32-39; `network/src/transactions/constants.rs` l.39-64; `network/src/transactions/mod.rs` l.506-549, l.1405-1423; `network/src/manager.rs` l.498-510 |
| Erigon | outbound queue per peer (D5) | 16 MiB | `p2p/sentry/sentry_grpc_server.go` l.71-75 |
| Besu | queued transaction messages older than `DEFAULT_TX_MSG_KEEP_ALIVE` dropped unprocessed; the queue of transaction tasks holds `TX_WORKER_CAPACITY`, and when it is full `BoundedQueue` drops the oldest task | 60 s; 1,000 tasks | `TransactionPoolConfiguration.java` l.42; `NewPooledTransactionHashesMessageProcessor.java` l.75-97; `EthScheduler.java` l.52, l.82-86; `BoundedQueue.java` l.39-45 |

**Without it.** Each message passes B4, yet together they do not fit. With 34 inbound peers and 10 MiB each, the queue
could hold 340 MiB of encoded transactions, more once decoded. The budgets turn this into a fixed ceiling: 64 MiB in
Nethermind, whatever the number of peers.

</details>

<details>
<summary><strong>B9. Transaction type checks</strong> - unknown types used to avoid penalties</summary>

**Threat.** Mallory sends transactions of undefined types to escape the rules for invalid transactions, or a known type
with a payload that does not decode.

**Measure.** Unknown type: disconnect. Known type with an invalid payload: disconnect (EIP-2976) or discard
(`execution/eth.md`); the two texts disagree.

**Specified in.** `execution/eth.md`: "Implementations should disconnect peers sending transactions of unknown type."
EIP-2976: "If a client receives a `TransactionType` it doesn't recognize via any message, it **SHOULD** disconnect the
peer that sent it" and "If a client receives a `TransactionPayload` that isn't valid for the `TransactionType`, it
**SHOULD** disconnect the peer that sent it." The conflict with the discard rule of `execution/eth.md` is devp2p issue
#311 (opened 2026-11-22, open).

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | full transactions must decode, else message error; unknown types in announcements skipped silently | disconnect / skip | `eth/handler.go` l.240-247; `eth/fetcher/tx_fetcher.go` l.296-298 |
| Nethermind | unknown types in announcements skipped; `AcceptTxResult.Invalid` ("Transaction format is invalid") -> `InvalidTxReceived` | skip / disconnect, 0x10 | `Eth68ProtocolHandler.cs` l.292-301; `TxFloodController.cs` l.92-100 |
| reth | announcement with an unknown type byte -> `BadAnnouncement` (`TypedStrictFilter`); decode failure -> protocol breach | -1,024 / disconnect | `network/src/transactions/config.rs` l.329-356 |
| Erigon | malformed `Transactions` or `PooledTransactions` -> kick; delivered type differs from the announced type -> kick | disconnect | `txnprovider/txpool/fetch.go` l.708-738, l.1135-1205 |
| Besu | `RLPException` | disconnect, 0x02 | `EthProtocolManager.java` l.309-336 |

**Without it.** EIP-2976 explains the trap: if unknown types were merely discarded, an attacker could send undefined
types to avoid being disconnected for spam. Its Security Considerations add that ignoring the disconnect rule "should
be limited to trusted peers only" (H4).

</details>

<details>
<summary><strong>B10. Unknown message codes</strong> - messages the negotiated version does not have</summary>

**Threat.** A peer sends a message ID that the negotiated version does not define: a removed message such as
`GetNodeData`, a code from a newer version, or random bytes.

**Measure.** Treat a code outside the negotiated version as a protocol error and disconnect.

**Specified in.** Implementation only: no `eth` text states it; `rlpx.md` only assigns the ID ranges.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | no handler (including 0x01 and 0x07 on current versions) -> `errInvalidMsgCode` | disconnect, 0x10 | `eth/protocols/eth/handler.go` l.204-264, l.308 |
| Nethermind | "Unknown message type" | `BreachOfProtocol` 0x02 | `ZeroProtocolHandlerBase.cs` l.30-38 |
| reth | `MessageError::Invalid(version, id)` for messages not in the negotiated version; the decode error counts as a protocol breach | disconnect, `ProtocolBreach` 0x02 | `eth-wire-types/src/message.rs` l.160-230; `eth-wire/src/errors/eth.rs` l.97-112 |
| Erigon | unknown code | `DiscSubprotocolError` 0x10 | `p2p/sentry/sentry_grpc_server.go` l.664-669 |
| Besu | `isValidMessageCode` (the code must be in the negotiated version's message set) -> `BREACH_OF_PROTOCOL_INVALID_MESSAGE_CODE_FOR_PROTOCOL` | disconnect, 0x02 | `NetworkRunner.java` l.175-189; `EthProtocol.java` l.74-77 |

**Without it.** A client that ignores unknown codes cannot tell a newer peer from a broken one, and it keeps a peer
that sends bytes it never asked for. The sources record no incident.

</details>

### 10.17.3 Group C: pairing requests and responses, timeouts, stalling peers

Every request the Lisbon node sends creates state: the node must remember it until the answer comes, and match each
answer to its request. Mallory can attack both sides of this. As a responder, she accepts requests and never answers,
so that the node's sync or fetcher waits on her. Or she pushes "responses" that nobody asked for, to inject data or to
waste processing. The defences are request IDs (Section 10.6), a table of outstanding requests per peer, and
deadlines. The hard question is the honest peer that is only slow: a node that disconnects every late answer loses
good peers on exactly the days when the network is busy.

<details>
<summary><strong>C1. Request IDs</strong> - responses that could belong to any request</summary>

**Threat.** Responses without identifiers are ambiguous, empty ones most of all (Section 10.6.1). A spoofed or
replayed response could be matched to the wrong request.

**Measure.** The requester chooses a 64-bit request ID; the responder copies it into the response.

**Specified in.** EIP-2481 (eth/66). `execution/eth.md`: the responding "peer must mirror the value in the `request-id`
element of the response message."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `id := rand.Uint64()` | random 64-bit | `eth/protocols/eth/peer.go` l.289, l.327 |
| Nethermind | `MessageConstants.Random.NextLong()` | random 64-bit | `Eth66Message.cs` l.12 |
| reth | counter `next_id` per session, incremented by one; responses matched in `inflight_requests` | sequential | `network/src/session/active.rs` l.154, l.180, l.217-219 |
| Erigon | `rand.Uint64` for sync fetches; transaction-pool retries start at `initialRequestID = 1` | random / sequential | `execution/p2p/fetcher_config.go` l.28; `txnprovider/txpool/fetch.go` l.71-73 |
| Besu | sequential per peer and message type, from 1 ("some clients have issues encoding zero") | sequential | `RequestManager.java` l.40-41, l.64 |

**Without it.** Every client would need heuristic matching code (Section 10.6.2). Random IDs make a pending ID hard to
guess, but on an authenticated RLPx connection only the peer itself can answer, so sequential IDs cost no security.

</details>

<details>
<summary><strong>C2. Unsolicited and mismatched responses</strong> - answers to questions nobody asked</summary>

**Threat.** A peer pushes response messages that answer no request, to inject data into a sync pipeline or to waste
the receiver's decoding and validation.

**Measure.** Accept a response only if it matches an outstanding request by ID and message type; punish or drop the
rest.

**Specified in.** Not stated explicitly; `execution/eth.md` says only that the responder must mirror the ID.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | tracker `Fulfil`: unknown ID -> `ErrNoMatchingRequest`, wrong code -> `ErrCodeMismatch`, too many items -> `ErrTooManyItems` (the handler returns the error); a response the dispatcher cannot place (`errDanglingResponse`, wrong type) is then dropped silently | disconnect, 0x10 / drop | `p2p/tracker/tracker.go` l.204-228; `eth/protocols/eth/handlers.go` l.356; `eth/protocols/eth/dispatcher.go` l.190-191, l.304-321 |
| Nethermind | ID peeked before decoding; unknown ID for headers, bodies, receipts -> `SubprotocolException` "Received a response to ... that has not been requested"; uncorrelated `PooledTransactions` ignored | disconnect, 0x10 (not for static or trusted peers) / ignore | `MessageDictionary.cs` l.22-90, l.352; `Eth66ProtocolHandler.cs` l.103-106; `ZeroNettyP2PHandler.cs` l.173-197 |
| reth | the stream rejects a response whose ID is not pending or whose type differs (`UnsolicitedResponse`) before decoding it; unsolicited transactions inside a matched `PooledTransactions` -> `BadTransactions` | disconnect, `ProtocolBreach` 0x02; -16,384 | `eth-wire/src/ethstream.rs` l.227-263; `network/src/session/active.rs` l.970-995; `network/src/transactions/fetcher.rs` l.835-852 |
| Erigon | sync responses filtered by peer and request ID, others dropped silently; `PooledTransactions` processed without an ID check, like a broadcast | ignore | `execution/p2p/fetcher_base.go`; `txnprovider/txpool/fetch.go` |
| Besu | response type with no outstanding request -> `BREACH_OF_PROTOCOL_UNSOLICITED_MESSAGE_RECEIVED`; wrong ID while requests are outstanding -> useless response | disconnect, 0x02 / 5 useless per minute -> disconnect | `EthPeer.java` l.411-415; `EthProtocolManager.java` l.289-296; `RequestManager.java` l.80-82 |

**Without it.** A pushed `BlockBodies` or `Receipts` would enter processing as if requested, and the receiver would
validate data it never wanted. Erigon's choice for `PooledTransactions` shows the narrow case where tolerance is
cheap: an unrequested `PooledTransactions` is no worse than a `Transactions` push, which is allowed anyway.

</details>

<details>
<summary><strong>C3. Late responses</strong> - an honest peer that answers after the deadline</summary>

**Threat.** An honest but slow peer answers after the requester has given up. Punishing it costs good peers; ignoring
all late answers lets Mallory answer late on purpose without cost.

**Measure.** Decide, per client, whether a response after the deadline is matched, ignored or punished.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | tracker keeps requests `5*time.Minute`; a response after that has no entry -> disconnect; responses to requests the node cancelled itself are discarded silently | 5 min | `eth/protocols/eth/peer.go` l.105; `eth/protocols/eth/dispatcher.go` l.204-214 |
| Nethermind | requests expire after `Timeouts.Cleanup`; expired IDs kept in a tombstone cache, a late response is "Ignored late ... response" ("we don't want to do too much as that decrease number of peers") | 15 s; `ExpiredRequestCacheCapacity` 128 | `MessageDictionary.cs` l.22-90, l.250; `Timeouts.cs` (Nethermind.Network) l.11 |
| reth | request failed locally at its timeout, but kept until `PROTOCOL_BREACH_REQUEST_TIMEOUT` | 2 min | `network-types/src/session/config.rs` l.17; `network/src/session/active.rs` l.740-760 |
| Erigon | responses filtered by peer and request ID; late answers are filtered out | ignored | `execution/p2p/fetcher_base.go` l.294, l.509-511 |
| Besu | a timed-out request is closed and no longer counts as outstanding; a late answer counts as useless if other requests of that type are outstanding, and as unsolicited (`BREACH_OF_PROTOCOL_UNSOLICITED_MESSAGE_RECEIVED`) if none are | 5 useless per minute -> disconnect / disconnect, 0x02 | `RequestManager.java` l.80-82, l.205-216; `EthPeer.java` l.411-415; `PeerReputation.java` l.36-42 |

**Without it.** Without any rule, either every late answer becomes an "unsolicited response" (C2) and disconnects an
honest peer, or late answers are matched forever and the tracking table never shrinks.

</details>

> **Design decision: disconnect on a late response, or ignore it**
>
> - **The question.** A response arrives after the requester's deadline. Is the peer broken, or only slow? Each client
>   team answered for itself; no specification addresses it.
> - **The options.** (a) Match late answers for a long window and disconnect only after it (Geth: 5 minutes; reth
>   closes the session if no answer comes within 2 minutes). (b) Ignore late answers with no penalty (Nethermind, with
>   128 tombstones of expired IDs; Erigon). (c) Count late answers as useless and disconnect after a few (Besu: 5 per
>   minute; but a late answer when no other request of that type is outstanding is unsolicited and disconnects at once).
> - **The choice and the reason.** The clients split. Nethermind states its reason in a code comment: punishing late
>   answers would "decrease number of peers". Geth's long window has the same effect in practice: within 5 minutes a
>   late answer is still matched, so only a peer that answers absurdly late, or answers twice, is disconnected.
> - **If we had chosen differently.** A short deadline with disconnection would hit home nodes first. A peer on the
>   Lisbon uplink of 20 Mbit/s needs 10,485,760 × 8 / 20,000,000 ≈ 4.2 s just to transmit one 10 MiB eth/70
>   `Receipts` response; behind other traffic on a busy day it can pass Nethermind's 10 s request timeout, and a
>   strict client would drop an honest peer for it. Pure tolerance (b) has the opposite cost: Mallory can answer every
>   request just after the deadline and keep her slot, and each such request costs the victim one timeout before it
>   asks elsewhere. Option (c) bounds that abuse at a few late answers per minute, at the price of occasionally
>   dropping a slow honest peer.
> - **Status.** Mainnet: client behaviour at the commits of Table 10.4. Not specified.

<details>
<summary><strong>C4. Response item count and order</strong> - more answers than questions</summary>

**Threat.** A response contains more items than were requested, or items in a different order, so that the requester
stores data it did not ask for or cannot tell which request item was skipped.

**Measure.** A response must not contain more items than requested; `PooledTransactions` must keep the request order.

**Specified in.** `execution/eth.md`, PooledTransactions: "The transactions must be in same order as in the request, but
it is OK to skip transactions which are not available." Item counts are implied by the request.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `ErrTooManyItems` for every tracked response | disconnect | `p2p/tracker/tracker.go` l.204-228 |
| Nethermind | "more block bodies than requested" -> `BreachOfProtocol`; more receipts than requested -> disconnect; header hash not matching the request -> `UnexpectedHeaderHash` | disconnect | `SyncPeerProtocolHandlerBase.cs` l.115, l.195; `Eth70ProtocolHandler.cs` l.328 |
| reth | `ResponseExceedsRequest`: the stream counts the items of every response before decoding and rejects more than were requested | disconnect, `ProtocolBreach` 0x02 | `eth-wire/src/ethstream.rs` l.255-262; `eth-wire/src/errors/eth.rs` l.97-112 |
| Erigon | `ErrTooManyHeaders`, `ErrTooManyBodies` -> kick | disconnect | `execution/p2p/fetcher_penalizing.go` |
| Besu | `TOO_MANY_RESULTS_RETURNED`; order check for pooled transactions `RESULTS_DO_NOT_MATCH_QUERY` (useless response) | validation failure | `PeerTaskValidationResponse.java` l.22-28; `GetPooledTransactionsFromPeerTask.java` l.136-185 |

**Without it.** The order rule is what lets a requester learn which hashes were skipped (Section 10.5.2). A response
that breaks it makes rescheduling guesswork; a response with extra items lets the responder push data through the
request path.

</details>

<details>
<summary><strong>C5. Outstanding requests per peer</strong> - unbounded tracking state</summary>

**Threat.** Locally: if the node never caps the requests it tracks, a bug or an attacker that makes it "spin requests"
grows the tracking table without end. Remotely: a peer that receives too many requests at once is overloaded.

**Measure.** Cap the number of requests in flight per peer, per message type or per node.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxTrackedPackets` failsafe ("should never be hit unless an attacker figures out a way to spin requests") -> `ErrLimitReached`; transaction fetcher keeps one request in flight per peer | 10,000 per peer; 1 | `p2p/tracker/tracker.go` l.37-40 |
| Nethermind | `MaxConcurrentRequest` per message type ("largely to prevent unexpected OOM") | 32 | `MessageDictionary.cs` l.28 |
| reth | `DEFAULT_MAX_COUNT_CONCURRENT_REQUESTS_PER_PEER` and `DEFAULT_MAX_COUNT_CONCURRENT_REQUESTS` for `GetPooledTransactions` | 1 per peer; 130 in total | `network/src/transactions/constants.rs` l.67-150 |
| Erigon | `maxPermitsPerPeer`; transaction-pool `maxRetryRequestsPerPeer` | 4; 8 | `p2p/sentry/sentry_grpc_server.go` l.70; `txnprovider/txpool/fetch.go` l.50-85 |
| Besu | per-peer request managers | limit not found | `RequestManager.java` |

**Without it.** Memory for tracking grows with the attacker's ability to trigger requests. One request in flight per
peer, as in the Geth and reth transaction fetchers, also has a functional reason: the node always knows exactly what a
reply is missing (Chapter 11).

</details>

<details>
<summary><strong>C6. Timeouts and stalling peers</strong> - a peer that takes requests and never answers</summary>

**Threat.** A peer accepts requests and never answers, or answers very slowly. It holds sync or fetch slots and delays
the node.

**Measure.** Give each request a deadline; on timeout, ask another peer and penalise or drop the slow one.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | transaction fetch `txFetchTimeout`: hashes go to other announcers, peer never asked again, not dropped; downloader adaptive TTL `rttMinEstimate` .. `rttMaxEstimate`, `ttlScaling` 3, `ttlLimit`; `timeoutGracePeriod` -> "Peer stalling, dropping" | 5 s; 2-20 s, at most 1 min; 2 min | `eth/fetcher/tx_fetcher.go` l.89, l.751-790; `p2p/msgrate/msgrate.go`; `eth/downloader/fetchers_concurrent.go` l.34, l.210-218 |
| Nethermind | `Timeouts.Eth`: request cancelled, transfer speed 0 recorded, no direct disconnect; weak peers put to sleep after `SleepThreshold` failures; retry cache asks another announcer after `DefaultTimeoutMs` | 10 s; 2; 3.5 s | `Timeouts.cs` (Nethermind.Synchronization) l.10; `ZeroProtocolHandlerBase.cs` l.79-118; `PeerInfo.cs` l.20; `RetryCache.cs` l.23 |
| reth | adaptive timeout 3 x RTT between `MINIMUM_TIMEOUT` and `MAXIMUM_TIMEOUT`, starting at `INITIAL_REQUEST_TIMEOUT`; reputation `Timeout`; no answer within 2 min -> session closed as a protocol violation | 2-20 s; -4,096; 2 min | `network/src/session/active.rs` l.61-71, l.740-760 |
| Erigon | sync `responseTimeout`, `maxRetries`; transaction pool `txFetchTimeout` | 10 s, 1 retry; 5 s | `execution/p2p/fetcher_config.go` l.23-29; `txnprovider/txpool/fetch.go` l.50-85 |
| Besu | `DEFAULT_P2P_PEER_TASK_TIMEOUT`; `TIMEOUT_THRESHOLD` timeouts per (protocol, request code) -> disconnect `TIMEOUT` (score -10), otherwise -1 per timeout | 5 s; 5 | `NetworkingConfiguration.java` l.28; `PeerReputation.java` l.41, l.66-85 |

**Without it.** A single silent peer could stop a sync that waits for its answer. Geth's transaction fetcher shows the
mildest repair: the request stays "dangling, but never expire", and because only one request may be in flight per peer,
that peer is never asked again (F6).

</details>

### 10.17.4 Group D: serving, amplification and disk load

Serving is where a small message buys a large one. A `GetBlockHeaders` request by hash is at most 49 bytes: a 1-byte
list prefix, a request ID of up to 9 bytes, a second list prefix, a 33-byte hash, and three small integers
(1 + 9 + 1 + 33 + 3 + 1 + 1 = 49). The answer may be 2 MiB, about 2,097,152 / 49 ≈ 42,800 times larger. This ratio is
called **amplification**. On the Lisbon node's 20 Mbit/s uplink, one 2 MiB response takes 2,097,152 × 8 / 20,000,000
≈ 0.84 s. If Mallory sends ten such requests per second, the node would need 8.4 s of upload every second: it cannot
serve anybody else. Other requests cost disk instead of bytes: 1,024 unknown hashes produce an empty answer and 1,024
database lookups. The defences cap each response by bytes and by lookups, serve only what is cheap to find, and give
the server the right to refuse.

<details>
<summary><strong>D1. The soft response limit (2 MiB) and what "soft" means</strong> - small request, huge answer</summary>

**Threat.** A small request makes the server read and send megabytes (amplification), or one long response blocks the
connection for everything else on it.

**Measure.** Stop appending items once the response reaches about 2 MiB. A **soft limit** decides when to stop adding
items; it is not a maximum for one item, so a single item may exceed it.

**Specified in.** `execution/eth.md`: "clients should also impose 'soft' limits on the requests and responses which they
send", with 2 MiB for `BlockHeaders`, `BlockBodies`, `Receipts`, `BlockAccessLists` and `Cells`. The clearest
definition is in EIP-8159: the soft limit "governs when to stop appending additional items, not the maximum size of an
individual item."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `softResponseLimit`, tested as `bytes >= softResponseLimit` before each append (may overshoot by one item) | 2 MiB | `eth/protocols/eth/handler.go` l.37; `eth/protocols/eth/handlers.go` l.72, l.238, l.280, l.314, l.664, l.827 |
| Nethermind | `SoftOutgoingMessageSizeLimit`; hard limits `HardOutgoingReceiptsMessageSizeLimit`, `HardOutgoingBodiesMessageSizeLimit` | 2 MiB soft; 10 MiB, 15 MiB hard | `SyncPeerProtocolHandlerBase.cs` l.38-40 |
| reth | `SOFT_RESPONSE_LIMIT`; receipts: whole blocks until the limit, the crossing block cut with `lastBlockIncomplete` only if it would overflow the message | 2 MiB | `network/src/eth_requests.rs` l.87, l.326-390 |
| Erigon | `softResponseLimit`, "soft, per-block-boundary limit ... the current block is still included in full"; `Eth70ResponseSizeLimit = maxMessageSize - 512` | 2 MiB | `p2p/protocols/eth/handler.go` l.30-73 |
| Besu | responses bounded by `maxMessageSize` and the count caps; no 2 MiB soft limit found in `EthServer` | 10 MiB | `EthServer.java` l.75-200 |

**Without it.** The amplification of the group text grows fivefold: a 10 MiB response takes about 4.2 s of the Lisbon
uplink. The specification also gives the functional reason: limits ensure that "block synchronization and transaction
exchange work smoothly over the same peer connection".

</details>

> **Design decision: soft limits or hard limits on response size**
>
> - **The question.** How large may one response be? Each client decides when it serves; the specification
>   recommends a soft 2 MiB.
> - **The options.** (a) A soft limit: stop adding items once the total reaches 2 MiB; one item may exceed it (Geth,
>   Erigon, reth, and Nethermind with extra hard caps). (b) Fill responses up to the message cap of 10 MiB (Besu). (c) A
>   strict 2 MiB maximum with no overshoot.
> - **The choice and the reason.** (a) is the specification's recommendation and the majority practice.
>   `execution/eth.md` gives the reason: limiting requests and responses "ensures that concurrent activity, e.g. block
>   synchronization and transaction exchange work smoothly over the same peer connection". EIP-8159 rules out (c):
>   "Responses containing a single BAL that exceeds 2 MiB are still valid". The sources give no reason for Besu's
>   choice.
> - **If we had chosen differently.** With (b), one response occupies the Lisbon uplink for about 4.2 s, and every
>   transaction announcement on the same connection waits behind it; the requester must also buffer up to 10 MiB per
>   response before it can check anything. The honest advantage of (b) is fewer round trips: 100 MiB of bodies take
>   10 responses instead of about 50. With (c), an item larger than 2 MiB (a big block body or BAL) could never be
>   served at all.
> - **Status.** Mainnet: (a) in four clients, (b) in Besu, at the commits of Table 10.4.

<details>
<summary><strong>D2. Count and lookup caps when serving</strong> - requests stuffed with junk hashes</summary>

**Threat.** A request full of unknown hashes costs disk lookups but produces no bytes, so a byte limit never stops it.

**Measure.** Cap the number of items served and the number of lookups per request; stop at the first block that is
not held.

**Specified in.** `execution/eth.md` allows it: the number of BALs in one request "may be subject to
implementation-defined limits", and the recipient of `GetPooledTransactions` or `GetCells` "may enforce an arbitrary
limit on the response". No number is required.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxPooledTxServe` ("to bound the work done on requests stuffed with junk hashes"); `maxHeadersServe` ("to limit the number of disk lookups"), `maxBodiesServe`, `maxReceiptsServe`, `maxBALsServe`; lookups capped at twice the item cap; `maxCellsServe` | 4,096; 1,024 each; 2,048 lookups; 4,096 | `eth/protocols/eth/handler.go` l.35-73; `eth/protocols/eth/handlers.go` l.72-73, l.238-244, l.280-291 |
| Nethermind | headers; `MaxReceiptsLookups = 2 * MaxReceiptFetch`; `MaxNumberOfTxsInOneMsg` | 1,024; 512; 256 | `SyncPeerProtocolHandlerBase.cs` l.35, l.345-348; `Eth65ProtocolHandler.cs` l.52 |
| reth | `MAX_HEADERS_SERVE`, `MAX_BODIES_SERVE`, `MAX_RECEIPTS_SERVE`, `MAX_BLOCK_ACCESS_LISTS_SERVE`, `MAX_CELLS_SERVE` | 1,024 each | `network/src/eth_requests.rs` l.50-120 |
| Erigon | `MaxHeadersServe`, `MaxBodiesServe`, `maxReceiptsServe`, `MaxBlockAccessListsServe`; header loop as in Geth | 1,024 each | `p2p/protocols/eth/handler.go` l.30-73 |
| Besu | `DEFAULT_MAX_GET_BLOCK_HEADERS`, `..._BLOCK_BODIES`, `..._RECEIPTS`, `..._BLOCK_ACCESS_LISTS`, `..._POOLED_TRANSACTIONS`; requested count clamped, not punished | 512, 128, 256, 128, 256 | `EthProtocolConfiguration.java` l.26-30; `EthServer.java` l.75-200 |

**Without it.** A 10 MiB `GetPooledTransactions` holds about 317,750 hashes. Without a lookup cap, each one costs a
pool lookup and the response is empty, so the 2 MiB soft limit never triggers.

</details>

<details>
<summary><strong>D3. GetBlockHeaders arithmetic guards</strong> - an overflow that walks the whole chain</summary>

**Threat.** The `limit` and `skip` fields of `GetBlockHeaders` are attacker-chosen integers. An overflow in the
server's arithmetic can turn a small request into a walk over the whole chain.

**Measure.** Return nothing for a count of zero; detect skip overflows; use checked arithmetic; clamp the count.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `query.Amount == 0` returns nothing; hash mode `next <= current` logs "GetBlockHeaders skip overflow attack"; number-mode under- and overflow checks; `maxNonCanonical` bounds ancestor walks | 100 ancestor steps | `eth/protocols/eth/handlers.go` l.49, l.63, l.116-119, l.137, l.146 |
| Nethermind | skip above `int.MaxValue` serves only the first header; more than 1,024 headers -> disconnect | - | `SyncPeerProtocolHandlerBase.cs` l.345-355 |
| reth | `checked_add` / `checked_sub` against skip overflow | - | `network/src/eth_requests.rs` l.200-216 |
| Erigon | Geth's header loop: `maxNonCanonical`, "GetBlockHeaders skip overflow attack" check, lookups capped at 2 x `MaxHeadersServe` | 100 ancestor steps | `p2p/protocols/eth/handlers.go` l.44, l.55-56, l.107-108 |
| Besu | count clamped; genesis bound checked | 512 | `EthServer.java` l.75-200 |

**Without it.** Geth CVE-2024-32972 (GHSA-4xc9-8hmq-j652, fixed in 1.13.15): a `GetBlockHeaders` with a `count` of 0
made `count-1` overflow to `UINT64_MAX`. "This allows an attacker to bypass `maxHeadersServe` and request all headers
from the latest block back to the genesis block", and the node used very large amounts of memory.

</details>

<details>
<summary><strong>D4. Serve transactions from the pool only</strong> - pool requests that hit the disk</summary>

**Threat.** If `GetPooledTransactions` also answered for included transactions, every request could force random
database reads.

**Measure.** Answer from the in-memory pool only; skip unknown hashes.

**Specified in.** EIP-2464: direct access to individual transactions in the database "has no actionable use case, but
would expose costly database reads into the network." The same EIP makes announcements ignore the disk, so that "we can
avoid a DoS griefing by remote transaction announces".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | lookup in the pool only; unknown hashes skipped | pool only | `eth/protocols/eth/handlers.go` l.668-671 |
| Nethermind | pool only, deduplicated | pool only | `Eth65ProtocolHandler.cs` l.139-170 |
| reth | pool only; nothing served to peers the propagation policy excludes | pool only | `network/src/transactions/mod.rs` l.1150-1172 |
| Erigon | pool only | pool only | `txnprovider/txpool/fetch.go` l.1096-1115 |
| Besu | `constructGetPooledTransactionsResponse` from the `TransactionPool` | pool only | `EthServer.java` l.118-122 |

**Without it.** A request of 4,096 hashes of old transactions would cost 4,096 random disk reads. The rule has held
since eth/65 (2020) in all five clients.

</details>

<details>
<summary><strong>D5. Outbound backpressure</strong> - a peer that asks faster than it reads</summary>

**Threat.** Mallory sends requests faster than she reads the responses. The server's write queue for her grows in
memory.

**Measure.** Bound the outgoing queue per peer; when it is full, stop reading from the peer, skip serving, or drop the
oldest items.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `frameWriteTimeout`; broadcast queues `maxQueuedTxs`, `maxQueuedTxAnns`, oldest dropped | 20 s; 4,096 each | `p2p/server.go` l.63; `eth/protocols/eth/peer.go` l.45, l.49; `eth/protocols/eth/broadcast.go` l.81-83, l.185-187 |
| Nethermind | serving skipped when the peer's outbound buffer is full | - | `BackgroundTaskSchedulerWrapper.cs` l.142-155 |
| reth | `MAX_QUEUED_OUTGOING_RESPONSES` ("this targets 10MB (4+1 * 2MB) of outgoing response data ... the session should prioritize message flushing before reading any more messages from the remote peer, throttling the peer") | 4 | `network/src/session/active.rs` l.73-104 |
| Erigon | `peerTasksQueueSize`, `peerTasksByteLimit`, oldest tasks dropped | 32 tasks; 16 MiB | `p2p/sentry/sentry_grpc_server.go` l.71-75, l.300-325 |
| Besu | `DEFAULT_MAX_SEND_QUEUE_SIZE_PER_PEER` | 100,000 transactions | `TransactionPoolConfiguration.java` l.42-114 |

**Without it.** The server keeps producing responses that the peer never collects. Memory grows by up to 2 MiB per
unread response, for as long as Mallory keeps asking.

</details>

<details>
<summary><strong>D6. Block access list serving (eth/71)</strong> - expensive answers, possibly re-executed</summary>

**Threat.** `GetBlockAccessLists` may ask for 1,024 BALs of about 70 KiB each, about 70 MiB of data. A client that does
not store BALs and regenerates them must re-execute a block for each one.

**Measure.** Cap the number of BALs per response, respect the 2 MiB soft limit, and cap regenerations.

**Specified in.** EIP-8159: "Implementations SHOULD apply rate limiting and respect the soft response size limit to
prevent amplification attacks."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxBALsServe`; soft limit; unavailable = `rlp.EmptyString` 0x80 | 1,024; 2 MiB | `eth/protocols/eth/handler.go` l.63; `eth/protocols/eth/handlers.go` l.827-835 |
| Nethermind | `BalResponseSoftLimit` | 2 MiB | `Eth71ProtocolHandler.cs` l.42 |
| reth | `MAX_BLOCK_ACCESS_LISTS_SERVE`; soft limit | 1,024; 2 MiB | `network/src/eth_requests.rs` l.50-120 |
| Erigon | `MaxBlockAccessListsServe`; soft limit; `MaxBlockAccessListsRegenerate` ("the response is truncated at the budget") | 1,024; 2 MiB; 32 re-executions per request | `p2p/protocols/eth/handler.go` l.30-73 |
| Besu | `DEFAULT_MAX_GET_BLOCK_ACCESS_LISTS` | 128 | `EthProtocolConfiguration.java` l.28 |

**Without it.** We searched all five clients for a limiter on `GetBlockAccessLists`. None has a rate limit for BAL
requests, so the "SHOULD apply rate limiting" of EIP-8159 is not implemented as such. Geth, reth and Erigon have only
the per-request caps above (Erigon's sentry forwards the request with "no permit change",
`p2p/sentry/sentry_grpc_server.go` l.533-535). Two generic bounds also cover BAL requests: Nethermind serves at most 32
sync requests in flight per peer and drops the rest (`MaxSyncServeRequestsInFlight`, `BackgroundTaskSchedulerWrapper.cs`
l.54, l.121-133), and Besu caps snap requests, including the snap form of `GetBlockAccessLists`, at 8 in flight per peer
and 200 in total (D8). Erigon's cap of 32 re-executions per request is the only bound on regeneration CPU.

</details>

<details>
<summary><strong>D7. Cell serving (eth/72)</strong> - a free rider that only downloads</summary>

**Threat.** A **free rider** is a peer that fetches data, here full blobs as cells, from everyone and never announces
or serves anything itself. It consumes the uplink of honest nodes.

**Measure.** Cap cells per response, rate-limit cell requests, and disconnect peers whose requests far exceed their
announcements.

**Specified in.** `execution/eth.md`, GetCells: "To manage uplink bandwidth usage, a node may rate-limit GetCells
requests. The node can also observe whether peers respect `MIN_P` and select peers to disconnect based on that
information." EIP-8070: "Nodes MAY elect to disconnect peers who exceed some locally-determined fairness heuristic."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | at most `softResponseLimit / 2048` cells per response; `maxCellsServe` lookups | 1,024 cells; 4,096 | `eth/protocols/eth/handlers.go` l.747-749; `eth/protocols/eth/handler.go` l.72 |
| Nethermind | `MaxCellsRequestHashes` (excess truncated when serving), `SoftCellsResponseBytes`, `MaxCellsMessageBytes`; free-rider rule: cell requests above `RequestToAnnouncementRatioThreshold` x announcements plus a burst of 64 (refill 16/s), after a 60 s warm-up -> `UselessPeer`; `CellServeTokenBucket` | 64; 2 MiB; 10 MiB; ratio 5 | `Eth72ProtocolHandler.cs` l.76-96, l.700-733 |
| reth | `MAX_CELLS_SERVE`; reth does not fetch cells itself | 1,024 | `network/src/eth_requests.rs` l.76 |
| Erigon | no eth/72 at this commit | - | `p2p/protocols/eth/protocol.go` l.36-47 |
| Besu | eth/72 is defined but not advertised ("Not advertised yet ... a peer that negotiated eth/72 would expect this node to answer GetCells"); `EthServer` has no `GetCells` handler, so no cell serving and no limits | - | `EthProtocolVersion.java` l.46-58; `EthServer.java` l.82-126 |

On 23 December, reth fetches sampled cells as well, and Besu has a `GetCells` handler (at most 64 transactions, the
response bounded by 10 MiB), although it still does not advertise eth/72.

**Without it.** EIP-8070 names the attack: "A peer can send an excessive volume of blob data requests without
reciprocating with announcements, thus consuming bandwidth without contributing to the network." Chapter 11 discusses
the other attacks on the sparse blob pool.

</details>

<details>
<summary><strong>D8. snap serving limits</strong> - the satellite protocol on the same connection</summary>

**Threat.** `snap` requests (Section 10.14) ask for state ranges, bytecodes and trie nodes. They can cost far more disk
work and CPU than `eth` requests, and they arrive on the same connection.

**Measure.** Clamp the requested response size, cap lookups and serving time, and bound concurrent state requests.

**Specified in.** `execution/snap.md`: `responseBytes` is a "Soft limit at which to stop returning data", and "The
responding node is allowed to return **less** data than requested (own QoS limits)".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `softResponseLimit` with a larger requested `Bytes` clamped; `maxCodeLookups`, `maxTrieNodeLookups`, `maxAccessListLookups`; `maxTrieNodeTimeSpent`; `stateLookupSlack` | 2 MiB; 1,024 each; 5 s; 0.1 | `eth/protocols/snap/handler.go` l.30-55 |
| Nethermind | `SnapMessageLimits` (RLP limits) | - | `SnapMessageLimits.cs` |
| reth | `MAX_CONCURRENT_STATE_RANGE_REQUESTS`, queue of 16, queue timeout 500 ms | 2 | `network/src/eth_requests.rs` l.93, l.99, l.105 |
| Erigon | no `snap` implementation found at this commit (no `snap/1` or `snap/2` code), so nothing to serve | - | - |
| Besu | `SnapServer`: requested `responseBytes` clamped to `MAX_RESPONSE_SIZE`; `MAX_ENTRIES_PER_REQUEST`, `MAX_CODE_LOOKUPS_PER_REQUEST`, `MAX_STORAGE_RANGE_ACCOUNTS_PER_REQUEST`, `DEFAULT_MAX_MILLIS_PER_REQUEST`; in-flight snap requests capped per peer and in total, the excess answered empty (the fix of GHSA-pcv4-pxhv-99m7) | 2 MiB; 100,000; 1,024; 4,096; 4 s; 8 per peer, 200 in total | `SnapServer.java` l.74-77, l.765; `SnapProtocolManager.java` l.309-330; `SnapSyncConfiguration.java` l.54, l.70 |

**Without it.** Geth CVE-2021-41173 (GHSA-59hh-656j-3p7v): a crafted `snap/1` `GetTrieNodes` crashed the node. Besu
GHSA-pcv4-pxhv-99m7 (published 2026-10-02): every inbound `snap/1` request got its own native thread, with "no
per-peer, per-message, or global cap on the number of concurrently scheduled tasks", "letting a single peer exhaust
thread capacity".

</details>

<details>
<summary><strong>D9. What a node may refuse</strong> - work proportional to the attacker's choice of old data</summary>

**Threat.** Mallory asks for old history, state or BALs, so that the server must do work proportional to her choice:
old bodies from cold storage, trie nodes by hash, regenerated BALs.

**Measure.** Serve only what is held; stop at the first missing block; announce the served range (eth/69); never
answer state by hash (`GetNodeData` was removed in eth/67); return "unavailable" for missing BALs. The requester must
tolerate refusals.

**Specified in.** `execution/eth.md`, Receipts: "If the server does not have the receipts of a certain block in its
storage, it should end the response at that block." BlockAccessLists: "The RLP empty string (`0x80`) is returned for
blocks where the BAL is unavailable." EIP-8159: "A peer returning empty entries for available blocks may be misbehaving
but could also have pruned the data legitimately."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | bodies and receipts: "stop serving" at the first block not held; BALs: `rlp.EmptyString` | 0x80 | `eth/protocols/eth/handlers.go` l.244, l.286-291, l.830-835 |
| Nethermind | receipts: response ends at the first block not held; bodies: a missing block is skipped (`continue`), not a stop; BALs: `Rlp.EmptyByteArrayByte` | 0x80 | `SyncPeerProtocolHandlerBase.cs` l.403-407, l.478; `Eth71ProtocolHandler.cs` l.111-113 |
| reth | bodies and receipts: `break` at the first block not held; BALs: a missing entry is encoded as `EMPTY_STRING_CODE` | 0x80 | `network/src/eth_requests.rs` l.257-272, l.357-361; `eth-wire-types/src/block_access_lists.rs` l.42 |
| Erigon | missing BALs regenerated up to the cap of D6 | 32 | `p2p/protocols/eth/handler.go` l.72 |
| Besu | receipts: response ends at the first block not held; bodies: a missing block is skipped (`continue`); BALs: missing entry written as an empty byte string | 0x80 | `EthServer.java` l.214-216, l.249, l.300, l.386-393; `BlockAccessListsMessageData.java` l.127-130 |

**Without it.** A node would have to keep and serve everything forever. The rules shift the burden to the requester:
it must "take care to not disconnect all syncing peers" and must find another peer when one refuses (Section 10.9.2).

</details>

### 10.17.5 Group E: propagation loops and amplification

A transaction that Mallory submits once should cost the network about one copy per link. Without care it costs much
more. If every node pushed every transaction in full to all its 50 peers, Mallory's one 4 KiB transaction would leave
each node 50 times: 50 × 4,096 = 204,800 bytes per node, and about 10,000 × 204,800 ≈ 2 GB across the reference
network of 10,000 nodes. If nodes also forgot what they had sent, the same transaction would bounce back and forth
between neighbours. The defences remember, per peer, which transactions it already knows; push full copies to a few
peers and announce the hash to the rest (Section 10.5); never push large or blob transactions; and cap what the pool
accepts at all. Here the clients differ more than anywhere else.

<details>
<summary><strong>E1. Known-transaction cache per peer</strong> - transactions that bounce back</summary>

**Threat.** Transactions bounce between peers: a node re-sends to a peer what that peer sent it a moment ago, or what
it already sent before.

**Measure.** Remember per peer the hashes sent to it or received from it, and never send those again in the session.

**Specified in.** `execution/eth.md`: "Nodes must not resend the same transaction to a peer in the same session and must
not relay transactions to a peer they received that transaction from." Also: "A node should never send a transaction
back to a peer that it can determine already knows of it".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxKnownTxs` per peer, random eviction | 32,768 hashes | `eth/protocols/eth/peer.go` l.41 |
| Nethermind | process-wide `TransactionHashCache` with per-peer views, capacity `4 * MemoryAllowance.MemPoolSize` | - | `SyncPeerProtocolHandlerBase.cs` l.65-74 |
| reth | `DEFAULT_MAX_COUNT_TRANSACTIONS_SEEN_BY_PEER = 10 * 1024 / 32`; hashes re-sent by a peer cost reputation `AlreadySeenTransaction`, weight 0 by default | 320 hashes per peer | `network/src/transactions/constants.rs` l.37 |
| Erigon | not found (transactions go to random peers through the sentry) | - | - |
| Besu | `DEFAULT_MAX_TRACKED_SEEN_TXS` | 300,000 | `TransactionPoolConfiguration.java` l.42-114 |

**Without it.** Each transaction crosses each link in both directions. EIP-2464 put it as: "With N peers, each node
will transfer the same transaction N times (counting both directions), whereas 1 would be enough in a perfect world."
The cache sizes differ by a factor of 100 (320 in reth, 32,768 in Geth); a small cache forgets sooner and re-sends more.

</details>

<details>
<summary><strong>E2. Push to a few, announce to the rest</strong> - full broadcast multiplies every transaction</summary>

**Threat.** Full broadcast multiplies upload by the peer count, and Mallory's transactions are amplified N times by
every honest node that relays them.

**Measure.** Send the full transaction to a small set of peers and only the hash to the others (two-tier propagation,
Section 10.5).

**Specified in.** `execution/eth.md`: the `Transactions` message "is typically sent to a small, random fraction of
connected peers. All other peers receive a notification of the transaction hash". EIP-2464 introduced the scheme.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `choosePeers`: the top ⌈√n⌉ peers by keyed siphash of own ID, peer ID and sender, with a random 16-byte key | ⌈√n⌉ full, rest hashes | `eth/handler.go` l.750-806 |
| Nethermind | relayed transactions announced only, to all peers, in batches every 1 s (`NotifyAllPeers(_txsToSend, false)`); local transactions pushed in full to every peer if `CanBeBroadcast()` | relayed: hashes only; local: all peers | `TxBroadcaster.cs` l.98, l.377, l.456-474 |
| reth | `TransactionPropagationMode::Sqrt` | round(√n) full, rest hashes | `network/src/transactions/config.rs` l.85-105 |
| Erigon | remote transactions pushed to `remoteTxnsBroadcastMaxPeers` random peers and announced to 6; local pushed to `localTxnsBroadcastMaxPeers` and announced to 20 | 3 and 6; 10 and 20 | `txnprovider/txpool/pool.go` l.3090-3140 |
| Besu | full to `Math.round(Math.sqrt(currPeerCount))` randomly shuffled peers, hashes to the rest | round(√n) full | `TransactionBroadcaster.java` l.93-132 |

**Without it.** With 50 peers and a 500-byte transaction, full broadcast sends about 4.6 times the bytes of a √n push
(Section 10.5.2). Note that Erigon does not announce to every peer, unlike the sentence of `execution/eth.md`.

</details>

<details>
<summary><strong>E3. Size threshold for pushing</strong> - large transactions pushed in full</summary>

**Threat.** Every surplus push of a large transaction wastes its full size. A 128 KiB transaction pushed to ⌈√50⌉ = 8
peers sends 7 copies more than one, 7 × 131,072 = 917,504 bytes.

**Measure.** Push only transactions up to 4 KiB; announce larger ones.

**Specified in.** Implementation only: no specification requires it. EIP-5793 (eth/68) made it possible: type and size
in announcements let nodes keep "certain transaction sizes (e.g. 128KB+) from being blindly broadcast to many peers".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `txMaxBroadcastSize` (PR #27618, June 2023) | 4,096 B | `eth/handler.go` l.62-65, l.569-581 |
| Nethermind | `MaxSizeOfTxForBroadcast` ("4KB, as in Geth"), for its local pushes | 4 KiB | `TransactionExtensions.cs` l.20, l.148 |
| reth | none: `is_broadcastable_in_full()` excludes only EIP-4844 transactions, so transactions up to the pool limit are pushed | up to 128 KB | reth-core `primitives-traits/src/transaction/signed.rs` l.53-56 (rev 15c627da); `crates/transaction-pool/src/validate/constants.rs` l.12 |
| Erigon | `txMaxBroadcastSize` for remote transactions only; local transactions have no size limit | 4 * 1024 B | `txnprovider/txpool/pool.go` l.73, l.3100-3112 |
| Besu | none: only `BLOB` is in `ANNOUNCE_HASH_ONLY_TX_TYPES` | - | `TransactionBroadcaster.java` l.44 |

**Without it.** reth and Besu push a 100 KiB non-blob transaction to round(√50) = 7 peers, 6 surplus copies of
102,400 bytes each, about 600 KiB per relaying node. Under the post-quantum signatures of Section 10.16, every
transaction would cross the 4 KiB line, and this difference would decide whether pushes happen at all.

</details>

> **Design decision: push full transactions, or only announce them**
>
> - **The question.** When a node relays a transaction, should some peers receive the full body (one hop faster), or
>   should all receive only the hash (fewer duplicate bytes)? Since eth/65 the specification allows both; the five
>   clients chose four different policies.
> - **The options.** (a) Push to about √n peers every transaction except blob transactions, announce to the rest (reth,
>   Besu). (b) The same, but push only transactions up to 4 KiB (Geth). (c) Announce relayed transactions only, to all
>   peers in 1 s batches, and push local ones to every peer (Nethermind). (d) Push to and announce to fixed small
>   numbers of peers (Erigon: 3 and 6 for remote transactions, 10 and 20 for local ones).
> - **The choice and the reason.** The argument for pushing is the one of EIP-2464, restated in Geth PR #29034: the push
>   "ripples through well connected peers very fast and any degenerate part of the network is covered by
>   announcements". Geth added the 4 KiB line in June 2023 (PR #27618). The pull request gives no written reason; the
>   evident one is that surplus copies of large transactions cost more than a round trip (Chapter 11). Nethermind's
>   4 KiB rule cites that Geth pull request. The sources give no written reason for Nethermind's
>   announce-only relay or Erigon's fixed counts.
> - **If we had chosen differently.** For a 128 KiB transaction and 50 peers, (a) sends 6 surplus copies, about 768 KiB
>   per relaying node; (b) saves them but adds a request round trip at every hop, plus the fetcher's wait (Chapter 11).
>   (c) sends almost no duplicate bodies, but every hop through a Nethermind node costs an announcement, up to 1 s of
>   batching and a request round trip, so a transaction that crosses three such nodes can arrive seconds later. (c) also
>   tells a peer that a full `Transactions` message from a Nethermind node very likely carries a transaction submitted
>   to that node (measure L1). (d) bounds the cost per node, but most of an Erigon node's up to 64 peers never hear of a
>   remote transaction from it, so degenerate parts of the network must rely on other clients.
> - **Status.** Mainnet: client behaviour at the commits of Table 10.4. The specification says only "small, random
>   fraction".

<details>
<summary><strong>E4. Blob transactions are never pushed, and pushing one is punished</strong> - 128 KiB blobs sent unasked</summary>

**Threat.** A peer pushes a blob transaction in a `Transactions` message. Each blob is 131,072 bytes, and the
receiver did not choose to download it.

**Measure.** Never push blob transactions; treat a pushed one as a violation.

**Specified in.** EIP-4844: "Nodes MUST NOT automatically broadcast blob transactions to their peers." Rationale: blob
transactions pose "a mempool DoS risk", and announcing only lets receivers "control over which and how many
transactions to receive, allowing them to throttle throughput".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | "disallowed broadcast blob transaction" | disconnect | `eth/handler_eth.go` l.121-160 |
| Nethermind | blob transaction inside `Transactions` -> `InvalidTxOrUncle` | disconnect, 0x02 | `Eth62ProtocolHandler.cs` l.309-315 |
| reth | `BadTransactions` | -16,384 reputation | `network/src/transactions/mod.rs` l.1340-1356 |
| Erigon | blob transaction in `Transactions` -> kick | disconnect | `txnprovider/txpool/fetch.go` l.1138-1143 |
| Besu | no explicit rule found. `Transactions` is decoded in block-body form, so a blob transaction sent with its blobs (network form) does not decode -> `RLPException` -> disconnect; one sent without blobs decodes and goes to the pool with no penalty (decoder behaviour read, not tested) | disconnect, 0x02 / no penalty | `TransactionsMessage.java` l.86-87; `TransactionDecoder.java` l.196-225; `TransactionsMessageProcessor.java` l.108-114 |

**Without it.** One pushed blob transaction with 6 blobs costs the receiver 6 × 131,072 = 786,432 bytes it never
asked for. The announce-only rule exists so that receivers decide which blobs to download.

</details>

<details>
<summary><strong>E5. Bounded outgoing queues</strong> - a backlog for a slow peer</summary>

**Threat.** A slow peer, or Mallory reading slowly, makes the node queue an ever-growing backlog of transactions and
announcements to send her.

**Measure.** Bound the per-peer queues of transactions and announcements, drop the oldest when full, and send in packs
of bounded size.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxQueuedTxs`, `maxQueuedTxAnns` per peer, oldest dropped; packs of `maxTxPacketSize` | 4,096; 4,096; 100 KiB | `eth/protocols/eth/peer.go` l.45-49; `eth/protocols/eth/broadcast.go` l.28, l.81-83, l.185-187 |
| Nethermind | packs of `TransactionsMessage.MaxPacketSize`; announcements of up to 4,096 hashes | 102,400 B | `SyncPeerProtocolHandlerBase.cs` l.269-284 |
| reth | `MAX_QUEUED_BROADCAST_ITEMS`; packs of `DEFAULT_SOFT_LIMIT_BYTE_SIZE_TRANSACTIONS_BROADCAST_MESSAGE` | 4,096; 128 KiB | `network/src/session/active.rs` l.104; `network/src/transactions/constants.rs` l.9 |
| Erigon | per-peer task queue | 32 tasks; 16 MiB | `p2p/sentry/sentry_grpc_server.go` l.71-75 |
| Besu | `DEFAULT_MAX_SEND_QUEUE_SIZE_PER_PEER` | 100,000 transactions | `TransactionPoolConfiguration.java` l.42-114 |

**Without it.** Memory per slow peer grows with the network's transaction rate for as long as the peer stays
connected. Besu's bound is the loosest: 100,000 transactions of up to 128 KiB would be far more than any other
client's queue.

</details>

<details>
<summary><strong>E6. Pool admission size cap</strong> - oversized transactions relayed into the network</summary>

**Threat.** Mallory submits very large transactions. A node that accepts them stores them and relays them to peers
that may treat them as a violation.

**Measure.** Reject transactions above about 128 KiB at pool admission (larger for blob transactions with their blobs).

**Specified in.** `execution/eth.md`: "Implementations may enforce other validation rules for transactions. For example,
it is common practice to reject encoded transactions larger than 128 kB."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | legacy pool `txMaxSize = 4 * txSlotSize`; blob pool `txMaxSize` including blobs, `maxBlobsPerTx`, `maxTxsPerAccount` ("to minimize the DoS potential of a private tx cancelling publicly propagated blobs") | 128 KiB; 1 MiB; 6 blobs; 16 | `core/txpool/legacypool/legacypool.go` l.50-56; `core/txpool/blobpool/blobpool.go` l.66-112 |
| Nethermind | `MaxTxSize`; `MaxBlobTxSize` (excluding blobs) | 131,072 B; 1,048,576 B | `ITxPoolConfig.cs` l.97-103 |
| reth | `DEFAULT_MAX_TX_INPUT_BYTES = 4 * TX_SLOT_BYTE_SIZE` | 128 KB | `crates/transaction-pool/src/validate/constants.rs` l.12 |
| Erigon | `ValidateSerializedTxn`: `txnMaxSize`; blob and wrapped frame transactions `blobTxnMaxSize` including sidecars | 128 KiB; 1 MiB | `txnprovider/txpool/pool.go` l.1632-1660 |
| Besu | `DEFAULT_TX_POOL_MAX_TX_BYTES` (added by the 2026 fix) | 128 KiB | `TransactionPoolConfiguration.java` l.42-114 |

**Without it.** Besu advisory GHSA-rw6m-h55m-hggm (published 2026-10-02, fixed in 26.8.1): Besu had no encoded-size cap,
so it accepted and gossiped transactions above 128 KiB. reth "records a bad-import strike per delivery and bans the
relaying peer for 12 hours once its reputation threshold is crossed", and Erigon "disconnects the relaying peer on first
delivery", so an attacker could make a Besu node "lose connectivity to all of its reth and erigon peers".

</details>

### 10.17.6 Group F: announcements and fetching

Announcements move work to the receiver (Chapter 11). Every hash Mallory announces creates state in the Lisbon node's
**transaction fetcher**, the client component that decides what to request from whom: a waiting entry, perhaps a
request, a timer. Announcing costs Mallory 33 bytes per hash; delivering nothing costs her nothing. So she can announce
hashes she never serves, so that the fetcher waits on her; announce a small transaction and deliver a large one, to
break the byte budget of a request; or deliver invalid transactions, so that the node pays for validation. The
defences cap what the fetcher tracks per peer, cap each request, check every delivered transaction against its
announcement, and remember refused hashes. The hardest choice is what to do with a peer that delivers an invalid
transaction, because "invalid" may only mean "valid under slightly different rules".

<details>
<summary><strong>F1. eth/68 metadata and consistent lists</strong> - announcements whose parts do not match</summary>

**Threat.** An eth/68 announcement carries three parallel lists (types, sizes, hashes; Section 10.5.4). If their
lengths differ, the receiver cannot tell which type and size belong to which hash, and a careless decoder reads past
the end of a list.

**Measure.** Require equal lengths and punish violations; use types and sizes to skip unwanted or oversized
transactions before fetching.

**Specified in.** `execution/eth.md`, NewPooledTransactionHashes: "All three payload elements must contain an equal
number of items."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | three lists of equal length, else error | disconnect | `eth/protocols/eth/handlers.go` l.616-618, l.636-638 |
| Nethermind | equal length else `SubprotocolException`; entries with size <= 0 or an undecodable type skipped; announced size above `MaxTxSize` or, for blob types, `MaxBlobTxSize` plus the maximum blob gas per block, not requested | disconnect; 131,072 B; 1,048,576 B | `Eth68ProtocolHandler.cs` l.45-53, l.123-132, l.308-313, l.344-368 |
| reth | list length mismatch rejected when the message is decoded (`ListLengthMismatch`), which ends the session; empty announcement or duplicates inside one message -> `BadAnnouncement` | disconnect; -1,024 reputation | `eth-wire-types/src/broadcast.rs` l.760, l.987-1000; `network/src/transactions/mod.rs` l.722-761 |
| Erigon | malformed announcement, or more than 4,096 hashes in one -> kick | disconnect | `txnprovider/txpool/fetch.go` l.1022-1070 |
| Besu | oversized or malformed -> `BREACH_OF_PROTOCOL_MALFORMED_MESSAGE_RECEIVED` | disconnect, 0x02 | `NewPooledTransactionHashesMessageHandler.java` l.60-88 |

**Without it.** The metadata is what F3 and F5 build on: the fetcher plans each request by the announced sizes. An
announcement whose lists do not line up gives the planner wrong numbers.

</details>

<details>
<summary><strong>F2. Per-peer cap on tracked announcements</strong> - millions of hashes in the fetcher</summary>

**Threat.** Mallory announces millions of hashes so that the fetcher's tables fill memory and crowd out honest
announcements.

**Measure.** Track at most a fixed number of announced hashes per peer; drop the excess. reth also caps the peers
remembered and the requests made for each hash.

**Specified in.** Implementation only: no specification requires it. EIP-2464 calls 4,096 hashes per message "a sane
chunk (128KB)", but sets "no protocol violating hard cap".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxTxAnnounces`; excess cut and counted on `txAnnounceDOSMeter`, no disconnect | 4,096 per peer | `eth/fetcher/tx_fetcher.go` l.40-43, l.575-594 |
| Nethermind | `RetryCache` `DefaultMaxPendingResourcesPerHandler` | 4,096 | `RetryCache.cs` l.23-31 |
| reth | `DEFAULT_MAX_COUNT_ANNOUNCED_HASHES_PER_PEER`; `DEFAULT_MAX_CAPACITY_CACHE_PENDING_FETCH` ("the peer tracking the most hashes gives up its oldest pending hash, so a group of peers flooding the fetcher evicts its own hashes rather than everyone else's") | 4,096 per peer; 25,600 in total | `network/src/transactions/constants.rs` l.104-119; quotation from `network/src/transactions/fetcher.rs` l.45-47 |
| reth (per hash) | `MAX_COUNT_CANDIDATE_PEERS_PER_HASH` announcers remembered per hash (later ones replace the oldest fallback sources); `MAX_FETCH_ATTEMPTS_PER_HASH` requests per hash in total | 8 peers; 16 attempts | `network/src/transactions/constants.rs` l.121-128 |
| Erigon | `maxAlternatesPerPeer` ("as geth's maxTxAnnounces does") | 4,096 | `txnprovider/txpool/fetch.go` l.57-59 |
| Besu | `DEFAULT_MAX_ANNOUNCEMENTS_PER_MESSAGE` per message; per peer, the hashes waiting to be requested sit in an LRU map bounded by `DEFAULT_MAX_SEND_QUEUE_SIZE_PER_PEER` | 4,096 per message; 100,000 per peer | `EthProtocolConfiguration.java` l.32; `PeerTransactionTracker.java` l.285-286; `TransactionPoolConfiguration.java` l.44 |

**Without it.** Memory grows with Mallory's announcement rate. With the cap, one peer costs at most 4,096 × 32 =
131,072 bytes of hashes, and reth's eviction rule makes a flooding group evict its own entries first.

</details>

<details>
<summary><strong>F3. Hashes and bytes per fetch request</strong> - one request that hogs the connection</summary>

**Threat.** One request for many or large transactions makes a single response block the connection, or makes the
receiver download far more than it expected.

**Measure.** Limit each `GetPooledTransactions` request to 256 hashes and, by the announced sizes, to about 128 KiB.

**Specified in.** `execution/eth.md`: "The recommended soft limit for GetPooledTransactions requests is 256 hashes (8
KiB)."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxTxRetrievals`; `maxTxRetrievalSize` by announced sizes | 256; 128 KiB | `eth/fetcher/tx_fetcher.go` l.53, l.59 |
| Nethermind | `MaxPooledTransactionHashesPerRequest`; announced sizes packed up to `TransactionsMessage.MaxPacketSize`; transactions announced larger than that grouped up to `PooledTransactionsResponseSoftLimit` | 256; 102,400 B; 2 MiB | `Eth68ProtocolHandler.cs` l.45-46, l.179-232; `TransactionsMessage.cs` l.14 |
| reth | `SOFT_LIMIT_COUNT_HASHES_IN_GET_POOLED_TRANSACTIONS_REQUEST`; packing limit ("fetches at most about one blob transaction and doesn't hog the connection") | 256; 128 KiB | `network/src/transactions/constants.rs` l.19, l.78-86 |
| Erigon | requests sent in chunks of 256 hashes; replies truncated at `p2pTxPacketLimit` | 256; 100 KiB | `txnprovider/txpool/fetch.go` l.580-598, l.1096-1115; `txnprovider/txpool/send.go` l.54 |
| Besu | `MAX_HASHES`, bounded by `maxTransactionsMessageSize` | 256; 1 MiB | `BufferedGetPooledTransactionsFromPeerFetcher.java` l.45, l.71 |

**Without it.** EIP-2464 gives the reason for the number: "To keep wasted bandwidth down (unanswered hashes), 256 seems
like a sane upper limit." The byte cap matters for blob transactions: 128 KiB is about one blob at a time.

</details>

<details>
<summary><strong>F4. Wait before fetching</strong> - downloading the same transaction twice</summary>

**Threat.** A node requests a transaction that is about to arrive anyway as a push from another peer, and downloads it
twice. This is a cost more than an attack, but Mallory can increase it by announcing early.

**Measure.** Wait a short time after an announcement before requesting, except for transactions that are never pushed.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `txArriveTimeout`; blob transactions skip the wait ("for blob transactions, skip the wait time since they are only announced"); large non-blob transactions still wait | 500 ms; 0 for blobs | `eth/fetcher/tx_fetcher.go` l.71, l.683-690 |
| Nethermind | no arrival wait: the first announcer is asked at once; `RetryCache` asks another announcer after `DefaultTimeoutMs` | none; 3,500 ms retry | `Eth68ProtocolHandler.cs` l.141, l.370; `RetryCache.cs` l.23 |
| reth | no arrival wait: "the fetcher does not run any timers"; timeouts come from the session | none | `network/src/transactions/fetcher.rs` l.1-50 |
| Erigon | no arrival wait: unknown hashes are requested as soon as the announcement is handled | none | `txnprovider/txpool/fetch.go` l.1072-1083 |
| Besu | announcements buffered per peer; a fetch task runs every `ETH65_TRX_ANNOUNCED_BUFFERING_PERIOD` | 500 ms | `NewPooledTransactionHashesMessageProcessor.java` l.122-141; `TransactionPoolConfiguration.java` l.41 |

**Without it.** Every transaction announced by one peer and pushed by another a moment later is downloaded twice.
Waiting for a transaction that can never be pushed is pure delay, which is why Geth skips the wait for blob
transactions.

</details>

<details>
<summary><strong>F5. The delivered transaction must match its announcement</strong> - announce small, deliver large</summary>

**Threat.** Mallory announces a small, cheap-looking transaction and delivers a large one or one of another type. The
fetcher planned the request by the announced sizes, so its byte budget and type filters are defeated.

**Measure.** Compare each delivered transaction's type and size with the announcement; punish a mismatch.

**Specified in.** Implementation only: no specification requires it. `execution/eth.md` defines `txsize` but no penalty.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | type differs -> `dropPeer`; size differs by more than 8 bytes -> `dropPeer` ("a few bytes of wiggle-room are tolerated") | 8 B slack | `eth/fetcher/tx_fetcher.go` l.798-850 |
| Nethermind | exact match (a Geth-style blob size estimate is also accepted); per-peer shape cache "A fixed 8192 entries, allocated on the first announcement. Lossy"; mismatch -> `SubprotocolException` "invalid pooled tx type or size" | exact; disconnect | `Eth68ProtocolHandler.cs` l.58, l.449-495 |
| reth | no check found (since December: type, and size within 8 bytes, else disconnect) | 8 B slack | - |
| Erigon | `announcedSizeSlack` ("Matches go-ethereum's inline threshold of 8"); one-shot check, "so the same announcement can't be replayed" -> kick | 8 B slack | `txnprovider/txpool/fetch.go` l.693-733, l.1188-1196 |
| Besu | exact match (eth/72 uses the blob-elided size) -> `MalformedRlpFromPeerException` | exact; disconnect | `GetPooledTransactionsFromPeerTask.java` l.136-185 |

**Without it.** Mallory announces 256 hashes of 112 bytes each, 28,672 bytes in total, well under the 128 KiB request
budget. She delivers 128 KiB transactions instead. Only the 10 MiB message limit stops the response: 80 times the
128 KiB the fetcher planned.

</details>

<details>
<summary><strong>F6. Peers that announce but never deliver</strong> - promises that waste request slots</summary>

**Threat.** Mallory announces many hashes and serves none. Each announcement occupies a request slot for a timeout and
delays the transaction's arrival from honest peers.

**Measure.** On timeout, ask another announcer; stop asking the silent peer, lower its score, or disconnect it after a
statistical test.

**Specified in.** `execution/eth.md` allows refusals: "It is permissible to first announce a transaction via
NewPooledTransactionHashes, but then to refuse serving it via PooledTransactions. This situation can arise when the
transaction is included in a block (and removed from the pool) in between the announcement and the request."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | after `txFetchTimeout` the hashes go to other announcers; peer not dropped ("We could also penalize (Drop), but there's nothing to gain"); its request stays dangling, so it is not asked again until it answers that request | 5 s | `eth/fetcher/tx_fetcher.go` l.751-790 |
| Nethermind | productivity monitor: sample of `PooledTransactionRequestSampleCapacity` request messages; once at least `MinimumPooledTransactionRequests` hashes were requested, a share of productive requests below `UnproductivePooledTransactionReturnPercent` minus 3 standard deviations -> downgrade; after `UnproductivePooledTransactionWindowLimit` windows in a row -> `TxFlooding` "unproductive pooled transaction announcements" | 128; 4,096; 8 %; 2 windows of 60 s | `TxFloodController.cs` l.21-25, l.210-256 |
| reth | hashes skipped before the last delivered one drop the peer as candidate; a peer that delivered less than half of a request loses the tail; reputation `Timeout` | -4,096 per timeout | `network/src/transactions/fetcher.rs` l.1-50 |
| Erigon | after `txFetchTimeout` another announcer is asked; retry requests to one peer limited by `maxRetryRequestsPerPeer`, a slot freed by the answer or after `retryAnswerTimeout`; no penalty found | 5 s; 8 unanswered retries per peer; 640 s | `txnprovider/txpool/fetch.go` l.54-84 |
| Besu | timeouts per request type and useless responses | 5 timeouts -> disconnect | `PeerReputation.java` l.36-49 |

**Without it.** A silent announcer delays every transaction it announces by one timeout at each node that asks it
first (5 s in Geth). Timeouts (reth, Besu) punish only silence. Nethermind's monitor is the only measure found that
punishes a peer which answers requests but almost never delivers what it announced.

</details>

> **Design decision: starve, score or disconnect a peer that announces but does not deliver**
>
> - **The question.** A peer's announcements are often not followed by deliveries. Honest peers do this too, when a
>   transaction is included between announcement and request. How should the node react? Decided by each client; the
>   specification permits refusals.
> - **The options.** (a) Starve it: give up after the timeout and never ask that peer again, but keep the connection
>   (Geth). (b) Score it: each timeout costs reputation, and enough timeouts disconnect (reth: -4,096 each; Besu: 5
>   timeouts per request type). (c) Test it statistically and disconnect a peer that is almost never productive
>   (Nethermind).
> - **The choice and the reason.** Geth's comment states its reason: "We could also penalize (Drop), but there's
>   nothing to gain". Nethermind chose a test that protects honest peers: in a sample of 128 request messages, it
>   expects 128 × 8 / 100 = 10.24 productive ones, with a standard deviation of √(128 × 8 × 92) / 100 ≈ 3.07. The
>   threshold of 3 standard deviations is 10.24 - 9.21 ≈ 1.03, so only a peer with at most one productive request in
>   128 counts as unproductive, and it must fail two 60 s windows in a row.
> - **If we had chosen differently.** With (a), Mallory keeps her slot for free; she only loses the ability to make
>   that node wait, and with one request in flight per peer she was never able to block more than one request at a
>   time. With (b), honest peers that lose inclusion races lose reputation; at -4,096 per timeout, reth reaches its ban
>   level of -51,200 after 13 timeouts if nothing else changes the score (51,200 / 4,096 = 12.5). With (c), Mallory
>   escapes the test by delivering something in 2 of every 128 sampled requests; the test catches only crude
>   attackers, but it never catches an honest peer.
> - **Status.** Mainnet: client behaviour at the commits of Table 10.4. Not specified.

<details>
<summary><strong>F7. Caches of refused hashes</strong> - the same bad transaction, downloaded again and again</summary>

**Threat.** Mallory re-announces transactions the node already refused (underpriced) or already saw in a block, so
that the node downloads and validates them again.

**Measure.** Remember refused and included hashes for a while and do not fetch them again.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | underpriced set `maxTxUnderpricedSetSize` for `maxTxUnderpricedTimeout`, filled on `ErrUnderpriced`, `ErrReplaceUnderpriced`, `ErrTxGasPriceTooLow` (not on `ErrOutOfCapacity`); `txOnChainCacheLimit` | 32,768 for 5 min; 32,768 | `eth/fetcher/tx_fetcher.go` l.40-89, l.495-506 |
| Nethermind | pool `HashCacheSize` ("cached hashes of already known transactions") | 131,072 | `ITxPoolConfig.cs` l.88-90 |
| reth | `DEFAULT_MAX_COUNT_BAD_IMPORTS` | 3,200 hashes (100 KiB) | `network/src/transactions/constants.rs` l.34-64 |
| Erigon | `FilterKnownIdHashes` (pool lookup) | size not read | `txnprovider/txpool/fetch.go` |
| Besu | no cache of refused hashes found; the seen-transactions tracker `DEFAULT_MAX_TRACKED_SEEN_TXS` records which peer has seen which hash, not which hash was refused | 300,000 | `TransactionPoolConfiguration.java` l.43; `PeerTransactionTracker.java` l.95-96 |

**Without it.** Each re-announcement of an underpriced transaction costs a download and a validation, and Mallory can
repeat the same announcement to every node as often as she likes. Chapter 11 (Section 11.2.4) explains why
underpriced transactions are refused in the first place.

</details>

<details>
<summary><strong>F8. Invalid transactions: discard, do not disconnect</strong> - and where clients deviate</summary>

**Threat.** A peer relays a transaction that the local pool rejects. It may be an attacker making the node pay for
validation, or an honest peer that follows slightly different rules.

**Measure.** Discard invalid transactions without disconnecting the sender, except where a rule says otherwise
(unknown types, blob sidecar errors).

**Specified in.** `execution/eth.md`: "Unless noted otherwise, implementations must not disconnect peers for sending
invalid transactions, and should ... discard them instead. This is because the peer might be operating under slightly
different validation rules." EIP-2976 asks the opposite for a payload invalid for its type ("**SHOULD** disconnect");
devp2p issue
#311 (opened 2026-11-22) is open.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | no disconnect for invalid transactions, except blob sidecar and KZG failures (F9) | discard | `eth/fetcher/tx_fetcher.go` l.495-506 |
| Nethermind | `AcceptTxResult.Invalid` ("Transaction format is invalid") -> `InvalidTxReceived` on the first one in a window; flooding rules (G1) | disconnect, 0x10 | `TxFloodController.cs` l.90-101 |
| reth | consensus-invalid transactions -> `BadTransactions`, hash cached in `bad_imports`; ignored while syncing; ban at `BANNED_REPUTATION` | -16,384 each; ban at -51,200 (four reports) for 12 h | `network/src/transactions/mod.rs` l.595-640; `network-types/src/peers/reputation.rs` l.7-10 |
| Erigon | kick for malformed messages; a transaction over `txnMaxSize` (1 MiB for blob transactions) fails parsing and counts as malformed | disconnect; 128 KiB | `txnprovider/txpool/fetch.go` l.191, l.1160-1185; `txnprovider/txpool/pool.go` l.1632-1660 |
| Besu | disconnect only for malformed RLP | discard | `EthProtocolManager.java` l.309-336 |

**Without it.** With the rule, honest peers survive rule differences. Where clients deviate, they disconnect each other.
Besu advisory GHSA-rw6m-h55m-hggm (E6) is the 2026 case; GHSA-hmg2-5mmq-gv7c is another: Besu accepted transactions
with `gas = 2^63`, and "Peers implementing the EIP-7825 gas cap check correctly will reject the transaction and may
disconnect from the Besu node that relayed it, potentially isolating the Besu node from the network."

</details>

> **Design decision: disconnect, ban or tolerate a peer that sends an invalid transaction**
>
> - **The question.** A peer relays a transaction that fails local validation. Is the peer hostile, or does it run a
>   client with slightly different rules? The specification answered "tolerate"; three of five clients punish anyway,
>   and the conflict with EIP-2976 is open as devp2p issue #311 (23 December 2026).
> - **The options.** (a) Discard and keep the peer (Geth and Besu, apart from malformed messages and blob errors).
>   (b) Disconnect on the first invalid transaction of a kind (Nethermind for format errors; Erigon for malformed and
>   oversized transactions). (c) A reputation cost per transaction and a ban after a few (reth: four bad transactions,
>   then 12 hours).
> - **The choice and the reason.** `execution/eth.md` gives the argument for (a): "the peer might be operating under
>   slightly different validation rules". The argument for (b) and (c) is the cost of validation. EIP-2976 adds a
>   warning, but only about unknown transaction types: clients that do not disconnect such peers "may be susceptible to
>   DoS attacks". The clients' own reasons for their
>   thresholds are not stated in the sources.
> - **If we had chosen differently.** The 2026 incident shows what (b) and (c) cost when rules differ. Besu had no 128
>   KiB size cap. Anyone could submit a few oversized but otherwise valid transactions to a Besu node; Besu relayed
>   them; reth recorded a strike per delivery and banned the Besu node for 12 hours once its reputation fell below the
>   threshold (four strikes, by the weights of measure F8), and Erigon kicked it at once and again after each
>   reconnection. The Besu node lost "connectivity to all of its reth and erigon peers" (GHSA-rw6m-h55m-hggm, published
>   2026-10-02, fixed in Besu 26.8.1). At the reth commit of Table 10.4, an oversized transaction no longer counts as a
>   bad one (`OversizedData` is marked "local setting" in `crates/transaction-pool/src/error.rs` l.385-388); Erigon
>   still kicks. Under (a) everywhere, the same transactions would only have cost validation work. The honest case for
>   (b): a peer that sends 1,000 format-invalid transactions per second costs CPU, and only (b) or (c) stop it quickly;
>   Nethermind adds rate rules (G1) for that case.
> - **Status.** Mainnet: client behaviour at the commits of Table 10.4. Specification conflict open (devp2p #311).

<details>
<summary><strong>F9. Blob sidecar and KZG verification (EIP-4844)</strong> - blobs that do not match their commitments</summary>

**Threat.** A delivered blob transaction carries blobs, commitments or proofs that do not match its versioned hashes.
KZG verification is expensive, so a peer that sends many bad sidecars burns the receiver's CPU.

**Measure.** Check counts and commitment hashes first (cheap), then the KZG proofs; punish the delivering peer.

**Specified in.** EIP-4844: "The node MUST validate `tx_payload_body` and verify the wrapped data against it" (equal
counts, commitments that hash to the versioned hashes, valid KZG proofs).

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | no sidecar, commitments not matching versioned hashes, blobs present on eth/72, wrong blob count, same hash twice in one message -> disconnect; KZG failure -> `violation`, rest of batch discarded, peer dropped ("Since KZG verification is computationally expensive, this acts as a defensive measure against potential DoS attacks") | disconnect | `eth/handler_eth.go` l.121-160; `eth/fetcher/tx_fetcher.go` l.424-429, l.933-937 |
| Nethermind | `InvalidBlobProofs` -> immediate downgrade of the peer in the flood controller | downgrade | `TxFloodController.cs` l.103-107 |
| reth | bad sidecar -> `BadTransactions`, hash not cached as bad ("The transaction may be valid - only the sidecar from this peer was wrong") | -16,384 | `network/src/transactions/mod.rs` l.595-640 |
| Erigon | sidecar commitments not matching versioned hashes -> kick; KZG failure in the pool -> kick | disconnect | `txnprovider/txpool/fetch.go` l.743-770, l.1197-1201; `txnprovider/txpool/pool.go` l.722-748 |
| Besu | pool validation | not read | - |

**Without it.** A peer could make the node run KZG verification on garbage at the peer's chosen rate. reth's note on
caching shows a subtle point: the transaction hash does not cover the blobs, so a bad sidecar from one peer must not
blacklist a transaction that another peer may deliver correctly.

</details>

<details>
<summary><strong>F10. eth/72 cells</strong> - cells nobody asked for, or that do not verify</summary>

**Threat.** A peer answers `GetCells` with cells outside the requested mask, inconsistent cells, or cells that do not
verify, and so wastes the requester's bandwidth and verification work (Section 10.12).

**Measure.** The response mask must be a subset of the request mask; inconsistent or unverifiable cells disconnect;
requests include a random extra column to test the provider; free riders are limited (D7).

**Specified in.** `execution/eth.md`, Cells: "The `cells` bitmap must be a subset of the corresponding request's bitmap.
Peers sending invalid or not requested element must be disconnected." EIP-8070: a requester must "request at least ONE
randomly selected column. A failure to serve this extra column can be interpreted as a strong sign of misbehavior."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | more than `params.BlobTxMaxBlobs*kzg4844.CellsPerBlob` cells per transaction -> disconnect; unrequested cells ignored; conflicting re-delivery -> `DropPeer`; unverifiable extension proofs -> `DropPeer`; per-peer request token bucket | 6 x 128 = 768 cells | `eth/handler_eth.go` l.105-107; `eth/fetcher/blob_fetcher.go` l.574-592; `core/txpool/blobpool/buffer.go` l.264-274 |
| Nethermind | "Unrequested or duplicate CellsMessage72 response ID" -> disconnect; serving limits as in D7 | disconnect | `Eth72ProtocolHandler.cs` |
| reth | invalid `Cells` responses (`validate_response`) -> bad message, the session stays open; blob transactions on eth/72 dropped, because cell fetching is not implemented | -16,384 reputation, no disconnect | `network/src/session/active.rs` l.398-410; `network/src/transactions/mod.rs` l.1448-1465 |
| Erigon | no eth/72 at this commit | - | - |
| Besu | eth/72 supported | not read | - |

On 23 December, reth fetches cells and disconnects the peer that delivered a transaction whose cells fail their
proofs; other bad cell responses cost reputation only.

**Without it.** A sampling node would download and verify data it did not ask for. Chapter 11 lists the further attacks
on the sparse blob pool and how the random extra column exposes providers that hold only part of the data.

</details>

### 10.17.7 Group G: rate limits, budgets and flood controllers

Some messages are cheap to send and costly to handle: a `Ping`, a block announcement that may trigger a fetch, a
transaction that must be validated. The limits of group B do not help when every message is small and well formed.
Suppose Mallory sends the Lisbon node 1,000 invalid transactions per second, each one decoded and validated before it
is refused. No size or count limit is broken, yet the CPU work grows with Mallory's rate. The defences here limit the
rate itself: counters per time window, and **token buckets**. A token bucket holds up to N tokens and refills at a
fixed rate; each message spends one token, and when the bucket is empty the message waits or is dropped. Few clients
have such limits, and no two have the same ones.

<details>
<summary><strong>G1. Nethermind's transaction flood controller</strong> - a stream of rejected transactions</summary>

**Threat.** A peer sends many transactions that the pool rejects, so that the node spends CPU on validation without
gaining anything.

**Measure.** Count rejected transactions per peer in 60 s windows. Above 10 per second, ignore most of the peer's
transaction messages; above 100 per second, disconnect; a format-invalid transaction disconnects at once.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | no equivalent; reject-ratio throttle instead (G4) | - | - |
| Nethermind | `TxFloodController`, `_checkInterval`: more than 10 rejected per second -> "downgraded", later `Transactions` and announcement messages ignored when `10 < _random.Next(0, 99)`; more than 100 per second (deferred frame transactions excluded) -> `TxFlooding`; first `AcceptTxResult.Invalid` -> `InvalidTxReceived`; `InvalidBlobProofs` -> downgrade; unproductive announcements (F6) | 60 s windows; about 89 % ignored; `TxFlooding`: 0x03, 15 min reconnect delay, -10,000 reputation; `InvalidTxReceived`: 0x10 | `TxFloodController.cs` l.34, l.90-131, l.267-278; `StatsParameters.cs` l.38; `DisconnectReason.cs` l.90, l.110 |
| reth | no per-peer rate controller; reputation per bad transaction (F8) | - | - |
| Erigon | not found | - | - |
| Besu | not found; queued messages expire instead (G5) | - | - |

**Without it.** The other clients bound such a peer only through message limits and memory budgets. `_random.Next(0,
99)` returns one of 99 values (0 to 98), and 88 of them exceed 10, so a downgraded peer loses 88 / 99 ≈ 89 % of its
transaction messages.

</details>

<details>
<summary><strong>G2. Erigon's token buckets</strong> - floods of announcements and header requests</summary>

**Threat.** A peer floods block announcements, range updates or header requests: each is small, but each costs
processing and may trigger work.

**Measure.** Token buckets per peer: disconnect on sustained block-announcement floods, drop excess range updates,
and slow down the reading of header requests.

**Specified in.** Implementation only. EIP-2481 notes in general: "Peers can always throttle or disconnect if they
don't feel treated well."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | not found | - | - |
| Nethermind | not found | - | - |
| reth | not found | - | - |
| Erigon | `blockAnnouncementsRate` for `NewBlock`, `NewBlockHashes`, `BlockRangeUpdate` ("sustained block announcement floods disconnect the peer, excess range updates are dropped"); `headerRequestsRate` for incoming `GetBlockHeaders`: the read loop waits, no disconnect | 10/s, burst 30; 10/s, burst 30 | `p2p/sentry/sentry_grpc_server.go` l.387-451 |
| Besu | not found | - | - |

**Without it.** A peer could ask for headers as fast as its link allows. Erigon's choice to wait rather than disconnect
slows the peer without punishing an honest client that syncs aggressively.

</details>

<details>
<summary><strong>G3. reth's ping limiter</strong> - a flood of Ping messages</summary>

**Threat.** RLPx `Ping` (Chapter 9) must be answered with `Pong`. A peer that sends thousands of pings per second makes
the node do work for each.

**Measure.** A token bucket for incoming pings; too many pings end the session.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | not found | - | - |
| Nethermind | not found | - | - |
| reth | `PING_TOKEN_BUCKET_CAPACITY`, refilled 1 per second -> `P2PStreamError::TooManyPings` | 5 | `eth-wire/src/p2pstream.rs` l.76, l.444-470, l.638-639 |
| Erigon | not found | - | - |
| Besu | not found | - | - |

**Without it.** Geth CVE-2023-40591 (GHSA-ppjg-v974-84cm, fixed in 1.12.1): "The p2p handler spawned a new goroutine to
respond to ping requests. By flooding a node with ping requests, an unbounded number of goroutines can be created,
leading to resource exhaustion and potentially crash due to OOM." Geth fixed the goroutine; only reth limits the rate.

</details>

<details>
<summary><strong>G4. Geth's reject-ratio throttle</strong> - batches full of refused transactions</summary>

**Threat.** A peer delivers transaction batches in which a large share is refused by the pool.

**Measure.** If more than 25 % of a batch of 128 transactions is refused, sleep 200 ms in that peer's handler, which
stops reading from the peer for that time.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | more than 25 % of an `addTxsBatchSize` batch refused -> `time.Sleep(200 * time.Millisecond)` | 128 per batch; 200 ms | `eth/fetcher/tx_fetcher.go` l.458-468 |
| Nethermind | not found (flood controller instead, G1) | - | - |
| reth | not found | - | - |
| Erigon | not found | - | - |
| Besu | not found | - | - |

**Without it.** A peer could deliver bad batches as fast as the node validates them. With the throttle, a peer whose
batches keep failing gets at most about 1 / 0.2 s = 5 bad batches per second, 5 × 128 = 640 transactions, through
that handler.

</details>

<details>
<summary><strong>G5. Besu's message expiry</strong> - queues of stale transaction messages</summary>

**Threat.** Under load, transaction and announcement messages queue up faster than the node processes them. Old
entries are no longer useful, but they still cost memory and work.

**Measure.** Drop queued transaction messages that are older than 60 s without processing them.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | not found | - | - |
| Nethermind | not found | - | - |
| reth | not found | - | - |
| Erigon | not found | - | - |
| Besu | `DEFAULT_TX_MSG_KEEP_ALIVE` | 60 s | `NewPooledTransactionHashesMessageProcessor.java` l.75-100; `TransactionPoolConfiguration.java` l.42 |

**Without it.** A burst from many peers could build a backlog that the node works through long after the transactions
have been included or replaced. The expiry bounds the backlog by age rather than by size.

</details>

<details>
<summary><strong>G6. Cell budgets (eth/72)</strong> - cell requests that drain the uplink</summary>

**Threat.** Cell requests (Section 10.12) are cheap to send and expensive to serve. Without a budget, a node can flood
a provider, or be flooded.

**Measure.** Token buckets for cell requests sent and for cell serving work.

**Specified in.** `execution/eth.md`, GetCells: "To manage uplink bandwidth usage, a node may rate-limit GetCells
requests."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxCellRequests` burst per peer, refilled every `time.Second / 9` ("Worst case 256 * 6 = 1536 cells (~3 MB)") | 256 | `eth/fetcher/blob_fetcher.go` l.43-62 |
| Nethermind | `CellServeTokenBucket`: burst of 8 × the maximum cells per transaction (`CellServeBurstMultiplier`), refill of a quarter of the maximum cells per transaction per second (`CellServeRefillDivisor`) | with 6 blobs × 128 cells: 6,144 cells; 192 cells/s | `Eth72ProtocolHandler.cs` l.85-86, l.150 |
| reth | not found (reth does not fetch cells) | - | - |
| Erigon | no eth/72 at this commit | - | - |
| Besu | not read | - | - |

The reth row describes `856ba66`; reth now fetches cells, and its request budgets were not read.

**Without it.** Geth's own comment gives the worst case it accepts: 1,536 cells of 2,048 bytes, 1,536 × 2,048 =
3,145,728 bytes, about 3 MB, in one burst per peer. Without the bucket, the burst would have no bound at all.

</details>

<details>
<summary><strong>G7. BlockRangeUpdate frequency</strong> - range updates as a flood</summary>

**Threat.** A peer sends `BlockRangeUpdate` (Section 10.9.2) far more often than needed; each update must be parsed
and may change peer selection.

**Measure.** Send updates rarely (about every 32 blocks); drop excess incoming updates.

**Specified in.** `execution/eth.md`: "It is recommended to send an update about once every two minutes." EIP-7642 says
"at most once per epoch (32 blocks)".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | update sent when the head advanced by 32 blocks | 32 blocks | `eth/handler.go` l.730-736 |
| Nethermind | not found | - | - |
| reth | `RANGE_UPDATE_INTERVAL = EPOCH_DURATION` | one epoch | `network/src/session/active.rs` l.59 |
| Erigon | `blockRangeUpdateLimiter`: excess incoming updates dropped (bucket of G2) | 10/s, burst 30 | `p2p/sentry/sentry_grpc_server.go` l.392-398, l.450, l.651 |
| Besu | not found | - | - |

**Without it.** Only Erigon limits incoming updates. Elsewhere a peer may send as many updates as it likes, each one
cheap but none useful.

</details>

<details>
<summary><strong>G8. Fairness budgets inside the node</strong> - one busy peer monopolises the event loop</summary>

**Threat.** One peer sends messages continuously, so that the task that reads its connection never yields and other
peers wait.

**Measure.** Bound how many messages are processed per poll, and how many bytes wait in buffers, so that every peer
gets a turn.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | not found | - | - |
| Nethermind | not found | - | - |
| reth | `RECEIVE_MESSAGE_BUDGET` per poll; mux `MAX_INBOUND_MESSAGES_PER_POLL`, `MAX_MUX_IN_BUFFER_BYTES`, `MAX_HANDSHAKE_SATELLITE_BYTES`, `MAX_HANDSHAKE_SATELLITE_MESSAGES`; task budgets in `budget.rs` (`DEFAULT_BUDGET_TRY_DRAIN_STREAM` and others) | 16; 32; 32 MiB; 256 KiB; 64; 10 | `network/src/session/active.rs` l.97; `eth-wire/src/multiplex.rs` l.1069-1087; `network/src/budget.rs` |
| Erigon | not found | - | - |
| Besu | not found | - | - |

**Without it.** In an event loop shared by many peers, a single busy connection delays all others. The `budget.rs`
constants are scheduling budgets inside the node, not per-peer rate limits.

</details>

<details>
<summary><strong>G9. Budgets in the specification itself (drafts)</strong> - serving rates nobody has standardised</summary>

**Threat.** New request types (dependency proofs, proof wrappers) return far more than they cost to ask for, as BALs
and cells do.

**Measure.** Specify a serving budget in the protocol text, globally and per peer.

**Specified in.** EIP-8437 (eth/75, Draft): clients "SHOULD bound served ProofWrappers bytes globally and divide the
budget fairly between peers, for example 32 MiB/s in total and at most 8 MiB/s per peer"; this is the first `eth` text
with a numeric serving budget. EIP-8512 (eth/74, Draft): "Implementations SHOULD rate limit `GetDependencyProofs`
requests per peer." EIP-8159 (eth/71) asks for rate limiting without a number.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | eth/74 and eth/75 not implemented (`ProtocolVersions` lists eth/72 down to eth/69) | - | `eth/protocols/eth/protocol.go` l.45 |
| Nethermind | not read | - | - |
| reth | not read | - | - |
| Erigon | eth/74 and eth/75 not implemented (versions eth/68 to eth/71) | - | `p2p/protocols/eth/protocol.go` l.36-47 |
| Besu | not read | - | - |

**Without it.** Every client invents its own numbers, as in D6 and D7, and the numbers disagree. A budget in the
specification lets a client tell a greedy peer from an honest one by a shared rule.

</details>

### 10.17.8 Group H: reputation, scoring, banning and disconnect reasons

A disconnect only helps if Mallory cannot come straight back. After the Lisbon node drops her, she can redial at once,
from the same address or with a new node key, and the node pays for another RLPx handshake and another `Status` check.
So clients keep memory about peers: a **reputation**, a score that goes up with useful behaviour and down with
violations; **bans**, which refuse a peer (by node ID, sometimes by IP address) for a fixed time; and **reconnect
delays**. The clients differ sharply here, from a numeric score with 12-hour bans to no memory at all. They also
differ in which `Disconnect` reason they send, which matters when an operator tries to understand why peers leave.

<details>
<summary><strong>H1. Disconnect reasons used for eth violations</strong> - one problem, five different codes</summary>

**Threat.** Not an attack in itself: without consistent reasons, operators and peers cannot tell a wrong network from
a broken message or a full node, and debugging a disconnect cascade (F8) becomes guesswork.

**Measure.** Map each violation to a `Disconnect` reason of `rlpx.md`.

**Specified in.** `rlpx.md` defines the reason codes (0x00-0x0b, 0x10) but not which `eth` violation uses which one.
devp2p issue #221 (open since 2023-01-27) records that reasons are used inconsistently.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | wrong network, genesis or fork 0x10; `Status` timeout 0x0b; message too large 0x10; bad RLP 0x02; unsolicited response 0x10; post-Merge `NewBlock` 0x10; invalid eth/70 receipts 0x10; useless 0x03; slots full 0x04 | - | `p2p/peer_error.go` l.105-122 |
| Nethermind | wrong network, genesis or fork 0x02; timeout 0x0b; too large 0x02; bad RLP 0x10 (an exception; only RLP limit errors give 0x02); unsolicited response 0x10; post-Merge `NewBlock` 0x02; invalid receipts 0x10; failed forward sync 0x00; flooding 0x03; slots full 0x04; 40+ internal reasons mapped onto wire codes | - | `DisconnectReason.cs` l.80-120; `ZeroNettyP2PHandler.cs` l.186-197 |
| reth | network, genesis, version or fork mismatch 0x02 `ProtocolBreach` (a fatal error); bad RLP and unsolicited response 0x02 `ProtocolBreach`; post-Merge `NewBlock`: none; ban -> 0x00; slots full 0x04 | - | `eth-wire/src/handshake.rs` l.105-179; `network/src/error.rs` l.108-245; `network/src/peers.rs` l.511-532 |
| Erigon | wrong network, genesis or fork 0x03; timeout 0x0b; too large 0x10; bad RLP 0x02; unsolicited response ignored; post-Merge `NewBlock` 0x10; every txpool or sync kick 0x00 (`DiscRequested`) | - | `p2p/sentry/sentry_grpc_server.go` l.1052-1057 |
| Besu | mismatch 0x10; timeout 0x0b; oversized transaction message 0x02; bad RLP 0x02; unsolicited response 0x02; post-Merge `NewBlock` 0x10; invalid receipts **0x0f**, a code not defined in `rlpx.md`; useless 0x03; slots full 0x04 | - | `DisconnectMessage.java` l.111-156 |

**Without it.** The same violation produces 0x02, 0x03 or 0x10 depending on the client. Nethermind's reason for an
unsolicited response follows from its code path (`SubprotocolException` -> `DisconnectReason.Exception` -> `Other`
0x10, `ZeroNettyP2PHandler.cs` l.188-196), read but not traced at runtime. Reasons
are hints only; a node must never rely on them for security (Chapter 9).

</details>

<details>
<summary><strong>H2. Reputation systems</strong> - a peer that misbehaves just below every threshold</summary>

**Threat.** A peer misbehaves often but never enough for one rule to disconnect it, or keeps returning after each
disconnect.

**Measure.** Keep a score per peer that accumulates good and bad events; use it to disconnect, ban or choose which
peers to keep and dial.

**Specified in.** Implementation only: no specification requires it. EIP-8070's authors considered a normative score
for cell requests and "deemed this approach brittle and dropped the feature".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | no numeric score; drops on violations; churn with protection by inclusion (H5) | none | `eth/dropper.go` |
| Nethermind | reputation "mostly based on EthereumJ impl": events and disconnect reasons change the score (for example `HandshakeCompleted` +10, `SyncStarted` +1000, very bad reasons -10,000); current = persisted / 2 + session score; used for dial selection and reconnect delays | - | `NodeStatsLight.cs` l.18; `StatsParameters.cs` |
| reth | integer reputation, `REPUTATION_UNIT` -1024; weights `BadMessage`, `BadBlock`, `BadTransactions` -16,384, `Timeout` -4,096, `Dropped` -4,096, `FailedToConnect` -25,600, `BadAnnouncement` -1,024 ("todo: current value is a hint"), `AlreadySeenTransaction` 0, `BadProtocol` `i32::MIN` (instant ban) | ban at `BANNED_REPUTATION` = -51,200 | `network-types/src/peers/reputation.rs` l.7-36, l.173-187 |
| Erigon | no score; `PenaltyKind_Kick` only (code comment: "TODO: Extend penalty kinds") | kick | `p2p/sentry/sentry_grpc_server.go` l.1052-1057 |
| Besu | initial score 100, maximum 150; useful response +1, timeout or useless response -1, disconnect for timeouts or useless responses -10; `MOST_USEFUL_PEER` chooses which peer to replace | 100..150 | `PeerReputation.java` l.36-49; `EthPeers.java` l.79-90, l.858-905 |

**Without it.** Each rule works alone, and a patient attacker stays just below each threshold. A score adds the
events up. The cost is tuning: reth's own comment calls one weight "a hint".

</details>

<details>
<summary><strong>H3. Bans and reconnect delays</strong> - straight back after a disconnect</summary>

**Threat.** Mallory redials right after being disconnected, and each attempt costs the victim a handshake.

**Measure.** Refuse a disconnected peer for some time: a ban list, a reconnect delay, or a per-address throttle.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `inboundThrottleTime` per IP; no ban list for `eth` violations found | 30 s | `p2p/server.go` l.52, l.945-964 |
| Nethermind | reconnect delay for breach, flooding, message limits; escalating delays after repeated failures (100, 200, 500 ms, 1, 2, 5, 10, 15, 30, 60 s, 5 min); recent-IP filter per /24 (IPv4) or /64 (IPv6) | 15 min; up to 5 min; 5 min | `StatsParameters.cs`; `NodeFilter.cs` l.20, l.53 |
| reth | `ban_duration`; backoff low, medium, high, `max_backoff_count` 5; inbound IP throttle | 12 h; 30 s / 3 min / 15 min, at most 1 h; 30 s | `network-types/src/peers/config.rs` l.78-90, l.152, l.203, l.210 |
| Erigon | only the inbound throttle | 30 s | `p2p/server.go` (geth fork) |
| Besu | 500-entry LRU denylist for breaches and network or genesis mismatches, no time expiry; fork ID mismatch not denylisted | 500 entries | `PeerDenylistManager.java`; `DefaultP2PNetwork.java` l.654 |

**Without it.** A disconnect costs Mallory one reconnection. With reth's 12-hour ban it costs her a new node key;
reth also bans the IP address in some cases. Besu's denylist never expires, but it holds only 500 entries, so a
determined attacker can push old entries out.

</details>

<details>
<summary><strong>H4. Trusted and static peers</strong> - exemptions that an attacker could abuse</summary>

**Threat.** Operators mark some peers as trusted or static (their own nodes, partners). Those peers bypass limits; if
one of them is compromised or misbehaves, the exemptions turn into a weakness.

**Measure.** Exempt such peers from slot limits and soft penalties, but keep hard checks and cap penalties instead of
ignoring them.

**Specified in.** EIP-2976 (on unknown transaction types): ignoring the disconnect rule "should be limited to trusted
peers only, or other situations where the risk of DoS is extremely low."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | trusted peers bypass `MaxPeers` | - | `p2p/server.go` l.826-848; `eth/handler.go` l.334-356 |
| Nethermind | static and trusted peers not disconnected on pipeline exceptions; bypass the IP filter and peer caps | - | `ZeroNettyP2PHandler.cs` l.186-197; `NodeFilter.cs` |
| reth | trusted and static peers exempt from `Dropped`, `BadAnnouncement`, `Timeout`, `AlreadySeenTransaction`; other changes capped at `MAX_TRUSTED_PEER_REPUTATION_CHANGE` | 2 x `REPUTATION_UNIT` = -2,048 | `network/src/peers.rs` l.612-668 |
| Erigon | `PenalizePeer` never removes a static or trusted peer, so every kick of groups B to J spares them | exempt | `p2p/sentry/sentry_grpc_server.go` l.1053-1060 |
| Besu | "maintained" static peers never denylisted, may exceed limits | - | `PeerDenylistManager.java` |

**Without it.** An operator could not keep a connection to its own infrastructure under load. But Nethermind's
exemption from disconnects on exceptions means a static peer that sends malformed messages stays connected; reth's cap
keeps such a peer connected while still counting the damage.

</details>

<details>
<summary><strong>H5. Churn and slot protection</strong> - slots held for a long time by a quiet attacker</summary>

**Threat.** Once Mallory holds slots with well-behaved connections, no violation rule ever removes her, and an eclipse
can build up slowly.

**Measure.** Drop a peer from time to time when the node is full, so that new peers get a chance, but protect peers
that have proved useful.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | drop a random peer every `peerDropIntervalMin`..`peerDropIntervalMax` when full; `doNotDropBefore`; protect the top `inclusionProtectionFrac` by categories `RecentFinalized`, `RecentIncluded` | 3-7 min; 10 min; 10 % | `eth/dropper.go` l.36-46 |
| Nethermind | every 30 s, if the pool is full, `DropWorstPeer`: lowest head number, then lowest total difficulty, then highest latency | 0x04 | `SyncPeerPool.cs` l.525-622 |
| reth | `DEFAULT_PEER_ROTATION_INTERVAL` (jitter 3-7 min, "matching geth's peer dropper"); `PEER_ROTATION_MIN_UPTIME` | 5 min; 10 min | `network-types/src/peers/config.rs` l.118-125 |
| Erigon | not found | - | - |
| Besu | when full, a new peer replaces the least useful one (by reputation, then height) if it is a needed snap server, a privileged peer, or an outbound peer while inbound is over its share | - | `EthPeers.java` l.858-905 |

**Without it.** Slots that are full stay full with whoever came first. Chapter 11 explains Geth's choice to protect
peers that delivered transactions which were later included in blocks.

</details>

### 10.17.9 Group I: rules after the Merge

Since the Merge, an execution client cannot validate a block on its own (Section 10.8). A `NewBlock` or
`NewBlockHashes` message from a peer is therefore useless at best. At worst it is a lever: each announced hash may make
the receiver schedule a fetch. Mallory, connected to the Lisbon node over eth/68, could announce thousands of different
hashes for the same block number, and a client that still handles these messages would schedule work for each. EIP-3675
set the rules; the clients apply them in four different ways.

<details>
<summary><strong>I1. NewBlock and NewBlockHashes after the Merge</strong> - block gossip nobody can validate</summary>

**Threat.** A peer keeps sending `NewBlock` (0x07) or `NewBlockHashes` (0x01). Forwarding such blocks would spread
data the forwarder cannot validate, and handling the announcements can trigger fetches.

**Measure.** Discard these messages after the transition, remove their handlers, and disconnect peers that keep
sending them.

**Specified in.** EIP-3675: nodes "SHOULD NOT send" them; "Beginning with receiving the `FIRST_FINALIZED_BLOCK`, the
networking stack **MUST** discard the following ingress messages"; from the next finalized block it "**MUST** remove
the handlers"; "Peers that keep sending these messages after the handlers have been removed **SHOULD** be
disconnected." `execution/eth.md` (since devp2p PR #280, 2026-08-27): "Peers that keep sending it should be
disconnected."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | no handler for 0x01 and 0x07 on eth/69 and later -> `errInvalidMsgCode` on the first message | disconnect at once, 0x10 | `eth/protocols/eth/handler.go` l.204-264, l.308 |
| Nethermind | after the terminal total difficulty: "Ignoring Message"; after `FIRST_FINALIZED_BLOCK` (`ShouldDisconnectGossipingNodes`): `GossipingInPoS` | discard, then disconnect 0x02 | `Eth62ProtocolHandler.cs` l.117-135 |
| reth | decoded and forwarded; the default `ProofOfStakeBlockImport` ignores them (empty `on_new_block`) | no disconnect found | `network/src/import.rs` l.89-92 |
| Erigon | eth/69 and later: "deprecated block announcement" -> `DiscSubprotocolError`; eth/68: rate-limited (G2), at most `maxBlockHashesPerMsg` | disconnect 0x10; 10/s burst 30, 4,096 hashes | `p2p/sentry/sentry_grpc_server.go` l.387-451, l.460-665 |
| Besu | once a finalized block is known -> `SUBPROTOCOL_TRIGGERED_POW_BLOCKS` | disconnect, 0x10 | `MergePeerFilter.java`; `EthProtocolManager.java` l.276-285 |

**Without it.** Besu advisory GHSA-j2j5-x2rr-cv75 (published 2026-08-14, CertiK findings, fixed in 26.7.1): "A peer
that completes the eth/68 handshake could drive uncontrolled scheduled block-fetch work (memory and threads) ... by
sending many different hashes for the same block number." The fix keyed requested blocks by block number, "bounding
outstanding work to roughly (connected peers x propagation range)".

</details>

> **Design decision: what to do with block gossip after the Merge**
>
> - **The question.** A peer sends `NewBlock` or `NewBlockHashes` on a proof-of-stake network. EIP-3675 (2021-2022)
>   gave a sequence: discard from the first finalized block, remove the handlers from the next one, then disconnect
>   peers that "keep sending". Each client turned that sequence into code differently.
> - **The options.** (a) No handlers at all on current versions, so the first such message disconnects (Geth; Erigon on
>   eth/69 and later). (b) Follow EIP-3675 step by step: ignore, then disconnect after finality (Nethermind; Besu once a
>   finalized block is known). (c) Ignore the messages and never disconnect (reth). (d) Keep handling them on old
>   versions, with a rate limit (Erigon on eth/68).
> - **The choice and the reason.** EIP-3675 chose (b) for the transition: during the Merge itself old and new nodes had
>   to coexist, and a peer might send one late message honestly. Four years after the Merge the reason for patience is
>   gone, so Geth applies "remove the handlers" literally: one message is enough. The sources give no reason for reth's
>   (c).
> - **If we had chosen differently.** With (c), a peer can send these messages forever; reth decodes each one before
>   ignoring it, so the cost is decoding work bounded by the 10 MiB message limit. The Besu advisory shows the worst
>   case of a client that still handled them on eth/68: unbounded fetch work and threads from one peer. With (a), a
>   client with a stale code path that sends one `NewBlockHashes` after the Merge loses all Geth peers at once; the
>   honest cost of strictness is that it leaves no room for such mistakes.
> - **Status.** Mainnet since the Merge (2022-09-15) for the EIP-3675 rules; the client behaviour above is that of the
>   commits in Table 10.4. The messages remain assigned in eth/72 (Section 10.8.2).

### 10.17.10 Group J: sync protections

A syncing node is the most exposed node: it asks strangers for hundreds of gigabytes and has nothing yet to check them
against except the chain head. Mallory's oldest trick, from the eth/60 era (Section 10.4), is a long invented chain
that looks real until the node has downloaded much of it. A newer trick is a block's receipts split over many messages
(eth/70), where the node must buffer pieces it cannot yet verify. The defences anchor the header chain at the head
that the consensus client provides, check every body, receipt list and BAL against its header, apply sanity checks to
partial receipt lists, bound the sync queues, and choose sync peers with care.

<details>
<summary><strong>J1. Header chain anchored at the consensus-layer head</strong> - a long fake chain</summary>

**Threat.** A peer feeds a long fake header chain, and the node downloads much of it before the lie shows.

**Measure.** Since the Merge, the target head comes from the consensus client. Headers are fetched backwards from it,
and each batch must link by parent hash to the trusted head, so a fake chain fails at its first header.

**Specified in.** `execution/eth.md`, Chain Synchronization: "It is assumed that every node is aware of the canonical
chain somehow, be it through communication with a consensus node, or by acting as a light client to the Ethereum
consensus protocol." With a known head, "the node will first fetch headers from the head down to the genesis block".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | skeleton sync: headers that do not link to the subchain anchored at the consensus-layer head -> "Invalid skeleton headers" -> drop; header timeout -> "Header request timed out, dropping peer" | drop | `eth/downloader/skeleton.go` l.846-862, l.1040-1064 |
| Nethermind | header sync: `HeaderResponseTooLong`, `InconsistentHeaderBatch`, `UnexpectedParentHeader` -> `ReportBreachOfProtocol` (`InvalidHeader` is defined but no use was found) | disconnect, 0x02 | `HeadersSyncFeed.cs` l.822-885; `SyncPeerPool.cs` l.110-121; `DisconnectReason.cs` l.96 |
| reth | downloaders crate | not read | - |
| Erigon | `ErrTooManyHeaders`, `ErrNonSequentialHeaderNumbers`, `ErrNonSequentialHeaderHashes`, and for backward fetches `ErrUnexpectedHeaderHash` -> kick | disconnect, 0x00 | `execution/p2p/fetcher_penalizing.go` l.30-37; `execution/p2p/peer_penalizer.go` l.38 |
| Besu | `BREACH_OF_PROTOCOL_NON_SEQUENTIAL_HEADERS` | disconnect, 0x02 | `PeerTaskValidationResponse.java` l.22-28 |

**Without it.** A forward download from genesis would have to trust each peer's claim of the head, the weakness that
eth/62 began to repair (Section 10.4). Chapter 12 explains the backward sync in full.

</details>

<details>
<summary><strong>J2. Bodies, receipts and BALs checked against the header</strong> - correct headers, wrong contents</summary>

**Threat.** A peer serves correct headers but wrong bodies, receipts or BALs.

**Measure.** Check each piece against the root or hash in its header: transactions root, withdrawals root, ommers hash,
receipts root (with blooms recomputed for eth/69), and the BAL hash.

**Specified in.** `execution/eth.md`: "Retrieved block bodies must be validated against the headers." For BALs: "The BAL
must be validated by computing `keccak256(rlp.encode(bal))` and comparing against the `block-access-list-hash` in the
corresponding block header."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | roots computed in `hashBodyParts` and in the metadata of `dispatchReceipts`, for comparison with the header | - | `eth/protocols/eth/handlers.go` l.448, l.545, l.577 |
| Nethermind | fast sync: transactions or ommers root (`InvalidTxOrUncle`), receipts root (`InvalidReceiptRoot`) -> 0x02; forward sync: invalid bodies, invalid receipt root, withheld or invalid BAL -> `ForwardSyncFailed`, 0x00; all through `ReportBreachOfProtocol` | disconnect | `BodiesSyncFeed.cs` l.339; `ReceiptsSyncFeed.cs` l.438; `BlockDownloader.cs` l.570, l.723, l.821-831; `SyncPeerPool.cs` l.110-121 |
| reth | not read | - | - |
| Erigon | `ErrTooManyBodies`, `ErrMissingBodies`, `ErrBodyDoesNotMatchHeader`, `ErrInvalidBodyRLP` -> kick | disconnect, 0x00 | `execution/p2p/fetcher_penalizing.go` l.39-44 |
| Besu | `RESULTS_DO_NOT_MATCH_QUERY` (useless response); invalid receipts -> `INVALID_RECEIPT_RETURNED` | useless / disconnect, 0x0f | `PeerTaskValidationResponse.java` l.22-28; `GetSyncReceiptsFromPeerTask.java` l.205-262 |

**Without it.** The node would import data that no header vouches for. B7 shows a subtle failure even with the check:
Besu verified the root over a re-encoding but stored the peer's original bytes, so appended data slipped through.

</details>

<details>
<summary><strong>J3. Sanity checks on partial receipt lists (eth/70)</strong> - pieces that cannot be verified yet</summary>

**Threat.** A partial receipt list (Section 10.10) cannot be checked against `receipts-root` until the last piece
arrives. Mallory can send pieces that look plausible and make the node buffer more than 10 MB of unverified data.

**Measure.** Check each piece: the number of receipts against the number of transactions, the size of each receipt
against its transaction's gas limit, and the total size against the block gas limit.

**Specified in.** EIP-7975: "Downloading block receipts across multiple messages creates new attack surface. Partial
receipt lists cannot be verified against the block header ... Verify the total number of delivered receipts matches
the count of transactions. Verify the size of each receipt against the gas limit of the corresponding transaction,
i.e. reject if it is larger than gaslimit/8. Verify the total downloaded receipts size is no larger than allowed by the
block gas limit."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | error on an empty response marked incomplete and on a single empty list marked incomplete; `validateBlockReceipts`: receipts <= `gasUsed/minTxGas` (`minTxGas` fork-dependent: `params.TxBaseCost2780` after Amsterdam, `params.TxGas` after Prague, `21000 - 21000/5` after London) and log bytes <= `gasUsed/params.LogDataGas`; uses the header's `gasUsed`, not each transaction's gas limit; no per-receipt check | partial | `eth/protocols/eth/peer.go` l.538-651 |
| Nethermind | response above 10 MiB, more receipts than requested, a partial response below `SoftOutgoingMessageSizeLimit / 4` ("below minimum size"), no progress, receipt count vs transactions, "Receipt size exceeds transaction gas limit allowance", "Block receipts size exceeds block gas limit allowance", decreasing cumulative gas, gas-used mismatch -> `SubprotocolException` | all three EIP checks plus a 512 KiB minimum page; disconnect | `Eth70ProtocolHandler.cs` l.315-840 |
| reth | not read in detail | - | - |
| Erigon | not read in detail (serves eth/70 with `Eth70ResponseSizeLimit`) | - | - |
| Besu | receipts per block <= transactions; complete lists against `receipts-root`; partial: each receipt <= `txGasLimitUpperBound / 8`, total <= block `gasLimit / 8` -> `INVALID_RECEIPT_RETURNED` | disconnect, 0x0f | `GetSyncReceiptsFromPeerTask.java` l.205-262 |

**Without it.** EIP-7975 admits that some unverified buffering "cannot be avoided". The checks bound it. Only
Nethermind implements all three checks of the EIP; Geth uses the block's `gasUsed` and Besu an upper bound of the
transaction gas limit instead of each transaction's own limit, so a single oversized receipt passes their checks as
long as the totals fit.

</details>

<details>
<summary><strong>J4. Bounded sync queues</strong> - data arriving faster than it can be imported</summary>

**Threat.** Fast peers, or Mallory, deliver headers and bodies faster than the node can import them; the queues of
downloaded but unprocessed data grow.

**Measure.** Cap the number of items fetched per request and the size of the import queues.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `maxQueuedHeaders` ("DOS protection"); `MaxBlockFetch`, `MaxHeaderFetch`, `MaxReceiptFetch`, `MaxBALFetch` | 32 * 1024; 128, 192, 256, 128 | `eth/downloader/downloader.go` l.44-49 |
| Nethermind | `MaxHeaderFetch`, `MaxBodyFetch` | 512; 256 | `NethermindSyncLimits.cs` l.8-9 |
| reth | not read | - | - |
| Erigon | not read | - | - |
| Besu | not read | - | - |

**Without it.** A downloader that never stops fetching while import lags holds an ever-growing amount of unverified
data in memory. Geth's comment on `maxQueuedHeaders` names the purpose directly: "DOS protection". Its queue of
32,768 headers is enough for about 4.5 days of 12-second blocks (32,768 × 12 s = 393,216 s).

</details>

<details>
<summary><strong>J5. Peer selection during sync</strong> - a sync stalled by poor peers</summary>

**Threat.** A syncing node keeps peers that are behind, slow or unable to serve, and its sync slows to their pace.

**Measure.** Rank sync peers, put weak ones to sleep, drop the worst, and reserve slots for useful ones.

**Specified in.** Implementation only. `execution/eth.md` limits it: clients "must take care to not disconnect all
syncing peers purely on the basis of their BlockRangeUpdate."

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | snap-peer reservation during snap sync (A9) | `all-snp > snp+5` | `eth/handler.go` l.334-356 |
| Nethermind | `DropWorstPeer` (H5); weak peers sleep after `SleepThreshold` failures | every 30 s; 2 | `SyncPeerPool.cs` l.525-622; `PeerInfo.cs` l.20 |
| reth | not found | - | - |
| Erigon | not found | - | - |
| Besu | head check after the handshake and trailing-peer cap (A9) | - | `EthPeers.java` l.610-650 |

**Without it.** Sync speed is set by the worst peer the node happens to have. The opposite error is also real: a node
that drops every syncing peer may cut itself off from the network when many nodes sync at once.

</details>

### 10.17.11 Group K: connection-level measures

Before any `eth` rule runs, the node decides whom to talk to at all. An **eclipse attack** surrounds a victim with
attacker nodes, so that everything the victim learns passes through the attacker (Chapter 4). In 2018 Marcus, Heilman
and Goldberg showed that two hosts with one IP address each could eclipse a Geth node, partly by filling all its
connection slots with unsolicited inbound connections; Geth 1.8.0 added a cap on inbound peers in response. A Geth
node with default settings keeps 50 peers: 50 / 3 = 16 dialled by the node itself (integer division) and 34 inbound.
Mallory can fill at most the 34 inbound slots from outside; the 16 that the Lisbon node chooses itself stay out of her
reach unless she also poisons discovery (Chapter 8). The measures of this group are not part of `eth`, but every `eth`
defence relies on them.

<details>
<summary><strong>K1. Peer limits and the inbound share</strong> - all slots filled from outside</summary>

**Threat.** Mallory opens enough inbound connections to fill every slot, so the victim talks only to her (eclipse).

**Measure.** Cap the total number of peers and reserve a share of slots for connections the node dials itself.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `MaxPeers`; `defaultDialRatio`: `MaxDialedConns = MaxPeers / 3`, `MaxInboundConns = MaxPeers - MaxDialedConns` | 50; 16 dialled, 34 inbound | `node/defaults.go` l.74; `p2p/server.go` l.49, l.539-556 |
| Nethermind | `MaxActivePeers`; inbound sessions above `MaxActivePeers + MaxActivePeerMargin` -> `HardLimitTooManyPeers`; no inbound/outbound ratio found | 50; margin 10 | `NetworkConfig.cs` l.32; `PeerManager.cs` l.126, l.975-1012, l.1335-1350 |
| reth | `DEFAULT_MAX_COUNT_PEERS_OUTBOUND`, `DEFAULT_MAX_COUNT_PEERS_INBOUND` | 100 outbound, 30 inbound | `network-types/src/peers/config.rs` l.14-17 |
| Erigon | `MaxPeers`; `defaultDialRatio` (Geth fork) | 64; 3 | `node/nodecfg/defaults.go` l.52-53; `p2p/server.go` |
| Besu | `DEFAULT_MAX_PEERS`; inbound at most `DEFAULT_FRACTION_REMOTE_CONNECTIONS_ALLOWED`; excess -> `TOO_MANY_PEERS` | 25; 0.6 (15 inbound) | `RlpxConfiguration.java` l.29; `EthPeers.java` l.735-790 |

**Without it.** Before Geth 1.8.0, a node had no limit on unsolicited inbound connections, and Marcus et al. could
monopolise all of them. Note reth's inverted default: more outbound (100) than inbound (30) slots. The Geth, Erigon and
Besu defaults were read from `node/defaults.go`, `node/nodecfg/defaults.go` and `DefaultCommandValues.java` (l.96,
l.117) at the same commits.

</details>

<details>
<summary><strong>K2. Inbound throttling per address</strong> - reconnect floods from one address</summary>

**Threat.** Mallory reconnects from the same address again and again, with new node keys, to grab any slot that frees
up and to make the victim run handshakes.

**Measure.** Accept at most one inbound attempt per address (or address range) per time window.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `inboundThrottleTime`: one inbound attempt per non-LAN IP | 30 s | `p2p/server.go` l.52, l.945-964 |
| Nethermind | recent-IP filter: one inbound connection per IP bucket per `DefaultTimeoutMs`; buckets /24 (IPv4) and /64 (IPv6) with `FilterPeersBySameSubnet = true`; cache `max(4, 4 x MaxActivePeers)`; static and trusted peers bypass it | 5 min per /24 | `NodeFilter.cs` l.20, l.53; `RlpxHost.cs` l.457 |
| reth | `INBOUND_IP_THROTTLE_DURATION`; `MAX_INCOMING_IP_THROTTLE_ENTRIES` | 30 s per IP; 16,384 entries | `network-types/src/peers/config.rs` l.14-25; `network/src/peers.rs` l.49 |
| Erigon | `inboundThrottleTime` (Geth fork) | 30 s per IP | `p2p/server.go` l.64 |
| Besu | `PendingInboundConnectionLimiter`: at most one pending inbound handshake per source (IPv4 address or IPv6 /64; local addresses exempt) | 1 pending | `PendingInboundConnectionLimiter.java` l.35-110 |

**Without it.** Henningsen et al. ("False Friends", 2019) eclipsed long-running Geth nodes with two IP addresses;
Geth 1.9.0 answered with the 30 s throttle. Nethermind's /24 bucket is the strictest: a whole /24 network gets one
inbound connection per 5 minutes.

</details>

<details>
<summary><strong>K3. Pending handshake limits</strong> - many half-finished handshakes</summary>

**Threat.** Mallory opens many TCP connections and starts many RLPx handshakes at once. Each costs the victim
elliptic-curve work and memory before any check of identity has run.

**Measure.** Bound the number of handshakes in progress.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `defaultMaxPendingPeers` | 50 | `p2p/server.go` l.48 |
| Nethermind | inbound sessions awaiting `Hello` capped at `MaxActivePeers + 10` | 60 | `PeerManager.cs` l.975-1012 |
| reth | `DEFAULT_MAX_COUNT_CONCURRENT_OUTBOUND_DIALS`; pending inbound capacity | 30 | `network-types/src/peers/config.rs` l.14-25 |
| Erigon | `MaxPendingPeers` | 1,000 | `node/nodecfg/defaults.go` l.52-53 |
| Besu | global pending maximum; connect timeout `TIMEOUT_SECONDS` | 10 s | `PendingInboundConnectionLimiter.java` l.35-110 |

**Without it.** Handshakes cost CPU (one ECDH and signature check each, Chapter 9). An unbounded number of handshakes
in progress turns the handshake itself into the attack. Erigon's default of 1,000 is 20 times Geth's.

</details>

<details>
<summary><strong>K4. Address and client filters</strong> - connections the operator never wants</summary>

**Threat.** In private or restricted setups, any stranger that can reach the port can connect and use slots.

**Measure.** Let the operator restrict peers by address range, by client name, or to a fixed list.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `NetRestrict` CIDR allow-list | operator setting | `p2p/server.go` l.945-964 |
| Nethermind | `ClientIdMatcher` regex on the `Hello` client ID (250 ms regex timeout) -> `ClientFiltered`; static-only mode | operator setting | `ProtocolValidator.cs` l.57-79 |
| reth | `ip_filter` (netrestrict); ban list checked on every inbound connection; `enforce_enr_fork_id` (default false) requires a verified ENR fork ID before adding discovered peers | operator setting | `network/src/peers.rs` l.355-415 |
| Erigon | `NetRestrict` (Geth fork) | operator setting | `p2p/server.go` l.913 |
| Besu | permissioning (allow and deny lists) | operator setting | `PeerPermissions.java`; `NodeLocalConfigPermissioningController.java` |

**Without it.** A private network would depend on firewall rules alone. reth's optional ENR fork ID check moves the
fork filter (A3) earlier, before any connection is made (Chapter 8). Nethermind's client-ID filter uses the `Hello`
name in the opposite way to an attacker (L1): to choose peers rather than to find vulnerable ones.

</details>

<details>
<summary><strong>K5. Keep-alive and idle timeouts</strong> - dead connections that hold slots</summary>

**Threat.** A connection goes silent: the peer crashed, the path broke, or Mallory stops reading and writing.
The slot stays occupied.

**Measure.** Send `Ping` at intervals and close connections that do not answer or stay idle too long.

**Specified in.** `rlpx.md` defines `Ping`/`Pong` and reason 0x0b ("Ping timeout") but no intervals.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `pingInterval`; `frameReadTimeout`; `frameWriteTimeout` | 15 s; 30 s; 20 s | `p2p/peer.go` l.48; `p2p/server.go` l.60-63 |
| Nethermind | `Timeouts.P2PPing` | 3 s | `Timeouts.cs` (Nethermind.Network) |
| reth | `PING_INTERVAL`, `PING_TIMEOUT` | 60 s; 15 s | `eth-wire/src/p2pstream.rs` l.65-76 |
| Erigon | `pingInterval`, `frameReadTimeout`, `frameWriteTimeout` (Geth fork) | 15 s; 30 s; 20 s | `p2p/peer.go` l.53; `p2p/server.go` l.68-71 |
| Besu | `IdleStateHandler(15, 0, 0)`: after 15 s without inbound data a `Ping`; next idle event with a pong outstanding -> `TIMEOUT` | 15 s | `DeFramer.java` l.247; `WireKeepAlive.java` l.44-70 |

**Without it.** A slot held by a dead connection is a slot an honest peer cannot use. The values differ by a factor of
four (15 s in Geth, Erigon and Besu, 60 s in reth), so a dead connection holds a reth slot longer. Chapter 9 describes
the keep-alive mechanism itself.

</details>

<details>
<summary><strong>K6. Too many peers</strong> - refusing politely when full</summary>

**Threat.** A full node keeps receiving connection attempts. It must refuse cheaply and tell the peer to try later,
without treating it as an enemy.

**Measure.** Complete the handshake (or drop a pending one) and send `Disconnect` with reason 0x04, "Too many peers".

**Specified in.** `rlpx.md` defines reason 0x04, "Too many peers".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `postHandshakeChecks`: `DiscTooManyPeers` (trusted peers exempt); `h.peers.len() >= h.maxPeers` | 0x04 | `p2p/server.go` l.826-848; `eth/handler.go` l.334-356 |
| Nethermind | `TooManyPeers` after `Hello` above `MaxActivePeers` (static and trusted exempt); `HardLimitTooManyPeers` before | 0x04 | `PeerManager.cs` l.975-1012, l.1335-1350 |
| reth | no inbound capacity -> `TooManyPeers` | 0x04 | `network/src/peers.rs` l.511, l.532 |
| Erigon | `DiscTooManyPeers` (Geth fork) | 0x04 | `p2p/server.go` l.825-827 |
| Besu | `TOO_MANY_PEERS` | 0x04 | `EthPeers.java` l.493, l.735-790, l.903 |

**Without it.** All five clients agree here. Nethermind remembers the reason in its reputation table (1 min delay,
-300) when a remote node sends it.

</details>

<details>
<summary><strong>K7. Browser peers (QUIC and WebTransport)</strong> - cheap peers in large numbers</summary>

**Threat.** Peers that run in web browsers can be created in large numbers at low cost and may share addresses.

**Measure.** Give them their own budget, separate from normal peers, with a per-address cap and a cooldown after an
invalid message.

**Specified in.** Implementation only: no specification requires it.

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | `MaxBrowserPeers`, `MaxBrowserPeersPerIP`; `browserInvalidThrottleTime` reconnection cooldown after an invalid message | 100; 8; 5 min | `node/defaults.go` l.75-76; `p2p/server.go` l.53-56, l.983 |
| Nethermind | not found | - | - |
| reth | not found | - | - |
| Erigon | not found | - | - |
| Besu | not found | - | - |

**Without it.** Browser peers would compete for the same slots as full nodes. The budget is new in Geth in 2026;
Chapter 9 mentions the QUIC transport draft.

</details>

### 10.17.12 Group L: privacy

The last group has a single entry, and it is a gap rather than a defence. The `eth` protocol does nothing to hide
which node first offered a transaction. Mallory can run a node with many connections, note which neighbour sends her
each transaction first, and guess that this neighbour is the origin, or close to it. This is the **first-spy
estimator** of Chapter 24. Client behaviour can make the guess easier.

<details>
<summary><strong>L1. No origin protection in the protocol</strong> - who sent this transaction first?</summary>

**Threat.** An observer connected to many nodes links transactions to the node, and so often to the IP address, where
they were submitted.

**Measure.** None in the protocol. Clients only differ in how much their propagation policy reveals.

**Specified in.** Nothing: no `eth` text addresses origin privacy. EIP-8408 notes that per-transaction cell masks
"reveal more information about a requester's missing data", and EIP-8070 notes that a builder switching to eager mode
only before building "compromises its privacy, increasing the risk of DoS attacks against it".

**In the clients.**

| Client | Rule or constant | Value | Where |
|---|---|---|---|
| go-ethereum | one push set per sender, from a keyed hash with a random per-node key: all transactions of one sender leave a node on the same links | per sender | `eth/handler.go` l.783-806 |
| Nethermind | relayed transactions are announced only; local transactions without blobs and of at most 4 KiB are pushed in full to every peer that has not announced them, and pushed again after new heads (reading of the code, see below) | local, at most 4 KiB: full push to all peers | `TxBroadcaster.cs` l.121-139, l.235-277, l.377, l.456-474; `SyncPeerProtocolHandlerBase.cs` l.229-249; `Eth68ProtocolHandler.cs` l.383-424; `TransactionExtensions.cs` l.20, l.148 |
| reth | not analysed | - | - |
| Erigon | local transactions pushed to 10 peers with no size limit, remote ones to 3 and only below 4 KiB (reading of the code) | 10 vs 3 | `txnprovider/txpool/pool.go` l.3110, l.3125-3130 |
| Besu | not analysed | - | - |

**Without it.** The following is a reading of the code at the commits of Table 10.4 (Nethermind `9f7193e5`), not a
published finding, and no published study confirms it. The path in Nethermind is this:

- A transaction received from a peer enters the pool and goes to `TxBroadcaster.Broadcast(tx, false)` (`TxPool.cs`
  l.2079), which only queues it. Once a second, `TxBroadcaster.cs` l.377 sends the queue with
  `NotifyAllPeers(_txsToSend, false)`. With `false`, the eth/65 to eth/72 handlers send announcements only
  (`Eth68ProtocolHandler.cs` l.397-424).
- A transaction submitted through `eth_sendRawTransaction` or `eth_sendTransaction` carries the flag
  `PersistentBroadcast` (`EthRpcModule.cs` l.782; `PersistentBroadcastEnabled` is true by default). If its maximum fee
  is at least 70 % of the base fee, `TxBroadcaster.cs` l.121-139 and l.456-474 hand it to every peer. The handler of a
  peer sends nothing if that peer announced the hash before (`SyncPeerProtocolHandlerBase.cs` l.229-241). Otherwise it
  sends a full `Transactions` message if the transaction carries no blobs and is at most 4 KiB (`CanBeBroadcast`,
  `TransactionExtensions.cs` l.20, l.148); otherwise it sends an announcement (`Eth68ProtocolHandler.cs` l.383-395).
- After each new head, a share of the local transactions (5 % plus one, by default) is pushed again, in full if at
  most 4 KiB and without blobs (`TxBroadcaster.cs` l.235-327).

So the reading is right with two limits: it holds for local transactions of at most 4 KiB without blobs, and it
requires the observer to know that the sender runs Nethermind (the `Hello` client ID says so). Under these conditions,
a full `Transactions` message from a Nethermind node over eth/65 or later means that the transaction was submitted to
that node, or that the node is pushing one of its own local transactions again.

Erigon leaks in a narrower case, by the same kind of reading (`txnprovider/txpool/pool.go` l.3094-3137 at `bb867db3`).
It pushes remote transactions only below 4 KiB, to 3 peers, but local ones of any size without blobs, to 10 peers. A
full push of a transaction of 4 KiB or more from an Erigon node therefore marks it as local. Other leaks: the `Hello`
client ID reveals the client version, which helps attackers find vulnerable nodes.

</details>

### 10.17.13 What differs between the clients, and what remains open

Table 10.6 collects the places where the five clients behave differently. Each cell summarises a measure above; open
the measure for the constant, the file and the line.

Table 10.6 - Where the five clients differ (commits of Table 10.4; changes to 23 December 2026 in brackets)

| Aspect (measure) | go-ethereum | Nethermind | reth | Erigon | Besu |
|---|---|---|---|---|---|
| Inbound `eth` message limit (B4) | 10 MiB | 16 MiB (RLPx cap only) | 10 MiB | 10 MiB | 10 MiB; 1 MiB for `Transactions` |
| `vsn` in `Status` (A4) | must equal | ignored | must equal | must equal (range check with equal ends) | check not found |
| `Status` timeout (A5) | 5 s | 3 s | 10 s | 5 s | 20 s |
| Second `Status` (A1) | disconnect | disconnect | disconnect | disconnect | checks run again, accepted |
| Required-block challenge (A8) | if configured; timeout -> 0x03 | not found | if configured; failure -> ban | not found | if configured; mismatch -> 0x10 |
| p2p version in `Hello` (A10) | not checked | 4 or 5, else 0x06 | must equal 5, else 0x06 [now: at least 5] | not checked | not checked |
| Wrong fork ID (A3) | disconnect | disconnect, not redialled | 3 min backoff | disconnect | disconnect, not denylisted |
| Unsolicited response (C2) | disconnect | disconnect (pooled transactions: ignore) | disconnect | ignore | disconnect |
| Late response (C3) | disconnect after 5 min | ignore | session closed after 2 min | ignore | useless if other requests of that type are outstanding, else unsolicited: disconnect |
| Response size (D1) | 2 MiB soft | 2 MiB soft; 10/15 MiB hard | 2 MiB soft | 2 MiB soft | up to 10 MiB |
| Push policy (E2, E3) | ⌈√n⌉ per sender, at most 4 KiB | relayed: announce only; local (at most 4 KiB): all peers | round(√n), no size rule | 3 or 10 peers; announce to 6 or 20 | round(√n), no size rule |
| Delivery vs announcement (F5) | ±8 bytes | exact | no check found [now ±8 bytes] | ±8 bytes | exact |
| Invalid transaction (F8) | discard | disconnect (format errors) | -16,384, ban after four | kick (malformed, oversized) | discard |
| Block gossip after the Merge (I1) | disconnect at once | discard, then disconnect | ignore | disconnect on eth/69+ | disconnect after finality |
| Reputation and bans (H2, H3) | none; churn | score; 15 min delays | score; 12 h ban | none | score 100-150; 500-entry denylist |
| Rate limits (G1-G5) | 200 ms reject throttle | flood controller | ping limiter | token buckets | 60 s message expiry |
| Default peers (K1) | 50 (34 inbound) | 50 (no inbound share) | 100 out + 30 in | 64 | 25 (at most 15 inbound) |
| Inbound throttle (K2) | 30 s per IP | 5 min per /24 | 30 s per IP | 30 s per IP | 1 pending per IP |
| eth/72 cells (D7, F10) | yes | yes, with free-rider rule | serves cells, does not fetch [now fetches] | no eth/72 | supported, limits not read [serves, not advertised] |

**Measures found in one client only.** Geth: the per-sender push set, churn with inclusion protection, the 200 ms reject
throttle, and the 5-minute tracker that disconnects very late responses. Nethermind: the transaction flood controller,
the test for unproductive announcers, a disconnect for more than 1,024 requested headers, the minimum page size for
eth/70 receipts, the per-/24 inbound filter, and the client-ID filter. reth: the ping limiter, 12-hour bans, the
inverted outbound/inbound default, and the 320-entry known-transaction cache. Erigon: token buckets on block
announcements and header requests, the cap of 32 BAL regenerations, and announcing to only 6 peers. Besu: the 1 MiB
`Transactions` limit, the denylist without expiry, the 60 s message expiry, 10 MiB responses, the non-standard
disconnect code 0x0f, and accepting a second `Status`.

**What the specifications leave open (23 December 2026).**

- The conflict between EIP-2976 and `execution/eth.md` on payloads invalid for their type (devp2p issue #311, open). As
  F8 shows, this is not academic: rule differences between clients already caused disconnect cascades in 2026.
- Disconnect reasons are used inconsistently (devp2p issue #221, open since 2023-01-27; H1), and Besu uses a code
  (0x0f) that `rlpx.md` does not define.
- There are no normative inbound item limits. Clients disagree: 4,096, 16,384 or no limit for announcements (B5).
- There is no normative timeout for any request (C6).
- `rlpx.md` says that implementations "must ignore any difference in protocol version", yet reth and Nethermind
  disconnect peers whose p2p version in `Hello` they do not expect (A10; reth, since December, only below 5).
- "Soft limit" is defined only in EIP-8159 and the eth/74 draft (D1); Besu does not apply a 2 MiB soft limit at all.
- EIP-7975's per-transaction receipt check is implemented in full by one client only (J3).
- EIP-8159 asks for rate limiting of BAL requests; no client has a BAL rate limiter (D6).
- Only EIP-8437, a draft, specifies a numeric serving budget (G9).

**What remains unprotected or unknown.**

- Origin privacy: nothing in the protocol protects it (L1).
- A peer that answers requests but almost never delivers what it announced is punished only by Nethermind; reth and
  Besu punish only timeouts (F6). Free riding on cells is limited only by
  Nethermind among the clients read (D7).
- Four Geth advisories of 2026 describe denial of service "via malicious p2p message" (CVE-2026-22862 and
  CVE-2026-22868 in January; CVE-2026-26313 and CVE-2026-26314 in February: crash, CPU and memory), with "More details
  to be released later". The triggering messages were not public on 2026-11-27, so the measures that fixed them cannot
  be listed here.
- Not verified for this section: for reth, the downloaders crate (J1, J3) and RLP canonicality in `alloy_rlp`; for
  Erigon, eth/70 receipt checks, a per-peer known-transaction cache, the RLPx Snappy check (assumed identical to Geth)
  and the size of refused-hash caches; for Besu, the full set of eth/72 cell limits, whether a pushed
  blob transaction disconnects, the outstanding-request limit and the exact reason for the 10 MiB `DeFramer` limit; for
  Nethermind, the runtime path from `SubprotocolException` to the wire reason.

The list will not stay complete for long. Every new version adds messages that return more than they cost to ask for:
BALs in eth/71, cells in eth/72, dependency proofs and proof wrappers in the eth/74 and eth/75 drafts. Post-quantum
signatures will push most transactions over the 4 KiB push threshold (Section 10.16). Each such change moves the
balance between push and pull, between soft and hard limits, and between tolerance and punishment that this section
describes.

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
  paginated receipts because one block's receipts can exceed 10 MiB above about 83 million gas; Glamsterdam's limit of
  200 million gas is scheduled on mainnet for 26 January 2027.
- eth/70 is in mainnet use between clients that offer it (Geth since May 2026). eth/71 serves block access lists in
  their own messages, and eth/72 replaces blob transfer in the pool by cell requests with 128-bit masks; both are
  specified and implemented in Geth, but their content is not in mainnet use on 23 December 2026.
- Three unrelated drafts claimed eth/73 in the autumn of 2026; by 27 November they were arranged as a chain (eth/73
  indexed cell masks, EIP-8408; eth/74 dependency proofs, EIP-8512; eth/75 proof wrappers, EIP-8437), with two drafts
  competing for eth/76 until 30 November, a direct cost of keeping one linear version sequence instead of feature
  capabilities.
- The specification describes honest behaviour and sets few hard rules for defence (a message limit of "typically
  10 MiB", soft response limits, a few "should disconnect" sentences), so almost all of the 79 measures of Section 10.17
  are client policy: limits, timeouts, caches, rate limits and penalties.
- The five clients choose differently where the specification is silent or ambiguous: how hard to punish a wrong fork
  ID, late responses, oversized requests and invalid transactions, whether to push full transactions, and what to do
  with block gossip after the Merge. When their rules differ, honest nodes can disconnect each other, as the 2026 Besu
  advisory on oversized transactions showed.
- Some threats remain open on 23 December 2026: nothing protects the origin of a transaction, only one client punishes a
  peer that answers requests but almost never delivers what it announced, no client rate-limits BAL requests, and four
  Geth advisories of 2026 are still undisclosed.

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
9. A `GetPooledTransactions` request carries 4,096 hashes that the server does not know. Why does the 2 MiB soft
   response limit not bound the server's work, and which measure does?
10. Mallory announces 256 transactions of 112 bytes each to a Geth node and then delivers 128 KiB transactions. How
    many bytes did the fetcher plan for, what stops the delivery, and which measure punishes her?
11. In 2026 a Besu node without a 128 KiB size cap relays a few 150 KiB transactions. What happens to its reth and
    Erigon peers, and which sentence of `execution/eth.md` would have avoided the cascade if every client followed it?
12. reth backs off for 3 minutes from a peer with a wrong fork ID but bans a peer with a wrong genesis. Why the
    difference, and what would each choice cost if applied to the other case?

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
9. Unknown hashes produce no bytes in the response, so the byte limit never triggers, but each one still costs a pool
   lookup. A cap on lookups per request bounds the work (measure D2): Geth's `maxPooledTxServe` of 4,096, or the 256
   transactions that Nethermind, reth, Erigon and Besu serve at most.
10. By the announced sizes, 256 × 112 = 28,672 bytes, well under the 128 KiB request budget. The delivery is stopped
    only by the 10 MiB message limit (B4), about 80 times the planned 128 KiB. Geth's fetcher compares each delivered
    transaction with its announcement and drops a peer whose size differs by more than 8 bytes (F5).
11. reth records a bad-import strike for each delivery and bans the relaying peer for 12 hours once its reputation
    falls below the threshold; Erigon disconnects it on the first delivery and again after each reconnection. The
    Besu node loses all its reth and Erigon peers (GHSA-rw6m-h55m-hggm). `execution/eth.md` says that implementations
    "must not disconnect peers for sending invalid transactions", because a peer "might be operating under slightly
    different validation rules" (F8).
12. A wrong fork ID is often temporary: the peer may upgrade and "come back online with an updated version any time",
    so a short backoff keeps the door open. A wrong genesis never changes, so a ban saves repeated handshakes. Banning
    for a fork ID would exclude honest operators who upgrade late, often many at once around a fork; only backing off
    from a wrong genesis would let a node of another network retry every 3 minutes, about 20 rejected handshakes per
    hour.

## Terms introduced

- **`eth` protocol (Ethereum Wire Protocol)** - the devp2p capability through which execution clients exchange chain
  data and pending transactions; specified in `execution/eth.md`.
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
- **Security measure** - any rule, limit or penalty that protects a node speaking `eth` or RLPx against denial of
  service, resource exhaustion, useless or lying peers, or privacy leaks; Section 10.17 lists 79 of them.
- **Denial of service (DoS)** - making a node unable to serve honest peers, usually by making it spend bandwidth,
  memory, CPU or peer slots on the attacker.
- **Amplification** - the ratio between the size or cost of a response and the size of the request that caused it.
- **Decompression bomb** - a small compressed message whose declared uncompressed size is huge; defeated by checking
  the declared size before allocating.
- **Soft limit** - a response size at which the server stops adding items; a single item may exceed it (EIP-8159).
- **Hard limit** - a size above which a message is rejected and the sender disconnected, typically 10 MiB for `eth`.
- **Transaction fetcher** - the client component that decides which announced transactions to request, from which
  peer, when and how many at once.
- **Free rider** - a peer that downloads data, such as blob cells, from others without announcing or serving anything.
- **Token bucket** - a rate limiter that holds up to N tokens, refills at a fixed rate, and lets each message spend one.
- **Reputation (peer score)** - a number a client keeps per peer, raised by useful behaviour and lowered by
  violations, used to disconnect, ban or select peers.
- **Ban** - refusing connections from a peer (by node ID, sometimes by IP address) for a fixed time.
- **Kick** - Erigon's term for a disconnect it starts itself, sent with reason 0x00.
- **Eclipse attack** - surrounding a victim with attacker nodes so that everything it learns passes through the
  attacker.
- **First-spy estimator** - a guess of a transaction's origin: the neighbour that delivered it first (Chapter 24).

## Sources and further reading

**Specifications**

- `ethereum/network-specs`, `execution/eth.md` - https://github.com/ethereum/network-specs/blob/master/execution/eth.md
  - the authoritative wire formats of eth/72, the transaction and cell exchange rules, and the change log back to the
  PoC versions.
- `ethereum/network-specs`, `execution/snap.md` -
  https://github.com/ethereum/network-specs/blob/master/execution/snap.md - the satellite rationale and the snap/1 and
  snap/2 messages.
- `ethereum/network-specs`, `transport/rlpx.md`
  (https://github.com/ethereum/network-specs/blob/master/transport/rlpx.md) - the capability-sharing and message-ID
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
- EIP-8512, eth/74 dependency proof exchange (Draft, merged 2026-11-23 through
  https://github.com/ethereum/EIPs/pull/12551, which first carried it as EIP-8498; `sources/raw/eth-security/eips/eip-8512.md`)
  - the version that "extends `eth/73` as defined in EIP-8408".
- EIP-8437, eth/75 proof wrapper propagation (Draft, merged 2026-11-23; first proposed as eth/73 in
  https://github.com/ethereum/EIPs/pull/12423; `sources/raw/eth-security/eips/eip-8437.md`) - proof wrappers and the
  first numeric serving budget in an `eth` text; discussion at
  https://ethereum-magicians.org/t/eip-8437-eth-75-proof-wrapper-propagation/29934. The narrowing proposed in
  https://github.com/ethereum/EIPs/pull/12712 was open on 2026-11-27 and closed on 2026-11-30; pull request
  https://github.com/ethereum/EIPs/pull/12784 (2026-12-01, open) would make EIP-8437 aggregate-only.
- EIP-8518, eth/76 aggregated proof propagation (https://github.com/ethereum/EIPs/pull/12713, closed unmerged by its
  author on 2026-11-30) - one of the two eth/76 candidates on 2026-11-27.
- EIP-8479, post-quantum PeerDAS (Draft, https://github.com/ethereum/EIPs/pull/12604, head `25542ad`;
  `sources/raw/eth-security/eips/eip-8479-PR12604-25542ad.md`) - the other eth/76 candidate, and the only one since
  2026-11-30, with Merkle-authenticated `Cells`; first proposed as eth/73. The local copy is the older head; the pull
  request was read again at `3df20cb` on 23 December 2026.
- EIP-7542, EIP-7639 and EIP-7801 (`sources/_clones/EIPs/EIPS/`) - the alternatives to eth/69's history range.
- EIP-706 (Snappy and the 16 MiB limit) - https://eips.ethereum.org/EIPS/eip-706 - the rule behind measure B1.

**Security measures (Section 10.17)**

- Research notes `sources/notes/eth-protocol-security.md` (2026-11-27) - 78 of the 79 measures (all but A10) with file
  and line for each client, the timeline of incidents, and the list of points not verified; raw excerpts in
  `sources/raw/eth-security/`.
- `caps/eth.md`, `rlpx.md` and `caps/snap.md` (the paths of that time) at devp2p commit
  `277ceb399c15df86efb17d51eb58200c26879784` (2026-11-20; copies in `sources/raw/eth-security/spec/`) - every normative
  sentence quoted in the measures.
- devp2p issue #311 (EIP-2976 against `execution/eth.md` on invalid payloads) -
  https://github.com/ethereum/network-specs/issues/311; issue #221 (inconsistent disconnect reasons); PR #280
  (disconnect peers that keep sending block messages) and PR #292 (per-transaction gas limit in block validity).
- devp2p pull requests for eth/74, eth/75 and eth/76, opened 2026-11-26 -
  https://github.com/ethereum/network-specs/pull/322, https://github.com/ethereum/network-specs/pull/323,
  https://github.com/ethereum/network-specs/pull/324.
- go-ethereum - https://github.com/ethereum/go-ethereum - commit `6fe8b63d41be9218808adb9b25d6b21c55b37b54`
  (2026-11-27); read `eth/protocols/eth/`, `eth/fetcher/tx_fetcher.go`, `p2p/tracker/tracker.go`, `p2p/server.go`.
- Nethermind - https://github.com/NethermindEth/nethermind - commit `9f7193e51602998742c2dae5bdea6dfc464cfd1e`
  (2026-11-27); read `TxFloodController.cs`, `MessageDictionary.cs`, `ProtocolValidator.cs`, `Eth68ProtocolHandler.cs`.
- reth - https://github.com/paradigmxyz/reth - commit `856ba66e1478c880436355f80102a4c99a310180` (2026-11-26); read
  `crates/net/network/src/session/active.rs`, `crates/net/network-types/src/peers/`, `crates/net/network/src/transactions/`.
- Erigon - https://github.com/erigontech/erigon - commit `bb867db342292c231e43a2af319824eb348683a2` (2026-11-27);
  read `p2p/sentry/sentry_grpc_server.go` and `txnprovider/txpool/fetch.go`.
- Besu - https://github.com/besu-eth/besu - commit `b26bf7ff4a1e9158c89b7c2c511485095c2bc406` (2026-11-27); read
  `EthProtocolManager.java`, `PeerReputation.java`, `EthServer.java`, `EthProtocolConfiguration.java`.
- go-ethereum security advisories (local copy `sources/raw/eth-security/geth-security-advisories.md`) -
  GHSA-4xc9-8hmq-j652 (CVE-2024-32972, `GetBlockHeaders` overflow), GHSA-ppjg-v974-84cm (CVE-2023-40591, ping flood),
  GHSA-q26p-9cq4-7fc2 (CVE-2025-24883, invalid curve point), GHSA-m6j8-rg6r-7mv8 (CVE-2026-26315, ECIES key bits),
  GHSA-59hh-656j-3p7v (CVE-2021-41173, `snap/1` crash), and the undisclosed 2026 advisories.
- Besu security advisories (local copy `sources/raw/eth-security/besu-security-advisories.md`) - GHSA-rw6m-h55m-hggm
  (no 128 KiB cap, disconnect cascade), GHSA-6r9q-wjp4-34gh (pre-`Status` connections), GHSA-j2j5-x2rr-cv75
  (`NewBlockHashes` fan-out), GHSA-pcv4-pxhv-99m7 (`snap` threads), GHSA-mp5j-q856-vvx7 (receipt bytes outside the
  root check), GHSA-hmg2-5mmq-gv7c (`gas = 2^63`).
- Marcus, Heilman, Goldberg 2018 (ePrint 2018/236) and Henningsen et al. 2019 (arXiv 1908.10141), via
  `sources/notes/el-networking.md` - the eclipse attacks behind the inbound cap and the 30 s throttle (K1, K2).

**Discussions**

- EIP-8070 discussion thread - https://ethereum-magicians.org/t/eip-8070-sparse-blobpool/26023 - includes the
  2026-11-05 report on the `GetCells` request-ID layout split.
- Eth R&D Discord, `#el-networking` and `#block-access-lists` (archive in `sources/discord/archive/`), summarised in
  `sources/notes/discord-el-networking-blobs-slots.md` - the eth/69 to eth/73 debates quoted in this chapter.

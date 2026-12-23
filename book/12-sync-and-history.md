# Chapter 12. Synchronisation and history: full, fast, snap, expiry, Portal

> **In one paragraph.** A new execution client starts with an empty disk. Before it can check a single new block, it
> must hold the current state of Ethereum and know which chain is the right one. This chapter follows the answers to
> that problem in the order in which they were tried: execute everything from genesis (full sync), trust a recent state
> and download it node by node (fast sync), download it in proven ranges and repair it (snap sync), and repair it with
> block access lists instead (snap/2). Then it shows what the Merge changed, and asks who still stores old blocks once
> nodes may delete them: era files, the `etha` proposal and the Portal network. Chapter 13 then looks at the seam to
> the consensus client.

**You need:** Chapter 2 (hashes and Merkle proofs), Chapter 3 (RLP), Chapter 4 (Kademlia, for the Portal network),
Chapter 8 (discv5 and `TALKREQ`), Chapter 10 (the `eth` and `snap` messages, eth/69 history ranges, eth/71 block access
lists). **You will meet again:** Chapter 13 (the Engine API that drives sync), Chapter 16 (block access lists and
payload size), Chapter 22 (consensus-layer sync, checkpoint sync, weak subjectivity, optimistic sync on the consensus
side), Chapter 39 (post-quantum transactions and the growth of history).

## 12.1 A node that knows nothing

The home node in Lisbon has a new 4 TB disk, a fresh install of an execution client, and a 100 Mbit/s line. It knows
the genesis block, because the genesis block is written into the client. It knows a few bootnodes. It knows nothing
else. Its owner wants it to verify new blocks as soon as possible, and to trust nobody more than necessary.

To verify a new block, the node needs three kinds of data:

- **The header chain.** Every block header contains the hash of its parent. A chain of headers that links back to a
  block the node already trusts proves that every header in it belongs to that chain.
- **The state.** The **state** is the set of all accounts (balance, nonce, code, storage) after a given block. Its
  root hash, the **state root**, is a field of every header. The state is stored in a **Merkle Patricia trie**: a
  16-way tree in which every node is identified by the Keccak-256 hash of its content, and the root hash commits to
  every leaf (Chapter 2 explains Merkle trees). Executing a new block needs the state of its parent.
- **The history.** Block bodies (transactions, withdrawals) and receipts (the logs and results of each transaction).
  A node does not need old bodies and receipts to verify the next block. It needs them only to re-execute the past, to
  answer questions about the past, or to serve other nodes.

Table 12.1 - What a new node needs, and how it can check what peers send

| Data | Needed to verify the next block? | Checked against | Size (date) |
|---|---|---|---|
| Headers | yes (the chain, the latest state root) | parent hash links up to a trusted block | about 500 bytes per header (Section 12.2) |
| State | yes | the state root in a trusted header | 198.65 GiB of flat state (September 2022) |
| Bodies and receipts | no | transaction root and receipts root in each header | 913.767 GB from genesis, 448.747 GB after the Merge (May 2025) |

The state size comes from a 2022 sync measurement by a Geth developer; the history size from the full export of
execution-layer history in the `e2hs` format in May 2025 (both in `sources/notes/discord-discovery-sync.md`).

Every piece of data in the table can be checked by a hash, once the node has one header it trusts. So the problem has
two parts, and this chapter is organised around them:

1. **Trust.** Which header does the node trust, and why? Each sync method below gives a different answer.
2. **Time.** How long does it take to obtain a state that matches that header, while the chain keeps moving?

A sync method is a pair of answers. The rest of the chapter shows four such pairs, each the repair of the one before.

## 12.2 The naive answer: execute everything

The simplest answer to the trust question is: trust only the genesis block. Download every header, every body, and
execute every transaction from block 0 to the head. Each block's result must match the state root in its header. This
is **full sync**. It needs no trust beyond the genesis block and the client's code, and it builds the state as a side
effect.

On the wire, full sync uses only `eth` (Chapter 10). The node fetches headers with `GetBlockHeaders` and bodies with
`GetBlockBodies`, from many peers in parallel. Geth asks for 512 headers per request. Its developers explained in 2023
that concurrent download needs fixed chunks that are pieced together afterwards, and that they aim at network packets of
256-512 KB: "500 headers == 256KB". This is an implementation convention, not a rule of the specification.

### 12.2.1 The arithmetic

The Geth v1.10.0 announcement (March 2021) gave the numbers for mainnet at that time: "over 1.03 billion
transactions, growing at a rate of 1.25 million / day", and "8-10 days to process all those transactions on a fairly
powerful machine". So the machine executed about

```text
1,030,000,000 tx / (9 days × 86,400 s/day) ≈ 1,325 transactions per second
```

and the job grew by 1.25 million transactions every day.

What does that mean in November 2026? We do not have a measured transaction count for today in the sources, so here is
a rough estimate. From 2021-03-03 to 2026-11-19 is 2,087 days. At the 2021 rate of 1.25 million per day that adds
about 2,087 × 1,250,000 ≈ 2.6 billion transactions, so the chain holds at least about 3.6 billion. At the 2021 speed of
1,325 per second:

```text
3,640,000,000 tx / 1,325 tx/s ≈ 2,750,000 s ≈ 32 days
```

Machines and clients are faster than in 2021, and blocks are fuller, so treat this as an order of magnitude, not a
measurement. The consensus specifications state the same order: "executing blocks from genesis takes several weeks on
commodity hardware" (`bellatrix/optimistic-sync.md`). An archive node, which also keeps every historical state, took
about 30 days to sync in 2021 according to developers in the Eth R&D Discord.

Is the download the problem? Not really. All history in May 2025 was 913.767 GB. At the Lisbon node's 100 Mbit/s:

```text
913.767 GB × 8 bit/byte / 100 Mbit/s ≈ 73,100 s ≈ 20 hours
```

So full sync is bound by execution and disk writes, not by the network. Executing a transaction means reading and
writing state, and every state write changes trie nodes along a path of about seven levels.

### 12.2.2 Why it fails

Full sync has two problems, and only the second one is fatal.

- **The cost grows without limit.** Every day adds work to every future sync. A method whose cost is "the whole
  history of the chain" gets worse every day the chain succeeds.
- **The data is going away.** Since 2025, nodes may delete old bodies and receipts, and many do (Section 12.7). A full
  sync from genesis now needs the old history from a source outside the peer-to-peer network. EIP-4444 says it
  directly: "Clients will not be able to full sync using devp2p since historical data will no longer be served."

Full sync is still available. Geth's documentation describes `--syncmode full` as executing "every block starting from
the genesis block", and it remains the only way to build a full archive node. But it is no longer the normal way to join
the network. The normal way starts from a recent state. That needs a different answer to the trust question.

## 12.3 First repair: fast sync (2016-2021)

### 12.3.1 The idea: trust a recent state root

Under proof-of-work, a header carries its own evidence: the proof-of-work seal. A node can download the whole header
chain, check every seal, and so find the heaviest chain without executing anything. Headers are cheap. Then it can pick
a recent header and trust its state root, because a false state root inside a block with many valid seals on top would
cost an attacker a large amount of mining work.

Geth's **fast sync** (introduced with eth/63 in 2016) built on this. In the words of the Geth v1.10.0 announcement, it
"assumed that a block with 64 valid PoWs on top would be prohibitively expensive for someone to construct, as such it's
ok to download the state associated with HEAD-64". The block whose state the node downloads is the **pivot block**.
After the state of the pivot is complete, the node downloads the remaining bodies and receipts, checks them against
their headers, and executes the last 64 blocks normally. From then on it behaves like a full node.

The state was downloaded with two `eth` messages that no longer exist: `GetNodeData` asked for trie nodes by their
hash, and `NodeData` returned them (Chapter 10 shows their format and their removal in eth/67). The syncing node starts
with the state root from the pivot header. It asks for the root node. The root node contains the hashes of its 16
children, so the node asks for those. Their content gives the next level of hashes, and so on down to the leaves. Every
answer is checked by hashing it: a peer cannot send a false node, because its hash would not match the request.

> **Design decision: trust a recent state root instead of executing from genesis**
>
> - **The question.** Must every new node re-execute the whole chain, or may it accept a recent state that it cannot
>   check by execution? Decided by Geth with fast sync (2016); the other major clients followed with their own variants.
> - **The options.** (a) Full sync only. (b) Trust a state root buried under enough proof-of-work (fast sync), or
>   later, under enough proof-of-stake signatures. (c) Trust a state snapshot published by someone (Parity's warp sync
>   used static snapshots, see Section 12.3.3).
> - **The choice and the reason.** (b). The state root in a header is committed to by the same mining work that
>   secures the chain, so accepting it adds little trust beyond what a node already gives the heaviest chain, while it
>   removes all of the execution work. The 2021 announcement summarised the effect: fast sync "replaced the need of CPU
>   & disk IO with a need for network bandwidth and latency".
> - **If we had chosen differently.** With (a) only, a new node in 2021 needed 8-10 days, and by our estimate about a
>   month today; few people would run a node, and every client upgrade that requires a resync would take a node offline
>   for weeks. With (c), the data comes from one publisher and cannot be checked piece by piece (Section 12.3.3). The
>   honest cost of (b): the new node never checks the history before the pivot. If an invalid state transition had ever
>   been accepted by the chain, a fast-synced node would inherit it silently.
> - **Status.** The principle is used by every sync mode except full sync, on mainnet since 2016. The trust anchor
>   changed at the Merge from proof-of-work to the consensus client (Section 12.6).

### 12.3.2 Where fast sync failed

Fast sync worked well for years. Then the state grew. By early 2021, mainnet's state trie had about 675 million nodes,
and fast sync took "about 8-10 hours to download on a fairly well connected machine". The Geth v1.10.0 announcement
explained why with arithmetic that is worth redoing, because every number in it comes from one property of the trie:
**nodes are addressed by hash**.

**Latency.** The syncing node learns the hashes of one level only from the nodes of the level above. It cannot ask for
a node it has not yet learned about. The post assumed batches of 384 nodes per request:

```text
675,000,000 nodes / 384 nodes per request ≈ 1,758,000 round trips
1,758,000 × 50 ms / 10 peers in parallel ≈ 8,790 s ≈ 2.4 hours
```

The post writes "over 150 minutes", a little more than its own numbers give (1.75 million × 50 ms / 10 ≈ 146
minutes). It calls 50 ms to 10 serving peers "overly generous".

**Serving disk reads.** A trie node keyed by its hash lands at a random place in the database, so each requested node
is one random read. LevelDB, Geth's database in 2021, keeps data in 7 levels, "so a random read will generally touch
as many files". One request of 384 nodes is 384 × 7 = 2,688 disk reads. At 100,000 reads per second, the speed of the
fastest SATA SSDs at the time, that is 27 ms per request (the post writes 37 ms). Over 1.76 million requests and 10
peers, this adds 79 to 108 minutes, depending on which of the two per-request figures we use (the post: 108 minutes).

**Upload bandwidth.** Each node must be named by its 32-byte hash in a request:

```text
675,000,000 × 32 bytes ≈ 21.6 GB of hashes uploaded
21.6 GB × 8 / 51 Mbit/s (the post's average upload) ≈ 3,390 s ≈ 56 min
```

**Download bandwidth.** The answers are "a bit more than twice as large", which at a 97 Mbit/s download added 63
minutes in the post.

The post's total is 150 + 108 + 56 + 63 = 377 minutes, "a whopping 6.3 hours doing nothing, just waiting for data", and
that only "if your peers don't serve anyone else but you". On the serving side, the cost was worse: the snap
specification's benchmark measured 15.68 TB of disk reads on the serving peers for one fast sync of mainnet at block
11,177,000 (Table 12.2 below).

**The moving target.** There is a second failure, and it is the one that shaped every later design. A serving node does
not keep every old state. It keeps the trie nodes of recent states and prunes nodes that recent states no longer
reference; Geth keeps the most recent 128 block states. The pivot state is therefore available only for a limited time.
If the download takes longer, the trie nodes of the pivot's root start to disappear from the network, and the syncing
node must move its pivot to a newer block. The old work is not lost: most trie nodes are shared between nearby states,
so the node keeps what it has and fetches only the nodes that differ. But moving costs time, and it happens more often
near the end. A Geth developer explained in 2021: "In geth, we have to 'bump the pivot' every 15 minutes or so, as we
close in on the chain head. When you're still fetching leaves, it's not that much of a problem, but once you start
closing in on the upper levels ... the higher-up-nodes get unreferenced more often". Another client developer described the
same risk in 2020: if you do not download fast enough "you have to move to a more recent block and try again - that's
faster as most nodes are unchanged but it can blow out sync times a fair bit".

So fast sync had three costs that grew with the state: round trips, random reads on the server, and repeated work when
the pivot moved. There was a fourth, political cost. Serving `GetNodeData` requires a database table from trie-node
hash to trie node. A Geth developer said in 2020 that "that single request alone locks in the database format" of
every client. Clients that wanted to store the state by path or in flat tables could not serve it. That is why eth/67
removed the message (Chapter 10, Section 10.7).

### 12.3.3 Four alternatives that lost

Before snap sync, client teams tried or proposed other repairs. Their failures explain the shape of snap sync.

- **Warp sync** (Parity). Serving nodes produced a static snapshot of the whole state every 30,000 blocks, in their own
  chunk format. A syncing node downloaded the chunks. The Geth announcement lists two problems: regenerating the
  snapshot every 30,000 blocks ("every 5 days or so") can take longer than that on mainnet, and the chunks "cannot be
  individually proven", so a syncing node had to download the entire 20+ GB set before it could check anything. A Geth
  developer summarised in 2022: "It was impossible to verify until the whole thing was downloaded, and also the
  server-part had to pause the world to generate the dump, and it took longer than the dump-lifetime to actually
  generate it."
- **`GetNodeData(hash, count)`** (Nethermind, 2020): ask for a node and the next `count` nodes below it in one request.
  It cuts round trips, but a Geth developer answered that it only moves "the slider a bit towards the 'server does all
  the work' side, but it doesn't really lower the amount of total 'work' ... since the 'server' is the scarce resource,
  I'm not sure that it's a good change."
- **Merry-Go-Round sync** (Piper Merriam, ethresear.ch, March 2020): enumerate the whole state in a fixed order and
  gossip it among all syncing nodes, BitTorrent-style, so that a node is synced after it has "ridden" one full
  rotation. Nobody found a way to cut the state into evenly sized pieces without coordination. Alexey Akhunov noted
  that the density of keys "is not very uniform"; a Nethermind developer feared "endless adjusting on who syncs what".
- **Beam sync** (Trinity): start executing blocks at once and fetch every missing trie node on demand, while the state
  fills in the background. It gave a start within minutes, but a block executed in beam mode stalled on every missing
  node. After 22 hours of beam sync, the median block still needed more than 300 new trie nodes, about 30 s per block at
  100 ms round-trip time (`sources/notes/el-networking.md`). Its `wit/0` capability served the hashes of the trie nodes
  a block reads, which cannot be checked before execution. Trinity was discontinued.

The lesson the Geth team drew was precise. Data must be **served by sequential reads** (unlike fast sync), **provable
in small pieces** (unlike warp sync), and **available for any recent state, not a fixed one** (unlike warp sync's static
snapshots). Snap sync was designed against these three requirements.

## 12.4 Second repair: snap sync (2020-2026)

### 12.4.1 The server's side: a flat snapshot

The first requirement, sequential reads, is a storage problem before it is a network problem. A trie keyed by hash
scatters the leaves. Geth's answer was the **dynamic snapshot** (Geth PR #20152, shipped in v1.10.0, March 2021): a
second, flat copy of the state, in which each account and each storage slot is stored under its hash in key order,
with 128 in-memory diff layers on top for the most recent blocks. "Ask about Geth: Snapshot acceleration" (Péter
Szilágyi, July 2020) and the v1.10.0 announcement give the effect:

- reading an account goes from O(log N) to O(1), "about 8 database lookups per account read" saved at 140 million
  accounts;
- iterating all accounts takes 7 minutes instead of 9 hours 30 minutes for the trie;
- the price is "about 20-25GB" of extra disk on mainnet and a one-time generation of the snapshot that can take "a day
  to a week" on a busy node.

With a flat snapshot, "give me all accounts with hashes between A and B" is one sequential scan. The snapshot also keeps
the last 128 states available at once, which is exactly what a moving pivot needs. In the old snap/1 text this is the
argument against warp sync: "syncing nodes can always get the latest data".

### 12.4.2 The wire: ranges with proofs

The `snap` protocol (snap/1, specified November 2020) is a satellite of `eth`: it runs on the same RLPx connection,
has no handshake of its own, and relies on the `eth` `Status` for chain checks (Chapter 10, Section 10.14 gives the
message table). For the state download it has three request pairs: `GetAccountRange`/`AccountRange`,
`GetStorageRanges`/`StorageRanges` and `GetByteCodes`/`ByteCodes`.

The key request is `GetAccountRange`. It names a state root, a starting hash, a limit hash and a soft byte limit. The
answer is a list of consecutive accounts from the flat snapshot, plus a **range proof**: the trie nodes that prove the
first and the last returned account against the root. Here is one exchange between the Lisbon node and the Frankfurt
node:

```mermaid
sequenceDiagram
    participant L as Lisbon (syncing)
    participant F as Frankfurt (serving)
    L->>F: GetAccountRange(root R0, start 0x0000..,<br/>limit 0x0fff.., 512 KiB)
    Note over F: one sequential scan<br/>of the flat snapshot
    F-->>L: AccountRange(about 512 KiB of accounts,<br/>proof for left edge and last account)
    Note over L: check: rebuild the partial<br/>trie from the accounts
    Note over L: join it with the edge<br/>proofs, compare with R0
    L->>F: GetAccountRange(R0, start = last hash + 1, ...)
```

The solid arrows are the requests, the dashed arrow is the answer. The next request starts right after the last
account of the answer.

Why does the proof cover the edges? Because the danger in a range answer is not a false account (the trie would not
match), but a missing one: a peer could leave out accounts in the middle and claim that the range is complete. The proof
of the left edge (even when no account sits exactly at the start hash) and of the last returned account fixes both ends
of the range in the trie. Every account between them is then determined by the root. The specification says the
proofs defeat "gapped replies". A developer explained in 2023 why the last account may even lie beyond the limit hash:
"we already dug it up from db, and you want it, so better to deliver it than throw away, only to serve some useless
exclusion proof on the right-hand side".

Three further rules make the protocol efficient:

- **Answers are limited by bytes, not counts.** A response stops at the requested byte limit, so traffic is
  predictable whatever the shape of the data.
- **Accounts are sent in "slim" form.** The empty code hash and the empty storage root are replaced by an empty string,
  which saves 32 + 32 bytes for every plain account.
- **Many peers work on different ranges.** The account key space is split into ranges, and each peer serves a
  different one. Large contracts have their storage split the same way with `GetStorageRanges`. Bytecodes are fetched
  by hash, checked against the code hash in the account.

The syncing node does not download intermediate trie nodes at all. It rebuilds them locally from the leaves, so the
upload is tiny (one request per 512 KiB, not one hash per node) and the download is about half of fast sync's.

### 12.4.3 The moving pivot and healing

Snap sync still has a pivot (about HEAD-64), and the pivot still moves: serving nodes keep only the last 128 states.
Snap sync's trick is not to restart when that happens. In the words of the specification: "The download starts at
state root `R₀` of the initial pivot block ... As the pivot block advances, the current root is updated to `R₁`, ...
`Rₙ`. ... The state iteration does not restart when the pivot moves, i.e. it always advances the key until the end of
state is reached."

The result is a patchwork. Each range is correct for the root it was downloaded against, but the ranges come from
different roots:

```mermaid
flowchart TD
    subgraph space["account key space, from 0x00.. to 0xff..; the pivot moved 3 times"]
        direction LR
        r0["downloaded<br/>against R0"] ~~~ r1["downloaded<br/>against R1"]
        r1 ~~~ r2["downloaded<br/>against R2"] ~~~ r3["downloaded<br/>against R3"]
    end
    flat["after the download:<br/>a flat state that<br/>matches no single root"]
    heal["healing: walk the trie<br/>of R3 from the root,<br/>fetch only nodes<br/>that differ"]
    space --> flat --> heal
```

The four boxes in the frame are consecutive ranges of the key space, from 0x00.. on the left to 0xff.. on the
right. The arrows below show what the download leaves behind and how snap/1 repairs it.

The patchwork must be repaired. Snap/1 did this with **healing**: a fast-sync-style walk of the trie of the latest root,
which fetches only those trie nodes that are missing or different locally, with `GetTrieNodes`. Unlike `GetNodeData`,
`GetTrieNodes` addresses nodes by their **path** in the trie, not by their hash, so path-based databases can serve it. A
Geth developer explained in 2022: "Only smallish parts of the trie are invalidated by moving the pivot so you start
healing the trie by only fetching these trie nodes with gettrienodes." Healing iterates until no differences remain.

### 12.4.4 The numbers

The snap/1 specification includes a benchmark: syncing mainnet state at block about 11,177,000 (late 2020) against
three serving peers. The state then held 107,598,788 accounts (19.70 GiB), 319,654 bytecodes (1.48 GiB), 365,787,020
storage slots (49.88 GiB) and 617,045,138 trie nodes.

Table 12.2 - Fast sync versus snap sync at block about 11,177,000 (snap/1 specification)

| | Time | Upload | Download | Packets | Serving disk reads |
|---|---|---|---|---|---|
| fast sync (`eth`) | 10 h 50 min | 20.38 GB | 43.8 GB | 1,607 million | 15.68 TB |
| snap sync | 2 h 6 min | 0.15 GB | 20.44 GB | 0.099 million | 0.096 TB |
| change | -80.6 % | -99.26 % | -53.33 % | -99.993 % | -99.39 % |

Healing after the snap download added 541,260 trie nodes (160.44 MiB) and 34 bytecodes. So at that time healing was
small: 160 MiB against 20 GB of range data.

Two quick checks show where the time went. The snap download moved 20.44 GB in 2 h 6 min (7,560 s), which is about
2.7 MB/s or 22 Mbit/s: the network was not saturated. The packet count fell by a factor of 1,607 / 0.099 ≈ 16,000,
which is the latency problem of Section 12.3.2 disappearing.

The state kept growing. In September 2022 a Geth developer measured a mainnet snap sync on a rented server: 198.65 GiB
of state (184.2 million accounts, 765.6 million storage slots, 658,000 bytecodes), about 8 h 13 min for the range
download, about 2 h 44 min of healing, then about 3 h 27 min to generate the local snapshot. That is about 11 hours
until the node followed the head, and about 14.5 hours until it could serve snap to others.

> **Example.** How long would the Lisbon node need for the 2022 range download if only its line mattered? 198.65 GiB is
> about 213.3 GB; 213.3 GB × 8 / 100 Mbit/s ≈ 17,100 s ≈ 4.7 hours. The measured 8 h 13 min on a server shows that
> local work (writing leaves, building trie nodes, disk) and peer speed cost as much as the transfer itself.

### 12.4.5 Where snap/1 breaks: healing

Healing has the same structure as fast sync, on a smaller scale. It inherits fast sync's weaknesses. The 2026 post
proposing snap/2 (Toni Wahrstätter, ethresear.ch 24333) lists them:

1. **Iterative discovery.** "Syncing nodes don't know what changed until they look." Each round of `GetTrieNodes`
   reveals the next set of differences.
2. **Small payloads.** A trie node is 100-500 bytes; even batched, a round trip carries little data.
3. **A moving target.** "About 1,000 trie nodes are deleted and 2,000 added per block" (Geth FAQ, as cited by the post).
4. **Random reads on the server**, unlike the sequential reads of range requests.
5. **Unknown progress.** Geth's documentation: "It is not possible to monitor the progress of the state heal because
   the extent of the errors cannot be known until the current state has already been regenerated."

The third point decides whether healing ends at all. Geth's documentation states the condition: "The healing has to
outpace the growth of the blockchain, otherwise the node will never catch up to the current state." Consider a node on
a slow disk. Geth issue #23191 reports a node stuck healing for more than two weeks, with throughput down to about 2
trie nodes per second. The chain produces about 2,000 new trie nodes per 12-second block:

```text
chain:   2,000 new nodes / 12 s ≈ 167 nodes per second
healer:  about 2 nodes per second
```

The healer falls behind by a factor of about 80, so it never finishes. A Geth developer summarised the situation in
2022: "Best case a few hours. Worst case never finishes". Two other Geth issues report 4 and 6 days. Each gas limit
increase makes it worse, because more gas per block means more changed trie nodes per block.

> **Design decision: snap sync instead of fast sync**
>
> - **The question.** How should a node download a recent state, once node-by-node download had become latency-bound
>   and tied to hash-keyed storage? Prototype in Geth in October 2017, shelved; snap/1 specified in November 2020;
>   default in Geth from 2021; `GetNodeData` removed from `eth` in eth/67 (2022).
> - **The options.** (a) Keep fast sync over `GetNodeData`. (b) `GetNodeData(hash, count)`. (c) Warp-style static
>   snapshots. (d) Merry-Go-Round swarm sync. (e) Beam sync. (f) Ranges of leaves from a dynamic flat snapshot, with
>   edge proofs, plus healing (snap).
> - **The choice and the reason.** (f). It removes the three bottlenecks at once: few round trips, sequential reads on
>   the server, and almost no upload. Unlike (c), every response is provable on arrival against a recent root, and the
>   data is always fresh. Against (b): the server does the same work. Against (d): the state cannot be split evenly
>   without coordination. The snap/1 benchmark (Table 12.2) and the Geth team's arguments (2020-2021) carried the
>   decision.
> - **If we had chosen differently.** With (a), sync time would grow with the number of trie nodes; already in 2020 one
>   sync cost 15.68 TB of serving reads, so a few hundred syncing nodes would keep the serving disks of the network busy
>   with random reads. With (c), a node would download 20+ GB, and today hundreds of GB, before it could detect a bad
>   chunk. The honest costs of (f): every serving client needs a flat snapshot (for about three years only Geth served
>   snap; Nethermind passed the snap tests in March 2024 and served it on mainnet from April 2024, Besu shipped a server
>   behind a flag in 2024), and healing remained unbounded.
> - **Status.** snap/1 on mainnet since 2021 ("SNAP has been fully deployed", a Trinity developer wrote in May 2021).
>   Being replaced by snap/2 (Section 12.5).

The first honest cost touches the client-diversity constraint of Chapter 1. A protocol that only one client can serve
puts a minority client's users at the mercy of the majority client's peers. A Geth developer said this in plain words
in 2020, about who may drop `GetNodeData`: "a minority client can get away with a lot of things a majority cannot".

## 12.5 Third repair: snap/2 replaces healing with block access lists

### 12.5.1 What healing really needs

Look again at the patchwork of Section 12.4.3. Healing walks the trie to find out *which* state entries changed between
`R₀` and `Rₙ`. But the chain already knows which entries changed: each block changed them. If the syncing node had, for
every block since the first pivot, the list of accounts and slots that the block wrote, with their new values, it could
fix the patchwork without searching.

Since the Amsterdam half of the Glamsterdam fork, blocks carry exactly that. A **block-level access list (BAL)**, EIP-7928,
lists every account and storage slot that the block's execution touched, with the values after each change. The header
commits to it in the field `block_access_list_hash = keccak256(rlp(block_access_list))`, and peers exchange BALs with eth/71
(Chapter 10, Section 10.11). Chapter 16 discusses what BALs do to block size and execution. Here we need only one
property: the state diff of a block is a subset of its BAL, and the BAL can be checked against the header with one hash.

### 12.5.2 The algorithm

snap/2 (EIP-8189, Toni Wahrstätter and Gary Rong, created 2026-03-06) removes `GetTrieNodes`/`TrieNodes` and adds
`GetBlockAccessLists`/`BlockAccessLists` to the `snap` protocol. The range messages stay unchanged. The specification
(`execution/snap.md` in `ethereum/network-specs`, the new name of the `ethereum/devp2p` repository; snap/2 merged on
2026-07-01) describes the loop:

1. Select a pivot `P` (typically `HEAD-64`).
2. Bulk-download flat state at `P` via `GetAccountRange`, `GetStorageRanges`, `GetByteCodes`.
3. As the chain advances from `P` to `P+K`, fetch BALs for `P+1..P+K` via `GetBlockAccessLists`, verify each against
   the `block_access_list_hash` of its header, and apply the resulting state diff to the partial flat state. `P+K` is
   then the target for any remaining range requests.
4. Repeat step 3 if the pivot advances again during catch-up.
5. Once the flat state is consistent with the latest pivot, reconstruct all tries locally and verify the resulting root
   against the last header.

```mermaid
flowchart TD
    subgraph chain["blocks (the chain moves on)"]
        direction LR
        P["P"] --> P1["P+1"] --> P2["P+2"] --> Pd["..."] --> PK["P+K"]
    end
    subgraph bals["BALs"]
        direction LR
        B1["bal(P+1)"] ~~~ B2["bal(P+2)"] ~~~ Bd["..."] ~~~ BK["bal(P+K)"]
    end
    R["ranges: accounts and<br/>slots downloaded,<br/>roots R0..Rk"]
    F["<b>flat state</b><br/>each written entry<br/>gets its post-value"]
    E["<b>end</b><br/>build the tries once,<br/>compare the root<br/>with header P+K"]
    chain --> bals
    chain ~~~ R
    R --> F
    bals --> F
    F --> E
```

The box on the left is the state that the range requests download while the chain moves on, against the roots R0
to Rk. Each new block from P+1 to P+K brings its BAL. The node overwrites each entry that a BAL writes with its
post-value, block by block, in order. At the end it builds the tries once from the flat state and compares the
root with header P+K.

Why does applying the BALs repair the patchwork? An entry downloaded against `R₀` may have changed in block `P+3`. The
BAL of `P+3` contains its new value, so applying it overwrites the stale value. An entry that no block changed is
correct whatever root it was downloaded against. After all BALs up to `P+K` are applied, every entry has its value at
`P+K`.

A Geth developer put the inversion in one sentence: "In v1, we synchronize the trie and derive the leaves (flat
states), in v2, we synchronize the leaves (flat state) and rebuild the trie." The ethresear.ch post adds that, since
the BAL hashes are checked against canonical headers, a client "could even skip the final state root comparison step";
the specification keeps the check.

### 12.5.3 The numbers

The work of the catch-up phase is known before it starts: one BAL per block since the pivot. The post on ethresear.ch
estimated the size from 1,000 mainnet blocks at a 60 million gas limit: about 72.4 KiB per BAL on average (EIP-7928
now reports about 92.1 KiB compressed at 60 million gas). For a pivot at HEAD-64:

```text
64 blocks × 72.4 KiB ≈ 4,634 KiB ≈ 4.5 MiB
4.5 MiB / 2 MiB (recommended soft limit per response) → 3 responses
with 92.1 KiB per BAL: 64 × 92.1 ≈ 5,894 KiB ≈ 5.8 MiB → still 3 responses
```

Now the case that broke snap/1: the range download takes long and the chain has moved 200 blocks past the first pivot.

```text
200 blocks × 72.4 KiB ≈ 14,480 KiB ≈ 14.1 MiB → 8 responses of 2 MiB
200 blocks × 92.1 KiB ≈ 18,420 KiB ≈ 18.0 MiB → 9 responses
at 100 Mbit/s: 18.0 MiB × 8.39 Mbit/MiB ≈ 151 Mbit → about 1.5 s of transfer
```

The ethresear.ch post uses the same 200-block case as its concrete example, but gives "~4–5 MiB" for it. That is its
figure for 64 blocks; with its own 72.4 KiB per BAL, 200 blocks are about 14 MiB, as computed above. The conclusion
(a handful of responses, seconds of transfer) holds either way.

Compare this with healing at 2 trie nodes per second on a slow disk. The BAL catch-up needs a handful of round trips
and a few seconds of transfer, and its size grows linearly with the number of blocks, never with the size of the state.
Applying a BAL is local computation. The serving side reads one BAL per block instead of one trie node per changed node.

Table 12.3 - Healing in snap/1 and snap/2 (after ethresear.ch 24333)

| Property | snap/1 (trie healing) | snap/2 (BAL application) |
|---|---|---|
| What to fetch | discovered round by round | known in advance: blocks `P+1..P+K` |
| Unit of transfer | trie node, 100-500 bytes | BAL, about 70-92 KiB |
| Verification | rebuild the trie, compare roots | `keccak256(rlp(bal)) == header.block_access_list_hash` |
| Serving cost | random reads, one per node | one lookup per block |
| Converges? | only if healing outpaces the chain | yes, the work per block is bounded |

### 12.5.4 Reorgs past the pivot, and a new duty for servers

One case needs care. The pivot is 64 blocks behind the head, so it is almost always final in practice, but not by rule.
Suppose the chain reorganises to a fork that branches off below the pivot. Then the downloaded flat state may contain
values written by blocks that are no longer canonical. snap/1 handled this by healing against the new root. snap/2 has
no healing, so the specification defines a recovery. Let `W` be the common ancestor of the old and new chain:

1. Fetch the BALs of the orphaned blocks `W+1..P`. Requests are keyed by block hash, so orphaned BALs can be requested
   like canonical ones, "provided peers have retained them".
2. Compute the entries changed on the orphaned fork but not on the new canonical fork.
3. Re-fetch those entries with range requests against a fresh pivot `P'` on the new chain.
4. Apply the BALs of the new chain for `W+1..P'`.

If no peer kept the orphaned BALs, the node "must discard partial state and restart synchronization". With the pivot
at HEAD-64, that requires a reorg deeper than 64 blocks, which "has not occurred on mainnet and is further bounded by
PoS finality". The price of this recovery is a new duty for every snap server: it "must retain BALs for both canonical
and non-canonical blocks within the retention window defined in [EIP-7928] (at least the weak subjectivity period)".
The **weak subjectivity period** is the time for which a finalised checkpoint stays safe to start from, about 3,532
epochs or 15.7 days with today's validator set; Chapter 22 derives it.

> **Design decision: snap/2 replaces trie healing with block access lists**
>
> - **The question.** How should a syncing node repair the patchwork state, once BALs exist? Debated from February to
>   March 2026 in the `#el-networking` channel and on ethresear.ch; EIP-8189 created 2026-03-06.
> - **The options.** (a) Keep snap/1 healing. (b) Build the trie incrementally during the download and keep it
>   consistent as the target moves. (c) Apply BALs to the flat state, and for reorgs past the pivot: (c1) fall back to
>   `GetTrieNodes`, (c2) restart sync, or (c3) have servers retain the BALs of orphaned blocks.
> - **The choice and the reason.** (c) with (c3), and a restart when orphaned BALs are missing. EIP-8189: "The set of
>   blocks to catch up is known upfront, eliminating iterative discovery." Against (b), Gary Rong (Geth): it is "really
>   really painful to deal with the trie data update along with a moving sync target". For reorgs, the EIP author
>   listed the three options and called a restart "most pragmatic"; Rong answered that keeping orphaned BALs within the
>   weak subjectivity period "is the better approach", and "the additional overhead is acceptable".
> - **If we had chosen differently.** With (a), healing time keeps growing with every gas limit increase, and slow
>   machines may never finish (Section 12.4.5). With (c1), every snap/2 client would keep the most complex code path of
>   snap/1 alive for a case that has never happened on mainnet. With (c2) alone, a deep reorg would throw away hours of
>   range download on every syncing node at once, exactly when the network is under stress. The honest costs of the
>   choice: servers store BALs of non-canonical blocks too, and snap/2 works only for blocks after Amsterdam ("snap/2 is
>   only meaningful for post-Amsterdam blocks", EIP-8189), so snap/1 must live on for chains without BALs.
> - **Status.** Specified: text merged 2026-07-01; EIP-8189 still marked Last Call (deadline 2026-11-01) on 23 December
>   2026. Implemented in Geth (PR #34626, merged 2026-06-11), Besu, Nethermind and Reth. Amsterdam runs on Sepolia since
>   2026-10-06 and on Hoodi since 2026-12-15, and is scheduled on mainnet for 26 January 2027. snap/2 needs BALs, so no
>   mainnet node can use it before that.

The rollout of snap/2 shows how a satellite protocol evolves without a fork. snap/2 is not tied to Glamsterdam: each
client ships it on its own schedule. On the clients' main branches on 23 December 2026, Geth switches to snap/2 by
itself once Amsterdam has been active long enough for the pivot to have BALs; Besu uses it by default after Amsterdam
on its Bonsai storage (not yet released); Reth offers it behind the flag `--snap.v2`. Gary Rong argued that clients
should ship serving and syncing together: "If snap/2 is deployed for serving only, it will be negotiated as the primary
protocol version ... it may become difficult to find snap/1 peers for syncing." He added that one client alone can
still use snap/2 by syncing from its own nodes. A Nethermind developer recommended marking snap/1 obsolete but not
removing it "for a long time (chains without BAL's still need it)". EIP-8189 asks a syncing node to use one version for
state sync, not both at once; after sync it may serve both.

A next version is already proposed. On 18 December 2026 the draft **snap/3** was opened (network-specs PR #341). Its
problem is that any peer can ask for any key, so a program can use `snap` as a free way to read the state, and crafted
requests make a server read arbitrary places on disk. The draft cuts the space of account and slot hashes into 1,024
equal windows. A shared clock moves to the next window every 12 seconds, and a server answers range requests only for
keys in the windows close to the current one. A syncing node needs every key anyway, so it downloads each window while
it is open. One cycle over all windows takes 12,288 seconds, about 3.4 hours, and each window is open for 108 seconds of
it. The three numbers are placeholders until someone measures them. BAL application stays as in snap/2. The draft is
open, not merged.

> **Status (23 December 2026).** Two questions are open. First, the length of BAL retention: in December 2025 the BAL
> discussion set it at the weak subjectivity period ("3533 epochs" as written there; the specification's table gives
3,532, about 15.7 days); in September 2026 the EIP author
> asked execution clients to raise it to 14,299 epochs to match the consensus layer's payload retention window, and
> EIP-7928 now ties it to `HISTORY_PRUNE_EPOCHS` (14,299). Second, how to sync a node whose pivot lies beyond the
> retention window, for example after a long outage; clients have discussed BAL-assisted healing for that case, without
> a specification. On the first question, Besu moved first: since version 26.10.0 its experimental chain pruning keeps
> blocks and BALs for 14,299 epochs.

## 12.6 What the Merge changed: the consensus client drives

### 12.6.1 The trust anchor moves

Everything in Sections 12.3 to 12.5 starts from one trusted header, the pivot. Before 15 September 2022, the execution
client chose that header itself: it downloaded headers, checked their proof-of-work seals, and picked HEAD-64 of the
heaviest chain. After the Merge this is impossible. A post-Merge execution header has no seal. Its validity depends on
the beacon block that contains it: the proposer's signature, the attestations, the fork choice. The execution client
sees none of that. Chapter 10 (Section 10.8) showed the consequence for block propagation: execution blocks no longer
travel on devp2p. The same reason changes sync.

Geth's documentation says it directly: "Geth cannot sync without being connected to a consensus client. This includes
block-by-block syncing from genesis. The consensus client is required to provide a header from the tip of the chain that
Geth can sync towards - without it, Geth cannot know that it has followed the right sequence of blocks."

So the trust question of Section 12.1 now has a new answer. The execution client trusts the head that its consensus
client gives it through the Engine API (`engine_forkchoiceUpdated` and `engine_newPayload`; Chapter 13 describes the
calls). The consensus client, in turn, trusts a recent finalised checkpoint, usually obtained by checkpoint sync, and
the signatures of the beacon chain after it. Chapter 22 explains checkpoint sync and the weak subjectivity period that
limits how old such a checkpoint may be.

### 12.6.2 Syncing backwards from the target

The execution client's procedure follows from the new trust anchor. Geth's documentation describes it: "Once a header
is available to use as a syncing target, Geth retrieves all headers between that target header and the local header
chain in reverse chronological order. These headers show that the sequence of blocks is correct because the parent hashes
link one block to the next right up to the target block." The ethresear.ch post on snap/2 describes the same first
phase: "the first HEAD is received from the CL and the EL then downloads all parent headers starting from the latest
header and moving backwards".

```mermaid
sequenceDiagram
    participant C as Consensus client
    participant E as Execution client (Lisbon)
    participant P as eth/snap peers
    C->>E: forkchoiceUpdated(H)
    E-->>C: SYNCING
    E->>P: GetBlockHeaders(H..)
    P-->>E: headers back to a known block: #quot;linked#quot;
    Note over E,P: state at pivot H-64
    E->>P: GetAccountRange ...
    E->>P: GetBlockAccessLists ...
    C->>E: newPayload(H+1) ... (new targets)
    E-->>C: SYNCING / ACCEPTED
    Note over C,E: ... state complete, last blocks executed ...
    E-->>C: VALID
```

Time runs from top to bottom. While the execution client lacks the state, it answers `SYNCING` or `ACCEPTED`; the
answer `VALID` comes only after the state is complete and the last blocks are executed.

Backwards download has a useful property: every header is checked by hash against a header the node already trusts,
starting from the target. No header needs to be judged on its own. When the backward chain reaches a block that is
already in the local database, the two are "linked". The consensus client may move the target while the execution
client works; "as long as the syncing outpaces the growth of the blockchain then the node will eventually get in sync".

### 12.6.3 The deadlock and optimistic sync

This creates a circular dependency. The consensus client wants to import beacon blocks, and a beacon block contains an
execution payload that only the execution client can validate. But the execution client cannot validate anything until
it has the state, and it cannot sync the state without a recent head from the consensus client. If the consensus client
waited for validation, it would stop at the first block, and the execution client would never get a fresh target.

The consensus specifications break the circle with **optimistic sync** (`bellatrix/optimistic-sync.md`, shipped with
the Merge): the consensus client imports beacon blocks without a verified payload while the execution client answers
`SYNCING` or `ACCEPTED`. The specification gives the reason in one paragraph: "State sync requires the knowledge of the
current head of the chain to converge eventually. If not constantly fed with the most recent head, state sync won't be
able to complete because the recent state soon becomes unavailable due to state trie pruning. Optimistic block import
... breaks a deadlock between the execution-layer sync process and importing beacon blocks while the execution engine is
syncing."

A node in this state is an **optimistic node**. It follows the chain but has not checked it, so its validators must
not propose, attest or sign as sync-committee members. The specification calls optimistic sync "a stop-gap measure to
allow execution nodes to sync via established methods until future Ethereum roadmap items are implemented (e.g.,
statelessness)". Chapter 22 (Section 22.9) gives the full consensus-layer treatment: the block states, the validator
rules, what an optimistic node still does on the network, and the design decision from the consensus client's side.
Here we keep only the execution client's view.

> **Design decision: the consensus client drives execution-layer sync, with optimistic import**
>
> - **The question.** After the Merge, how does an execution client learn which head to sync to, and what does the
>   consensus client do meanwhile? Decided in 2021-2022 with EIP-3675, the Engine API and the Bellatrix optimistic sync
>   specification.
> - **The options.** (a) Let the execution client keep finding the head on devp2p, as before. (b) The consensus client
>   gives the target; the consensus client waits, in lock step, until the execution client has validated each payload.
>   (c) The consensus client gives the target and keeps importing blocks optimistically while the execution client
>   syncs.
> - **The choice and the reason.** (c). (a) is impossible: only the beacon chain can tell a valid head from an invalid
>   one. Against (b), the specification: it "would keep user in limbo for several hours and would increase time of the
>   sync process as batch sync has more opportunities for optimisation than the lock step". It also notes that (c) is
>   the best strategy for clients that sync by executing blocks, such as Erigon.
> - **If we had chosen differently.** With (b), the consensus client would stop at its checkpoint for the whole duration
>   of a snap sync (about 11 hours in the 2022 measurement), while the execution client chases a target that never
>   moves forward; the pivot would fall out of the 128-state window of the servers, and state sync could not finish. The
>   honest cost of (c): for hours, the node follows a chain it has not verified, and an attacker who controls its peers
>   can feed it a wrong head; the node can then show wrong data to its users, although its validators stay silent.
> - **Status.** Mainnet since the Merge (2022-09-15; the rules shipped with the Bellatrix fork of 2022-09-06). The rules
>   are in `specs/bellatrix/optimistic-sync.md` of the consensus specifications; `specs/gloas/optimistic-sync.md` adds
>   what Glamsterdam changes, where the payload arrives apart from the block and optimistic status is kept per payload.

### 12.6.4 What did not survive: light clients on devp2p

The Merge also ended the execution layer's own light clients. The `les` protocol let a light client ask servers for
headers and proofs (Chapter 10, Section 10.14). Without the consensus layer, such a client cannot tell which head is
right. A developer wrote in November 2022 that "les is broken post merge", and Geth removed it in 2023. Geth's
documentation now recommends "a beacon light sync together with snap sync mode" for a lighter setup. Light clients moved
to the consensus layer's sync-committee protocol (Chapter 22), and for a time to the Portal network (Section 12.8). The
design of Izar, the fork after Hegotá, removes sync committees and with them that protocol; nothing replaces it yet
(Section 31.6).

## 12.7 Who stores history?

### 12.7.1 The problem

Snap sync made the state cheap to obtain, but it said nothing about history. Until 2025, a snap-synced node still
downloaded every header, body and receipt since genesis, and every full node stored them. Look at the costs again:

- All execution-layer history from genesis was 913.767 GB in May 2025, of which 448.747 GB was after the Merge. A Besu
  developer estimated in 2024 that dropping pre-Merge blocks saves "~490 GiB".
- EIP-4444 (created 2021-11-02) opens with: "Historical blocks and receipts currently occupy more than 400GB of disk
  space (and growing!). Therefore, to validate the chain, users must typically have a 1TB disk."
- The growth rate rises with the gas limit. A developer who argued for higher gas limits said in March 2025: "History
  expiry won't get dropped. We need it for serious gas growth."

And who needs old history? Not the node itself: "Historical data is not necessary for validating new blocks"
(EIP-4444). The real users are others: JSON-RPC users who ask about old transactions and logs; anyone who wants to
re-execute the chain from genesis (archive nodes, auditors); consensus clients that do not store execution payloads
themselves and ask their execution client for them; and some staking operators who need old receipts (in 2026 Eth Docker
noted that "SSV and NodeSet will need to stick with `pre-merge-expiry` because they need post-merge receipts").

So the problem is a classic one for a peer-to-peer system: a large, growing, rarely used data set that must stay
available somewhere, and that nobody is paid to keep. If every node keeps everything, every node pays for the needs of
a few. If nobody does, the data may be lost or end up with a few companies.

### 12.7.2 Step one: drop pre-Merge history (2025)

EIP-4444 proposed in 2021 that clients stop serving and may delete history older than about one year. It took three
and a half years to agree on a first step, and that step was smaller. A breakout call on 2023-11-20 reached a "middle
ground ... by representatives of Geth and Nethermind": expire history in two stages, pre-Merge first. In November 2024
there was "agreement across all client teams to drop pre merge bodies and receipts on may 1st 2025". Clients may drop
them since 2025-05-01; EIP-7642 (eth/69) cites that decision.

Why pre-Merge first? Because pre-Merge history is closed. It will never change, and its canonical form can be checked
against one fixed object: the accumulator of all pre-Merge headers built by the Portal project and later used by the
`era1` files (Section 12.7.4). A developer explained in 2023 that "formats ... and validation of canonical-ness for
pre-merge data was stated as being stable where post-merge wasn't". Headers were kept by most clients, because, in an
Erigon developer's words, "headerchain is inherently useful because if you can prove it, you can prove bodies too".

There were side effects. Consensus clients that read old deposit logs from the execution client had to wait for the
Pectra fork and EIP-6110: "pectra has to happen and the entire old deposit queue has to be fully processed, before
premerge history can be dropped". And there was no common announcement to users; a developer noted in April 2025:
"Each client has agency to execute this differently."

On the wire, the change became eth/69's history range in `Status` and the `BlockRangeUpdate` message (Chapter 10,
Section 10.9.2). A version bump that would mean "this peer no longer serves old data" was rejected. A Nimbus developer
argued in December 2024: "clients just stop responding and that's the end of the story ... 'client doesn't have eth/70'
or 'client didn't give me the data' are practically equivalent". On 2024-12-23 Piper Merriam, who had argued for a
bump, reported "broad agreement that we SHOULD NOT bump the version of the eth protocol".

> **Design decision: drop pre-Merge history from the peer-to-peer network**
>
> - **The question.** Must every full node keep and serve all history since genesis? Proposed 2021 (EIP-4444); decided
>   for pre-Merge data in November 2024, effective 2025-05-01.
> - **The options.** (a) Keep everything on every node. (b) Full rolling expiry of about one year at once, as in the
>   first EIP-4444 text. (c) Two stages: pre-Merge first, rolling expiry later. Sub-choices: activate by date or by a
>   fork, and signal it with a new `eth` version (EIP-7639) or with a served range (EIP-7642).
> - **The choice and the reason.** (c), by date, signalled by eth/69's range. Pre-Merge data is fixed and verifiable
>   against the pre-Merge accumulator, era1 archives of it existed, and the saving was large (about 490 GiB per node for
>   Besu). A date was chosen although one developer preferred a fork "because many people only update their clients
>   for hard forks"; Pectra was expected before May 2025 in any case.
> - **If we had chosen differently.** With (a), every node keeps growing by the history of every future gas limit
>   increase, and a 2 TB disk would soon not be enough for a home node. With (b), clients would have had to agree at
>   once on how to verify post-Merge history outside the network, which they had not done (the `ere` format appeared
>   only in 2026). The honest costs of (c): full sync from genesis over devp2p ended; RPC behaviour for old data became
>   client-specific ("Return error on missing data", "Fetch data on demand from Portal", or "full history mode", as
>   Piper Merriam listed the options in 2024); and staking setups that need old receipts must opt out.
> - **Status.** Mainnet policy since 2025-05-01. eth/69 (EIP-7642) Final and required since Fusaka. EIP-7639 Stagnant.
>   EIP-7927 (the meta EIP listing pre-Merge expiry) Stagnant.

### 12.7.3 Step two: a rolling window (2026)

The second stage is **rolling history expiry**: keep bodies and receipts only for a recent window, and drop older blocks
continuously. The question is the length of the window. A Geth developer listed the options in April 2026, and an
operator converted them into slots:

Table 12.4 - Candidate retention windows (1 epoch = 32 slots × 12 s = 384 s)

| Window | Epochs | Slots | Time | Reason for this value |
|---|---|---|---|---|
| Weak subjectivity period | about 3,532 | about 113,000 | about 15.7 days | shortest window that still covers checkpoint sync |
| WSP plus buffer | 8,192 | 262,144 | about 36.4 days | margin above the WSP |
| Consensus-layer block retention, Gloas formula | 14,299 | 457,568 | about 63.6 days | current EIP-4444 value |
| Consensus-layer block retention, today | 33,024 | 1,056,768 | about 146.8 days | what clients converged on in 2026 |
| One year | about 82,125 | 2,628,000 | 365 days | original EIP-4444 |

The two consensus-layer values come from one function in the consensus specifications,
`compute_min_epochs_for_block_requests`: the period during which a beacon node must serve blocks to peers. Until
Gloas (the consensus-layer half of Glamsterdam, on mainnet from 26 January 2027 as scheduled) it is
`MIN_VALIDATOR_WITHDRAWABILITY_DELAY + CHURN_LIMIT_QUOTIENT // 2` = 256 + 65,536 / 2 = 33,024 epochs. Gloas changes the
formula (EIP-8061) to use the new churn limits:

```text
numerator   = 3 × CHURN_LIMIT_QUOTIENT_GLOAS
                × CONSOLIDATION_CHURN_LIMIT_QUOTIENT
            = 3 × 32,768 × 65,536 = 6,442,450,944
denominator = 2 × 65,536 + 3 × 32,768 = 229,376
result      = MIN_VALIDATOR_WITHDRAWABILITY_DELAY
                + (numerator // denominator) // 2
            = 256 + 28,086 // 2 = 256 + 14,043 = 14,299 epochs
```

Why tie execution-layer history to this number? Because some consensus clients do not store execution payloads
themselves. A Nimbus developer warned in May 2026: "the execution client must store execution payloads for at least as
long as the cl is required to supply them to the networks, or cl:s that don't have their own payload storage will
break." So the execution layer cannot keep less than the consensus layer must serve. EIP-4444 now says: "Clients must
stop serving historical headers, bodies, and receipts older than 14,299 epochs on the p2p layer", and gives the reason:
14,299 epochs is "matching the consensus layer's block retention window" (the value changed from 33,024 to 14,299 on
2026-09-28, with the Gloas formula).

The clients, meanwhile, converged on 33,024 epochs, the window that applies on mainnet until Gloas activates. Nimbus EL
picked it "intentionally to match the CL retention"; Nethermind said "the less the better ... but we are also fine with
33_024". An operator's survey in August 2026 reported: Reth, Erigon and Nimbus EL support 33,024-epoch rolling expiry;
Nethermind supports a one-year window with a shorter one coming; Besu's support was "broken since 26.2.0"; Ethrex and
Geth had pull requests open. Reth with 33,024-epoch pruning of bodies and receipts used a database of about 400 GiB.
By 23 December 2026 Besu 26.10.0 keeps 14,299 epochs in its experimental chain pruning, Nethermind's rolling mode
defaults to 33,024 epochs on mainnet, Geth's rolling-expiry pull request (#34104) is still open, and Erigon's default
full mode in the code keeps 262,144 blocks, which is 8,192 epochs.

> **Design decision: a rolling window equal to the consensus layer's block retention**
>
> - **The question.** For how long must execution clients keep and serve bodies and receipts? Debated 2021-2026;
>   converging in 2026.
> - **The options.** (a) The weak subjectivity period, about 15.7 days. (b) One month. (c) The consensus layer's block
>   retention window (33,024 epochs today, 14,299 under Gloas). (d) One year. (e) A fixed cutoff block, or "keep last
>   100k blocks" as Erigon's minimal mode does.
> - **The choice and the reason.** (c). It is the shortest window that does not break consensus clients that rely on the
>   execution client for payloads, and a rolling window needs no further decisions: "rolling window makes the most
>   sense. Otherwise, we would have to keep changing the cutoff" (a client developer, 2026). Developers also argued that
>   reorg depth should be bounded by finality, not by the weak subjectivity period, which led to separate EIP pull
>   requests on non-finality.
> - **If we had chosen differently.** With (a), a consensus client without its own payload store could not serve beacon
>   blocks older than about 15.7 days, although the consensus specifications require 33,024 epochs today; checkpoint
>   syncing peers would find holes. With (d), every node stores 365 / 146.8 ≈ 2.5 times more history than with 33,024
>   epochs, for a use that most nodes never have. With (e), the cutoff must be renegotiated forever. The honest cost of
>   (c): the window is tied to consensus-layer parameters that change with forks (33,024 to 14,299 at Gloas), and some
>   developers question the worst-case safety-decay assumption behind the formula.
> - **Status.** Shipped in some clients, being implemented in others (December 2026). EIP-4444 is still a Draft and says
>   14,299 epochs; until Gloas activates on mainnet (scheduled for 26 January 2027) the consensus-layer window there is
>   33,024 epochs.

### 12.7.4 Era files: history as archives

If nodes do not keep old history, where does it go? The agreed answer in 2025-2026 is **era files**: archive files of
history, distributed over plain HTTP (and by other means), outside the peer-to-peer network. They all use **e2store**,
a simple type-length-value container format, and live in one specification repository
(`eth-clients/e2store-format-specs`, created 2025-03-19).

Table 12.5 - The e2store family of archive formats (sources/notes/discord-discovery-sync.md)

| Format | Covers | Notes |
|---|---|---|
| `era` | consensus layer: 8,192 slots of blocks plus a state | Nimbus; framed Snappy |
| `era1` | execution layer before the Merge, blocks 0 to 15,537,393: headers, bodies, receipts, total difficulty | with the pre-Merge header accumulator; 428 GB in total (2024) |
| `e2hs` | full execution history from genesis, with header proofs | 913.767 GB in total (May 2025) |
| `ere` (EraE) | execution history from genesis to the present | spec merged 2026-05-06, profiles `noproofs` and `noreceipts`; ethpandaops hosts mainnet files to block 24.5 million (2026-08-14), Nethermind mirrors them |
| `e2ss` | state snapshots | listed in 2025 |
| `erb`, `erc` | blobs; consensus-only data | in progress (May 2026) |

An era file is identified by the canonical hashes of its content, not by a checksum of the file. That was a decision
of January 2024, when developers chose framed Snappy for `era1`. A Nimbus developer gave the reasons: "snappy is not a
deterministic compression algorithm overall", so two exporters can produce different bytes for the same blocks; framed
Snappy "puts a cap on memory requirements for reading" and is already used by the consensus layer; and "for archival
... keep it simple for posterity ... snappy is a trivial compression algorithm whose decoding can be implemented in a
page of code". zstd and columnar formats such as Parquet were considered and rejected. The cost is that two copies of
the same era file need not have the same checksum; a client checks the decompressed content against headers instead.

Era files solve storage, not lookup. A Nimbus developer put it in July 2025: "Era is a storage format, not a means of
distribution ... for individual block/receipts requests, solutions such as Portal (or something on devp2p/ethxx) will be
required." To sync from genesis, a client downloads era files from an HTTP mirror and imports them. To answer one
`eth_getTransactionReceipt` for a block from 2017, a client without the data has no standard decentralised way to get it.

### 12.7.5 `etha`: sharded history on devp2p

One proposal would keep history on devp2p, but spread over many nodes. EIP-7801, **`etha`** ("Sharded Blocks
Subprotocol", Draft, created 2024-10-30), is a separate capability. Its handshake carries a 10-bit `blockBitmask`. Each
bit stands for one span of 106,496 blocks inside every range of 1,064,960 blocks (10 × 106,496 = 1,064,960; one span is
13 era1 files of 8,192 blocks). A node "MUST retain new block spans according to their bitmask, aiming to cover at least
10% of chain history". The messages copy the history requests of eth/69.

> **Example.** Suppose every peer of the Lisbon node sets exactly one random bit, so each keeps 10 % of history. For a
> given span, the probability that none of n peers holds it is 0.9ⁿ. With 25 `etha` peers: 0.9²⁵ ≈ 0.072, so about one
> span in 14 is missing among direct peers. With 100 peers: 0.9¹⁰⁰ ≈ 0.000027. A node with many `etha` peers finds
> almost any block among them, and each peer stores a tenth of the data.

The weakness is finding those peers. devp2p has no way to search for peers by content; a node can only connect and read
the bitmask. Piper Merriam, who supported the idea, wrote in January 2025: "The lack of discovery mechanism in DevP2P
and the need to brute force search the network for peers with the necessary data are ... the parts that make 7801
not-elegant." Nethermind and Erigon said in December 2024 that they would pursue `etha`; it was kept out of `eth` on
purpose, because "version numbers are not a good mechanism for optional features" (a Nimbus developer). Status: Draft,
not deployed (December 2026).

## 12.8 The Portal network: a DHT for chain data

### 12.8.1 The idea

The `etha` example shows the missing piece: a way to find, among thousands of nodes, the few that hold a given block.
That is the classic job of a distributed hash table (DHT), and Ethereum already runs a Kademlia-style network for
discovery (Chapters 4 and 8). In March 2020, Piper Merriam (then leading the Trinity client) started a research channel
on storing headers, bodies and receipts in a DHT. The first prototype, "Alexandria", was "heavily based on the protocol
used by discovery v5". In April 2021 he named the collection of such networks the **Portal network**. Its goal was wider
than history: light clients that need chain data and state on demand, with no full node of their own.

The design, as it stood in the Portal wire protocol specification:

- **An overlay on discv5.** Portal nodes are discv5 nodes. Portal messages travel inside discv5 `TALKREQ`/`TALKRESP`
  (Chapter 8). Each sub-network has a two-byte protocol identifier starting with `0x50` ("P") and keeps its own routing
  table.
- **One message set for all sub-networks.** `Ping`/`Pong` (which carry the node's radius), `FindNodes`/`Nodes`,
  `FindContent`/`Content` and `Offer`/`Accept`.
- **Content addressing.** Each piece of data has a content key (for example "the receipts of block n"), which maps to a
  256-bit **content id** in the same space as node IDs. Distance is XOR, as in Kademlia.
- **Radius.** Each node announces a **radius** and stores the content whose id lies within that distance of its own
  node ID. A node with a large disk sets a large radius.
- **Lookup.** To get content, a node walks towards the content id as in a Kademlia lookup. A node that holds the content
  answers `Content` with the data, or with a `connection_id` for a larger transfer; a node that does not answers with
  ENRs of nodes closer to the content.
- **Large values over uTP.** A block body "can easily be 50kb", too large for one UDP packet (discv5 packets are at most
  1,280 bytes). Portal carries such values over **uTP** (BitTorrent's BEP-29 transport, a reliable, congestion-controlled
  stream over UDP) inside discv5 packets.
- **Seeding.** New data enters the network through **bridge nodes**, which read it from a full node and `Offer` it to
  the nodes whose radius covers it.
- **Proofs.** A Portal client that is not a full node must check what it receives. The legacy history network therefore
  carried headers with proofs against accumulators: for pre-Merge headers, the accumulator that `era1` files reuse; for
  later headers, the beacon chain's `historical_summaries`.

Piper Merriam explained in March 2021 why Portal runs on discv5 and uTP rather than libp2p and TCP: "It seems elegant to
not have to perform another handshake/negotiation over TCP when the nodes are already communicating over UDP", "all
clients only need DiscV5 and we can avoid added complexity of libp2p", and the congestion control of uTP means "a
background client doesn't impact other applications". In 2021 he described separate sub-networks for history, state,
transaction gossip, canonical indices and the beacon chain, for "the ability to only use the parts you care about" and to
"keep differently shaped data stored separately". There were no incentives: "Incentives based solutions seem to fall
short because we likely cannot provide the incentives at the protocol level" (2020).

The first design let nodes advertise what they stored, in the style of the Alexandria prototype. It was dropped.

> **Design decision: content stored at its location, not advertised**
>
> - **The question.** Should a Portal node announce which content it holds, or should content live at a place
>   determined by its id? Decided in September 2020, confirmed in March 2021.
> - **The options.** (a) Advertisements: any node stores any content and advertises it to the nodes close to the
>   content id, which keep an index. (b) Placement by distance: content is stored by the nodes whose radius covers its
>   id, and found by walking towards that id.
> - **The choice and the reason.** (b). Piper Merriam (March 2021): "The advertisement mechanic turned out to be flawed
>   (massive bottleneck with little upside)". The index nodes near popular content became the bottleneck, and the gain
>   was small.
> - **If we had chosen differently.** With (a), large "supernodes" could hold all data and be found through the index,
>   which some developers wanted, and a node could store what its users need instead of what the hash assigns it. But
>   every store and every lookup would cost an extra index operation, and the index nodes would be a target. It was also
>   doubtful that (a) helped against eclipse attacks; one developer asked: "Couldn't you just mine out the address range
>   the advertisements would be published to?" The honest cost of (b): a node cannot choose its data, and
>   supernodes lose their role.
> - **Status.** Used by all Portal sub-networks from 2021.

### 12.8.2 Why it struggled

Portal reached real deployment for history. In April 2023 history content was being pushed into the network, and a
monitor called Glados audited its availability. Piper Merriam reported in early 2024 that about 95 % of the data that
EIP-4444 would expire was seeded (from Discord posts; not checked against Glados data). At that point Portal was
the intended "strong alternative history access provider" for history expiry. Then four problems decided its fate.

1. **Execution clients did not want to embed it.** A Geth developer wrote in November 2023: "i don't expect us integrate
   portal into our client ... To me it makes far more sense for users who want a light client to just run a portal
   client". Erigon was "not being interested in implementing Portal" (December 2024). A separate Portal client next to a
   full node is one more process to run, monitor and update.
2. **Speed.** In May 2025 Piper Merriam recalled that an experiment that embedded the Trin Portal client in Reth to sync
   pre-Merge history was "around an order of magnitude slower than what you guys current get over DevP2P". He blamed an
   unidentified bottleneck in Trin and pointed to faster tests with Fluffy, but conceded that "the DevP2P approach of
   pulling from a single source will likely always be able to win in an all-out-speed competition". This was a
   recollection, not a published benchmark.
3. **The state network never worked.** State is a tree of highly uneven shape: a few contracts have huge storage tries.
   Cutting it into evenly sized, independently verifiable pieces was not solved. Piper Merriam had seen the problem in
   2020: "I haven't seen a good solution that allows a naive actor who does not have access to the state to be able to
   precisely identify a chunk of the state". Nimbus disabled state serving on its fleet in July 2025.
4. **Funding.** On 2025-06-02 a Portal developer wrote that "the Ethereum Foundation has dropped all direct support for
   Portal". On 2025-06-13 Tim Beiko announced that the EF would stop maintaining the Trin and Ultralight clients and
   that Portal was "decoupled from history expiry work".

### 12.8.3 What happened to it

Portal did not disappear entirely; it shrank to one sub-network with a new user. Felix Lange (Geth) explained the
change on 2025-06-13: "Portal as a standalone client is not being considered a goal anymore. The history network is a
useful idea and we will pursue integration in Geth still ... if we just see it as a store of history, we don't need the
proofs anymore since the EL nodes have the header chain ... there is also no need to run dedicated bridges since all EL
nodes generate the history by themselves."

That became the **Finalized Chain History** sub-network (proposed on ethresear.ch on 2025-06-22, later specified as the
"Execution History Network" with protocol id `0x5000`). It assumes that its nodes are execution clients that store all
headers. It holds only bodies and receipts, keyed by block number, encoded in RLP as in `eth`. Execution clients use a
fixed radius. Its content id is designed so that each node stores runs of consecutive blocks, which allows range
requests later:

```python
CYCLE_BITS = 16
OFFSET_BITS = 256 - CYCLE_BITS # 240

def content_id(block_number: uint64, content_type: uint8):
    offset_bits, cycle_bits = divmod(block_number, 2 ** CYCLE_BITS)
    # reverse the offset bits
    offset_bits = int(
        '{:0{width}b}'.format(offset_bits, width=OFFSET_BITS)[::-1], 2)
    return cycle_bits << OFFSET_BITS | offset_bits | content_type
```

(from the Execution History Network specification in `ethereum/portal-network-specs`, 2025).

> **Example.** Take block 12,345,678. Divide by 2¹⁶ = 65,536: 12,345,678 = 188 × 65,536 + 24,910. So `cycle_bits` =
> 24,910 and `offset_bits` = 188. The content id starts with the 16 bits of 24,910, and 188, bit-reversed over 240 bits,
> fills the high part of the remaining bits. Consecutive blocks 12,345,678 and 12,345,679 differ by one in the top 16
> bits, so their ids are neighbours on a grid of 65,536 evenly spaced points. Now take a node whose radius covers all ids
> that share its top 6 bits (1/64 of the space). Within one cycle of 65,536 blocks, the ids that share 6 top bits are
> 2¹⁶ / 2⁶ = 1,024 consecutive block numbers. So this node stores runs of 1,024 consecutive blocks, one run in every
> cycle, and 1/64 of all bodies and receipts. The bit-reversed offset keeps blocks of different cycles from colliding.
> (This walk-through is our arithmetic on the specification's function.)

> **Design decision: out-of-band history archives versus a dedicated DHT**
>
> - **The question.** Once nodes may drop history, what serves it? Debated 2020-2025; the agreed fallback changed in
>   June 2025.
> - **The options.** (a) A dedicated DHT network (Portal), run as a separate client or embedded in execution clients.
>   (b) Archive files (era family) distributed over HTTP, torrents and mirrors. (c) Sharded history on devp2p (`etha`).
>   (d) Nothing in the protocol; leave old data to RPC providers and indexers.
> - **The choice and the reason.** (b) as the agreed fallback, with (a) in its reduced form and (c) as optional
>   additions. Era files are simple, need no new network code in execution clients, and a sync from genesis wants bulk
>   download from one fast source, where HTTP wins (Section 12.8.2). Execution teams did not want to ship a second
>   peer-to-peer stack, and the EF stopped funding Portal clients in June 2025.
> - **If we had chosen differently.** With (a) as the mandated path, every client would embed a uTP-over-discv5 stack
>   and a DHT, and bulk sync would be, by the one reported experiment, about ten times slower than devp2p. But the
>   network would answer single-block lookups for old data without trusting anyone, which (b) cannot do. With (d), old
>   history would live with a few companies, which EIP-4444 itself names as a risk ("there is a risk that more dapps
>   will rely on centralized services"). The honest cost of (b): HTTP mirrors are run by a few organisations
>   (ethpandaops, Nethermind), and per-block lookup of expired data has no decentralised answer in production.
> - **Status.** Era files: shipped and hosted. The Execution History Network: specified (portal-network-specs PR #407);
>   one developer reported in October 2025 that "some EL clients" were integrating it. Which clients ship it, Geth
>   included, is not confirmed in our sources (December 2026). The Portal R&D channels were
>   archived for inactivity on 2026-07-20; every other Portal sub-network is marked "legacy" in the wire specification.

### 12.8.4 The picture in December 2026

Table 12.6 - Where a node can get chain data (December 2026)

| Data | Source | Trust check | Status |
|---|---|---|---|
| Head and recent headers | consensus client (Engine API), then `eth` | consensus client's view; hash links | Mainnet |
| Recent state | `snap` (snap/1; snap/2 after Amsterdam) | state root of the pivot header | Mainnet (snap/1); snap/2 Specified |
| Bodies and receipts within the window | `eth` (`GetBlockBodies`, `GetReceipts`), range in `Status` | header roots | Mainnet |
| Pre-Merge history | `era1` files over HTTP | pre-Merge accumulator, headers | Mainnet policy since 2025-05-01 |
| Older post-Merge history | `ere` files over HTTP; some peers that keep it | headers | rolling expiry being deployed |
| A single old block on demand | an archive node, an RPC provider; `etha` or Portal history if deployed | headers | no decentralised standard |

## 12.9 Back to the Lisbon node

We can now answer the two questions of Section 12.1 for the Lisbon node in December 2026.

**Trust.** The node trusts its consensus client's view of the head. The consensus client trusts a recent finalised
checkpoint and the beacon chain's signatures after it (Chapter 22). Everything else the execution client receives is
checked by hash: headers by their parent links back from the target, state ranges by edge proofs against the pivot's
state root, BALs (after Amsterdam) by the header field, bodies and receipts by the roots in their headers. The node never
executes the history before its pivot, and it never sees most of it.

**Time.** The phases, in order:

1. The consensus client starts from a checkpoint and gives a target head (minutes; Chapter 22).
2. The execution client downloads headers backwards from the target and the bodies and receipts inside the retention
   window. With 33,024-epoch expiry that is at most 1,056,768 slots (a little fewer blocks, because some slots are empty), not
   24 million blocks.
3. It downloads the state in ranges from many peers. In 2022 this took about 8 hours on a server for 198.65 GiB; the
   Lisbon line alone would need about 4.7 hours for that amount.
4. It repairs the patchwork: with snap/1, by healing that takes from minutes to "never" depending on disk and gas; with
   snap/2 after Amsterdam, by downloading a few MiB of BALs per hundred blocks behind.
5. It executes the last blocks, reports `VALID`, and from then on executes each new payload that the consensus client
   delivers.

What is solved: a new node joins in hours, not weeks, with a trust assumption no larger than that of its consensus
client, and without storing the whole history. What is new: the execution client now depends completely on its
consensus client, for the head during sync and for every block afterwards. Old history has left the peer-to-peer
network and lives in archives and in a few nodes. Chapter 13 looks at the interface that joins the two clients, the
Engine API, and at why the two layers kept two separate networks.

## 12.10 What changes in the post-quantum era

Sync is mostly a hashing problem, and hashes are the part of Ethereum's cryptography that survives a quantum computer
best. Header links, Merkle range proofs, `GetByteCodes` checks, BAL hashes and era-file contents are all verified with
Keccak-256. Shor's algorithm does not apply to hash functions; Grover-type attacks reduce their security margin but do
not break them (Chapter 25 gives the numbers). A post-quantum attacker cannot forge a state range that matches a state
root.

The weak points are elsewhere, and they are the trust anchors and the channels:

- **The head.** The execution client trusts the consensus client, and the consensus client trusts a checkpoint and BLS
  signatures (attestations and sync committees). BLS on BLS12-381 is broken by Shor's algorithm. A quantum attacker who
  can forge enough validator signatures can show a syncing node a false chain, and every hash check above would then
  confirm the attacker's data perfectly. The scheduled repair is PQ Orbit, the main feature of Izar: attestations get
  hash-based leanXMSS signatures, and sync committees are removed (Section 31.6). Izar has no date.
- **The peers.** Sync data travels over RLPx, whose handshake uses secp256k1 ECDH and ECIES, and Portal runs on discv5,
  whose identities are secp256k1 keys. A quantum attacker could impersonate peers, which makes eclipse attacks on a
  syncing node easier, although it still could not forge the data itself. Chapter 38 covers post-quantum channels and
  identities.
- **The size of history.** Post-quantum transaction signatures are much larger than today's ECDSA signatures
  (Chapter 39 discusses leanSPHINCS and aggregation in the mempool). Larger transactions mean larger bodies, so history
  grows faster and the retention window of Section 12.7.3 costs more disk. Whether signatures are aggregated before
  they enter blocks decides how much of this reaches history.

## Summary

- A new execution client must obtain a header it trusts, the state that matches that header's state root, and,
  optionally, history; everything else can be checked by hash once one header is trusted.
- Full sync trusts only genesis but costs weeks of execution (8-10 days already in 2021), and since 2025 it cannot get
  old history from the peer-to-peer network at all.
- Fast sync trusted the state root of a block 64 proofs-of-work deep and downloaded the trie node by node; because trie
  nodes are addressed by hash, it needed about 1.76 million round trips and random disk reads on every server, and its
  pivot kept falling out of the servers' 128-state window.
- Snap sync downloads leaves in ranges from a flat snapshot, with Merkle proofs at the edges of each range, and rebuilds
  the trie locally; in the 2020 benchmark this cut sync time by 80.6 % and serving disk reads by 99.39 %.
- snap/1 must heal a state assembled from several roots by walking the trie, and healing never finishes when the chain
  changes trie nodes faster than the node can fetch them.
- snap/2 (EIP-8189) replaces healing by applying the block access lists of all blocks since the pivot, a known and
  bounded amount of data (about 4.5 MiB for 64 blocks), but it works only after Amsterdam and requires servers to keep
  orphaned BALs.
- Since the Merge the consensus client gives the execution client its sync target, and optimistic sync lets the
  consensus client import blocks before the execution client can validate them.
- Clients may drop pre-Merge history since 2025-05-01 and are moving to rolling expiry of about 33,024 epochs (about
  147 days), the consensus layer's block retention window; EIP-4444 now states 14,299 epochs, the Gloas value.
- Era files over HTTP are the agreed way to keep and distribute old history; `etha` and the reduced Portal history
  network are optional, and no decentralised per-block lookup for expired data is in production.
- The Portal network failed as a standalone light-client network because execution clients would not embed it, bulk
  sync over it was slow, the state network was never solved and its funding ended in 2025.

## Check yourself

1. Why could fast sync not ask a peer for "all trie nodes below this node" in one request, and what would the
   `GetNodeData(hash, count)` proposal have changed?
2. A snap server answers `GetAccountRange` with 1,000 accounts but leaves out three accounts in the middle. How does
   the syncing node detect this?
3. Compute how long fast sync's latency alone would take for 617 million trie nodes, with 384 nodes per request, 100 ms
   round trips and 20 peers.
4. A snap/1 node on a slow disk heals 20 trie nodes per second. The chain adds about 2,000 trie nodes per 12-second
   block. Will it finish? What would change with a gas limit twice as high?
5. With snap/2, the range download took so long that the chain moved 500 blocks past the first pivot. Estimate the
   BAL data to fetch with 92.1 KiB per BAL, and the number of 2 MiB responses.
6. Why must snap/2 servers keep the BALs of blocks that are not canonical, and what happens if nobody does?
7. What would go wrong if the consensus client refused to import any beacon block until its execution client had
   validated the payload?
8. Why did history expiry start with pre-Merge data and not with "everything older than one year"?
9. An execution client keeps bodies for 14,299 epochs, but the consensus layer on mainnet must serve 33,024 epochs of
   blocks. Which nodes break, and why?
10. Each `etha` peer keeps one random 10 % span. How many such peers does a node need for a probability below 1 % that a
    given span is missing among them?

### Answers

1. The server stores trie nodes keyed by hash at random places, so "all nodes below" means many random reads on the
   server; and the client cannot name nodes it has not seen. `GetNodeData(hash, count)` would cut round trips but move
   the same work to the server, the scarce resource, as a Geth developer objected.
2. The response carries Merkle proofs for the left edge and the last returned account. With both edges fixed, the
   accounts between them are determined by the state root; the partial trie rebuilt without the three accounts does not
   match the root.
3. 617,000,000 / 384 ≈ 1,607,000 round trips; × 0.1 s / 20 ≈ 8,030 s ≈ 2.2 hours.
4. The chain adds 2,000 / 12 ≈ 167 nodes per second, so a healer at 20 per second falls further behind and never
   finishes. A doubled gas limit roughly doubles the changed nodes per block, which makes it worse.
5. 500 × 92.1 KiB = 46,050 KiB ≈ 45 MiB; 46,050 / 2,048 ≈ 22.5, so 23 responses. At 100 Mbit/s that is under 4 s of
   transfer.
6. After a reorg past the pivot, the node must find the entries written only on the orphaned fork, and only the
   orphaned blocks' BALs say which they are. Without them it must discard the partial state and restart.
7. The execution client cannot validate before it has the state, and it cannot finish state sync without fresh heads;
   the consensus client would stop at its checkpoint, the pivot would leave the servers' 128-state window, and sync would
   deadlock.
8. Pre-Merge history is fixed, verifiable against one accumulator, already exported as `era1` files, and large (about
   490 GiB saved for Besu); there was no agreed way yet to verify and archive post-Merge history outside the network.
9. Consensus clients that do not store payloads and ask their execution client for them: they could not serve beacon
   blocks older than 14,299 epochs, although peers may request up to 33,024 epochs, so checkpoint-syncing peers find gaps.
10. 0.9ⁿ < 0.01 gives n > log(0.01) / log(0.9) ≈ 43.7, so 44 peers.

## Terms introduced

- **state** - the set of all accounts, with balance, nonce, code and storage, after a given block.
- **state root** - the root hash of the state trie, stored in every block header.
- **Merkle Patricia trie** - the 16-way hashed tree in which Ethereum stores the state; every node is identified by the
  Keccak-256 hash of its content.
- **full sync** - synchronisation by downloading and executing every block from genesis.
- **fast sync** - the 2016-2021 method that trusted a recent state root and downloaded the state trie node by node with
  `GetNodeData`.
- **pivot block** - the recent block (typically HEAD-64) whose state a syncing node downloads; it moves as the chain
  advances.
- **warp sync** - Parity's method of downloading a static, periodically generated state snapshot, which could not be
  verified until complete.
- **beam sync** - Trinity's method of executing blocks at once and fetching missing state on demand.
- **dynamic snapshot** - Geth's flat copy of the state in key order with 128 in-memory diff layers, which allows
  sequential range reads.
- **snap sync** - synchronisation by downloading proven ranges of state leaves with the `snap` protocol and rebuilding
  the trie locally.
- **range proof** - the trie nodes proving the first and last element of a range response against a state root, which
  prevent gaps.
- **healing** - in snap/1, the repair of a state assembled from several roots by fetching changed trie nodes with
  `GetTrieNodes`.
- **block-level access list (BAL)** - the per-block list of every account and slot touched, with post-values, committed
  to in the header since Amsterdam (EIP-7928).
- **snap/2** - the version of `snap` that replaces healing with BAL application (EIP-8189).
- **snap/3** - a draft next version of `snap` that serves ranges only in hash windows that move with the clock.
- **weak subjectivity period** - the time for which a finalised checkpoint stays safe to start a node from; about
  3,532 epochs (15.7 days) with today's validator set.
- **optimistic sync** - consensus-client import of beacon blocks whose execution payloads are not yet validated, while
  the execution client syncs.
- **optimistic node** - a node whose head is not yet fully validated; its validators must not propose or attest.
- **history expiry** - dropping old bodies and receipts from local storage and from peer-to-peer serving (EIP-4444).
- **rolling history expiry** - keeping only a moving window of recent history, deleting older blocks continuously.
- **e2store** - a type-length-value container format that underlies the era family of archive files.
- **era file** - an e2store archive of chain history (`era`, `era1`, `e2hs`, `ere` and others), distributed outside the
  peer-to-peer network.
- **`etha`** - a proposed devp2p capability for sharded history, advertised by a 10-bit bitmask (EIP-7801).
- **Portal network** - a set of DHT sub-networks over discv5 `TALKREQ` for history, state and beacon data; standalone use
  was given up in 2025.
- **content id** - a Portal piece of data's 256-bit position in the node-ID space, derived from its content key.
- **radius** - the XOR distance around its node ID within which a Portal node stores content.
- **uTP** - BitTorrent's reliable, congestion-controlled stream over UDP (BEP-29), used by Portal for large values.
- **bridge node** - a Portal node that injects new chain data read from a full node.

## Sources and further reading

Primary sources:

- `snap` protocol specification, current (snap/2), `execution/snap.md` in
  <https://github.com/ethereum/network-specs> - the synchronisation loop, reorg recovery and retention rules.
- snap/3 draft, <https://github.com/ethereum/network-specs/pull/341> - range requests limited to moving windows.
- snap/1 specification as of 2021,
  <https://github.com/ethereum/network-specs/blob/bc76b9809a30e6dc5c8dcda996273f0f9bcf7108/caps/snap.md> - the original
  algorithm, the healing description and the benchmark of Table 12.2.
- EIP-8189, snap/2, <https://eips.ethereum.org/EIPS/eip-8189> - BAL-based healing, rationale, rollout rules.
- EIP-7928, block-level access lists, <https://eips.ethereum.org/EIPS/eip-7928> - the BAL structure, sizes and retention.
- EIP-8159, eth/71, <https://eips.ethereum.org/EIPS/eip-8159> - BAL exchange on `eth`.
- EIP-4444, bound historical data, discussion at
  <https://ethereum-magicians.org/t/eip-4444-bound-historical-data-in-execution-clients/7450> - the case for expiry,
  `HISTORY_PRUNE_EPOCHS`, risks.
- EIP-7642, eth/69, <https://eips.ethereum.org/EIPS/eip-7642> - history ranges in `Status`, the 2025-05-01 decision.
- EIP-7801, `etha`, <https://eips.ethereum.org/EIPS/eip-7801> - sharded history on devp2p.
- Consensus specifications, `specs/bellatrix/optimistic-sync.md` and `specs/phase0/p2p-interface.md` /
  `specs/gloas/p2p-interface.md` (`compute_min_epochs_for_block_requests`), copies in `sources/raw/discord-discovery-sync/`
  and `sources/_clones/consensus-specs/`.
- Portal wire protocol and Execution History Network specifications, <https://github.com/ethereum/portal-network-specs>.
- e2store format specifications, <https://github.com/eth-clients/e2store-format-specs> - `era`, `era1`, `e2hs`, `ere`.

Posts, documentation and discussions:

- "Geth v1.10.0", <https://blog.ethereum.org/2021/03/03/geth-v1-10-0> - full and fast sync numbers, the 6.3-hour
  arithmetic, snap sync's launch, the comparison with warp sync.
- "Ask about Geth: Snapshot acceleration", <https://blog.ethereum.org/2020/07/17/ask-about-geth-snapshot-acceleration> -
  the flat snapshot that makes snap serving possible.
- Geth documentation, "Sync modes", <https://geth.ethereum.org/docs/fundamentals/sync-modes> - snap and full sync today,
  healing, the consensus client as the source of the target.
- Toni Wahrstätter, "Snap v2: Replacing Trie Healing with BALs",
  <https://ethresear.ch/t/snap-v2-replacing-trie-healing-with-bals/24333> - the problems of healing and the snap/2 design
  with numbers.
- go-ethereum issue #23191, <https://github.com/ethereum/go-ethereum/issues/23191> - a node healing for more than two
  weeks.
- Piper Merriam, "Merry-Go-Round sync", <https://ethresear.ch/t/merry-go-round-sync/7158> - the swarm alternative to snap.
- Piper Merriam, DHT and skip-graph experiment for chain data, <https://ethresear.ch/t/7337> - the beginning of Portal.
- "Finalized Chain History Portal subnetwork", <https://ethresear.ch/t/22658> - the 2025 history network for execution
  clients and its content-id function.
- Eth R&D Discord channels `#sync`, `#snap-sync`, `#chain-history`, `#history-expiry`, `#portal-dev`, `#el-networking`
  and `#block-access-lists` (`sources/discord/archive/`), summarised in `sources/notes/discord-discovery-sync.md` and
  `sources/notes/el-networking.md` - the decision history quoted in this chapter.

# Chapter 11. Transactions and blobs in the pool

> **In one paragraph.** A transaction is born in a wallet, but it is worth nothing until a block producer includes
> it, and nobody knows in advance who that producer will be. The execution-layer network solves this with a public
> pool of pending transactions, copied across thousands of nodes. Relaying a transaction costs nothing to its sender
> until it is included, so the pool is a distributed system that attackers use for free. This chapter explains every
> pool rule that exists for network reasons by the attack or cost it answers: admission limits, the price bump,
> "push to a few, announce to the rest", fetch scheduling, the separate blob pool, the dependence of PeerDAS on that
> pool, and the sparse blob pool of eth/72. It ends with private order flow, origin privacy, encrypted mempools and
> what multi-kilobyte post-quantum signatures do to all of this.

**You need:** Chapter 5 (push, pull and announce-and-request), Chapter 9 (RLPx connections), Chapter 10 (the messages
`Transactions`, `NewPooledTransactionHashes`, `GetPooledTransactions`, `GetCells` and their formats). **You will meet
again:** Chapter 13 (the Engine API and `getBlobs`), Chapter 16 (FOCIL inclusion lists), Chapter 23 (blob data on the
consensus layer), Chapter 24 (transaction-origin privacy), Chapter 39 (post-quantum transactions), Chapter 40 (data
availability after KZG).

## 11.1 The problem: a transaction must find an unknown block producer

Alice runs a wallet in Lisbon. She signs a transfer and hands it to the home node. The transfer must reach whoever
builds the next block, or the block after it. Alice does not know who that is. Since the Merge, the proposer of each
slot is known about one epoch ahead, but only as a validator index, not as an IP address; and in more than nine of
ten blocks the payload is built by an external builder that the proposer buys it from (Chapter 16). There is no
directory that maps "the producer of slot N" to a machine Alice can connect to, and the protocol tries hard to keep
it that way, because a known address is a target for denial of service (Chapter 24).

The devp2p specification states the answer in one sentence that has not changed since proof-of-work: "All nodes must
exchange pending transactions in order to relay them to miners, which will pick them for inclusion into the
blockchain." Each execution client keeps a **transaction pool** (also called the **mempool**): the local set of
transactions it has received and checked, but which are not yet in a block. Each node passes new pool entries to its
peers, so that within a second or two every node, and therefore every builder, has a copy. The network of pools is
one replicated data structure without an owner.

Today the pool has four kinds of reader:

- **Block builders** (and proposers that build locally) choose transactions from it.
- **Wallets and RPC providers** read it to estimate fees and to show pending transfers.
- **The consensus client** of every node reads blob data from it through the Engine API (`getBlobs`, Section 11.6).
  This reader appeared in 2024 and became critical with PeerDAS in December 2025.
- **Inclusion-list committees** of FOCIL (EIP-7805) would pick transactions from the public pool to force them into
  the next block (Chapter 16). FOCIL was scheduled for the Hegotá fork and was declined for it on 10 December 2026
  (ACDC #193), after its champions withdrew it; this reader now belongs to a later fork, if any.

Now look at the pool through the eyes of Mallory. A transaction pays a fee only if it is included in a block. Every
other step - signing, sending, relaying across 9,000 nodes, storing for hours, being replaced, being dropped - costs
Mallory nothing. The network spends upload bandwidth, memory, disk and CPU on each transaction, and it cannot charge
for any of it. This is the **free relay problem**, and it is the key to the whole chapter: every pool rule that
matters to the network exists to keep the work that one transaction can cause bounded by what that transaction
could, in the end, be made to pay.

> **Design decision: a public gossip pool instead of direct submission to block producers**
>
> - **The question.** How does a transaction reach the party that includes it? Decided implicitly in 2014-2015 with
>   the first `eth` protocol, and kept at the Merge (2022) and in every version since.
> - **The options.** (a) Gossip every transaction to every node, so that any producer has it. (b) Send transactions
>   directly to the known upcoming producers, as Solana's Gulf Stream forwards them to the scheduled leaders.
>   (c) Send them privately to a few builders or relays, outside the protocol.
> - **The choice and the reason.** (a). Direct forwarding needs the producer's network address to be known in
>   advance, which turns each producer into a denial-of-service target; the 2024 study by Heimbach et al. located
>   more than 15 % of validators with four listening nodes in three days even without such a path (Chapter 24).
>   Gossip also keeps the inclusion path permissionless: any node can submit, and any producer can include.
> - **If we had chosen differently.** With (b), inclusion would be faster (no multi-hop relay), and every node would
>   save the pool's gossip bandwidth, but the leader schedule would be an attack schedule, and Solana had to add QUIC
>   and stake-weighted quality of service after its 2022 outages to protect the leader path. Option (c) is what part
>   of the market did anyway: private order flow to builders "has partly recreated a leader-known path
>   off-protocol" (research notes, DR-4). Section 11.8 shows what that costs the public pool.
> - **Status.** Mainnet since 2015. FOCIL (declined for Hegotá on 10 December 2026) would, in a later fork, make the
>   public pool load-bearing for censorship resistance.

The rest of the chapter follows a transaction through the pool in the order a node meets the questions: should I
accept it (Section 11.2), may it replace another one (11.3), to whom do I send it and how (11.4), and what is
different for blobs (11.5-11.7). Then we look at what the pool reveals and hides (11.8-11.10).

## 11.2 Admission: which transactions a node agrees to hold

### 11.2.1 The checks every node makes

When the home node receives a transaction, from a wallet or from a peer, it checks it before it stores or relays
anything. The `eth` specification lists the minimum (`execution/eth.md` in `ethereum/network-specs`, formerly
`devp2p`, "Transaction Encoding and Validity"):

- the transaction type is known (a peer that sends an unknown type "SHOULD" be disconnected, EIP-2976, Chapter 10);
- the signature is valid, and the sender's address can be recovered from it;
- `gas-limit` covers the intrinsic gas of the transaction;
- the sender's balance covers `gas-limit * gas-price + value`;
- `nonce` is equal to or greater than the sender account's current nonce.

Each check removes a class of free spam. A transaction with a bad signature has no sender who could ever pay. A
transaction whose sender cannot cover its maximum cost can never be included. A transaction with a nonce below the
account nonce is already replaced by history. Note what these checks need: the recovered sender and a read of that
sender's account in the current state. Every pool rule below is per account, and the account is known only through
the signature. Section 11.11 returns to this.

The specification then adds a rule that surprises many engineers: "implementations must not disconnect peers for
sending invalid transactions, and should simply discard them instead. This is because the peer might be operating
under slightly different validation rules." A transaction that was valid when Carol relayed it can be invalid when
Bob checks it, because a block arrived in between, or because the two clients set different limits. Disconnecting
for this would cut honest links at every block. The price is that a peer cannot be punished for one bad transaction;
clients judge peers over longer periods instead (Section 11.4.5).

Frame transactions (EIP-8141, scheduled for Hegotá) will be stricter for one case. The current text of the EIP says
that a peer which supplies a provably invalid frame transaction payload must be disconnected, while a peer must not be
disconnected when a transaction only fails the local policy or the current state.

### 11.2.2 Size: why 128 KB, and why slots

The specification notes that "it is common practice to reject encoded transactions larger than 128 kB". Geth
implements this with **slots**: its legacy pool counts space in units of `txSlotSize = 32 * 1024` bytes, and a
transaction occupies ⌈size / 32 KiB⌉ slots, at most `txMaxSize = 4 * txSlotSize`, that is 128 KiB. The source
comment gives both reasons: slots are "DoS protection, ensuring that validating a new transaction remains a constant
operation", and "larger transactions are significantly harder and more expensive to propagate".

The default limits of Geth's legacy pool (master, 23 December 2026) are:

Table 11.1 - Geth legacy pool defaults that bound the network's exposure

| Parameter | Value | What it limits |
|---|---|---|
| `PriceLimit` | 1 wei | minimum tip for acceptance |
| `PriceBump` | 10 % | minimum fee increase for a replacement (Section 11.3) |
| `AccountSlots` | 16 slots | executable slots guaranteed per account |
| `GlobalSlots` | 4,096 + 1,024 = 5,120 slots | executable slots in total |
| `AccountQueue` | 64 slots | non-executable (gapped) slots per account |
| `GlobalQueue` | 1,024 slots | non-executable slots in total |
| `Lifetime` | 3 h | how long a stale non-executable account is kept |

The worst-case memory is easy to bound. If every executable entry were a full 32 KiB slot, the executable part would
hold 5,120 × 32 KiB = 163,840 KiB = 160 MiB, and the non-executable part 1,024 × 32 KiB = 32 MiB more, about
192 MiB in all. The point is not the exact figure but that a figure exists: no sequence of messages from
peers can make the pool grow without limit.

### 11.2.3 Nonce gaps

A transaction with nonce 7 cannot execute before the sender's transactions with nonces 5 and 6. A transaction whose
nonce is above the sender's next executable nonce has a **nonce gap**; clients keep such transactions in a separate
**queue** of non-executable entries, apart from the **pending** set that a builder could use now.

Why not reject gapped transactions? Because they arrive gapped all the time for innocent reasons. Alice may send
nonces 5, 6 and 7 within a second, and different peers may deliver them in a different order. Why not keep and relay
them like any other? Because a gapped transaction is the perfect free spam. Mallory funds one account, signs a
thousand transactions with nonces from 1,000 to 1,999, and never sends nonce 0. Each passes the balance check (it is
checked one by one), none can ever be included, and every node that relays them stores and forwards a thousand
useless objects.

Clients therefore keep gaps but do not spread them. Geth "never propagate[s] or announce[s] transactions which are
behind a nonce gap" (a Geth developer on Discord, October 2025). The specification leaves the policy open ("it is up
to implementations to determine how many 'future' transactions ... are valid, and to which degree 'nonce gaps' are
acceptable"), and asks announcers to err on the other side: "it is better to return more transactions than to have
a nonce gap in the pool."

> **Design decision: keep gapped transactions locally, but do not relay them**
>
> - **The question.** What should a node do with a transaction that cannot execute yet because an earlier nonce is
>   missing? Each client decides; there is no specification rule.
> - **The options.** (a) Reject it. (b) Keep it and relay it like any other. (c) Keep it in a bounded queue, never
>   relay it, and promote it when the gap closes (Geth's legacy pool). (d) Keep it in a memory-bounded layer evicted
>   oldest-first (Besu's "Sparse" layer, also used for blobs).
> - **The choice and the reason.** Geth chose (c) for normal transactions and, at first, (a) for blob transactions
>   (Section 11.5). Relaying gapped transactions would let one funded account load every node with transactions that
>   can never pay; rejecting them would break honest senders whose transactions arrive out of order.
> - **If we had chosen differently.** With (b), Mallory's thousand gapped transactions would cost about a thousand
>   times the relay work of one transaction, network-wide, for the price of one funded account. With (a) for normal
>   transactions, every reordering on the way - common, because each transaction takes its own path (Section 11.4.2)
>   - would drop a transaction and force the wallet to resend. The cost of (c) is that a gapped transaction travels
>   only after the gap closes, so out-of-order arrival slows propagation; this is the reason for EIP-8077 (Section
>   11.5.4).
> - **Status.** Mainnet, client policy (Geth, Besu differ). EIP-8077 (sender and nonce in announcements) was
>   declined for Hegotá on 17 December 2026 (ACDE #251).

### 11.2.4 When the pool is full

A full pool must decide who leaves. Geth's legacy pool evicts the cheapest transactions; a new transaction that pays
less than the cheapest one already held is "underpriced" and is refused. That rule alone opens a loop: Mallory's
peers can announce the same underpriced hashes again and again, and Bob's node would fetch the bodies again and again
only to refuse them. Geth's fetcher therefore remembers the hashes it dropped as underpriced
(`maxTxUnderpricedSetSize = 32768` hashes, for at most `maxTxUnderpricedTimeout = 5 min`) and does not request them
again. A similar cache of 32,768 recently included hashes stops the fetcher from downloading transactions that are
already on chain ("Approx 1MB for 30 minutes of transactions at 18 tps", says the source comment).

## 11.3 Replacement: the price bump

### 11.3.1 Why replacement must exist

Alice sends a transfer with a tip that was enough a minute ago. Then demand rises, and her transaction waits. She
needs a way to say "use this version instead". Ethereum's way is **replace-by-fee (RBF)**: she signs a new
transaction with the same sender and the same nonce and a higher fee. Only one transaction per (sender, nonce) can
ever be included, so the pool keeps only one of them, and replacement is also how a wallet cancels: it sends a
zero-value transfer to itself with the same nonce.

### 11.3.2 Why replacement must cost something

Every accepted replacement is a new transaction for the network: it has a new hash, and every node pushes or
announces it to its peers as if it had never seen the sender before. The cost is the cost of a full propagation. In
Chapter 10 a node with 50 peers spent 5,386 bytes of upload on one new 500-byte transaction (8 full copies plus 42
announcements). Take that as a rough per-node figure for the whole execution-layer network of about 9,500 nodes:

```text
one propagation of a 500-byte transaction
    ≈ 9,546 nodes × 5,386 bytes ≈ 51,400,000 bytes ≈ 51 MB of upload
```

This is our estimate, not a measurement; real peer counts and overlaps differ. Now suppose any fee increase, even
1 wei, were enough for a replacement. Mallory could replace one transaction ten times per second, and the network
would carry about 510 MB per second of replacements, while Mallory pays one fee, once, for whichever version is
finally included.

The **price bump** closes this. A replacement is accepted only if its fees exceed the old ones by a fixed percentage:
`PriceBump = 10` in Geth's legacy pool. Now each replacement multiplies the fee that the final version must pay:

```text
after n replacements, fee ≥ original fee × 1.1ⁿ
  n = 10:   1.1¹⁰  ≈ 2.6
  n = 50:   1.1⁵⁰  ≈ 117
  n = 100:  1.1¹⁰⁰ ≈ 13,800
```

The network's work grows linearly with n; Mallory's bill grows exponentially. A few honest replacements cost Alice
little (two bumps cost 21 % more), and a replacement storm becomes expensive quickly. This is the free relay problem
solved in the only currency the pool has: a promise of a higher fee if included.

### 11.3.3 The blob pool's 100 %

For blob transactions Geth's blob pool uses `PriceBump: 100`, with the comment "either have patience or be
aggressive, no mushy ground". A replacement must double the execution fee cap, the execution tip and the blob fee cap
(the code checks all three). The reason is size: a blob transaction carries up to six 128 KiB blobs, so one
replacement re-sends up to 768 KiB of blob data to every node that holds it. EIP-4844 itself recommends a milder rule,
"a 1.1x base fee per blob gas bump requirement to the mempool transaction replacement rules"; Geth went further. A
second cost of blob replacement is waste: the new version usually carries the same blobs, but the protocol has no way
to say so, so every node downloads them again. EIP-8094 ("eth/vhash") proposed to fetch blobs by versioned hash so
that unchanged blobs would not travel twice; it was Declined for Inclusion in Hegotá. The sparse blob pool's authors
list "RBF (replace-by-fee) impact" among their open points (Section 11.7).

> **Design decision: a percentage price bump for replacements**
>
> - **The question.** When may a pending transaction be replaced by another with the same sender and nonce? Each
>   client decides; Geth's 10 % dates from the proof-of-work era, its 100 % blob rule from Dencun (March 2024).
> - **The options.** (a) No replacement: first come, first kept. (b) Any higher fee replaces. (c) A fixed percentage
>   bump: 10 % for normal transactions; 10 % (EIP-4844's recommendation) or 100 % (Geth) for blob transactions.
> - **The choice and the reason.** (c). Each replacement costs the network a full propagation; a percentage bump
>   makes n replacements cost the sender a factor of 1.1ⁿ (or 2ⁿ for blobs) on the final fee, while one or two
>   honest bumps stay cheap.
> - **If we had chosen differently.** With (a), a transaction sent with a low fee during a fee spike could stay stuck
>   for hours, and its sender could do nothing but wait; wallets would have no cancel button. With (b), one account
>   could generate about 51 MB of network-wide upload per replacement (our estimate above) at no extra cost. With 10 %
>   instead of 100 % for blobs, a six-blob replacement storm would cost the sender 1.1ⁿ but the network 768 KiB per
>   node per step; 100 % is harsher on honest rollups that misjudge the blob fee, which is the price Geth accepted.
> - **Status.** Mainnet, client policy. Geth: 10 % (legacy pool), 100 % (blob pool), 23 December 2026.

## 11.4 Propagation: push to a few, announce to the rest

Chapter 10 described the messages: `Transactions` carries full transactions, `NewPooledTransactionHashes` carries
hashes (with types, sizes and, since eth/72, a cell mask), and `GetPooledTransactions`/`PooledTransactions` fetch
bodies by hash. It also told the history: eth/65 (2020) replaced "send everything to everybody" with a two-tier
scheme. Here we look at the scheme as a policy: why this split, how the few are chosen, which transactions are never
pushed, and how the receiver schedules its fetches.

### 11.4.1 The trade-off in numbers

The specification asks for full transactions to go to "a small, random fraction of connected peers", hashes to "all
other peers", and that a node "should never send a transaction back to a peer that it can determine already knows of
it". Geth uses ⌈√n⌉ of its n peers as the fraction. Why not push to everybody, or to nobody?

The simulator in `experiments/gossip-sim/` answers with one message spread over a model network of 2,000 nodes with
about 100 peers each, half of them home nodes (20 Mbit/s up) and half data-centre nodes. Its `sqrt-push` strategy is
the `eth` rule (full copy to about √100 = 10 random peers, announcement to the others, pull from the first
announcer); `announce-pull` sends only announcements to 8 peers and pulls everything; `flood` pushes to every peer.

> **Try it.** `cd experiments/gossip-sim && python gossip_sim.py compare --quick --seeds 5` (about two minutes).
> Lines for the 1 kB message (a typical transaction is smaller, a contract deployment larger), from the README:
>
> ```text
>  size        strategy  t50 s   +-sd  t95 s  t99 s  t100 s  reach%  dup mean  dup p95  amplif
>   1kB           flood  0.080  0.004  0.140  0.206   0.236   100.0     96.20   108.80   97.20
>   1kB            mesh  0.126  0.008  0.233  0.269   0.310   100.0      7.66    11.00    8.66
>   1kB   announce-pull  0.328  0.019  0.504  0.706   0.839   100.0      0.00     0.00    1.00
>   1kB       sqrt-push  0.107  0.005  0.206  0.250   0.298   100.0      9.85    16.00   10.85
> ```
>
> `amplif` is the total upload divided by (nodes × message size): 1.00 means every node received exactly one copy.
> These are outputs of a model, not measurements of Ethereum.

Read the table as three points on the duplicates-latency-robustness triangle:

- **Flooding** reaches every node in 0.236 s, but each node receives about 96 useless copies (amplification 97.2).
- **Pure announce-and-pull** is the bandwidth optimum (amplification 1.00), but every hop costs three link delays
  (announce, request, body), so it needs 0.839 s to reach every node: 2.8 times slower than `sqrt-push`.
- **`sqrt-push`** reaches every node in 0.298 s, close to flooding, at an amplification of 10.85: about one ninth of
  flooding's waste. The pushed copies race through the well-connected part of the network; the announcements reach
  the rest. This is how Geth pull request #29034 (2024) states the rationale: the √n push "ripples through well
  connected peers very fast and any degenerate part of the network is covered by announcements".

One correction is essential before we trust the bandwidth column. The simulator counts control messages but treats
them as free. In the `eth` protocol they are not free: one eth/68 announcement entry costs about 36 bytes (1 byte of
type, 2-3 bytes of size, 33 bytes of hash). A node that announces a transaction to 90 peers spends about 90 × 36 =
3,240 bytes, three times the 1 kB transaction itself. With announcements counted, the per-node upload for a 1 kB
transaction is roughly 10.85 kB + 3.2 kB ≈ 14 kB for `sqrt-push` and roughly 1 kB + 3.6 kB ≈ 4.6 kB for pure
announce-and-pull (about 100 announcements). The gap shrinks from 11 times to about 3 times. Bitcoin, which relays
transactions by announcement only, reports the same effect at full scale: "Half of the total bandwidth needed to
operate a Bitcoin node is currently used to just announce transactions" (Erlay paper, 2019).

For a 100 kB message the same simulator gives `sqrt-push` t100 = 0.577 s at amplification 10.89, and announce-pull
1.150 s at amplification 1.00. Now the announcements are negligible, and the 10 extra copies are 1 MB per node per
transaction. This is why large objects are announced only (Section 11.4.3).

> **Common mistake.** "√n push means the network carries √n copies per node." Each node pushes to √n peers, but many
> of those peers already have the transaction from somebody else, and every node also answers pulls. The simulator
> measures about 11 copies received per node with about 100 peers. The specification removes only the obvious
> duplicates: never send a transaction back to a peer that announced or sent it.

### 11.4.2 Which few: one path per sender

Until 2024 Geth chose the √n peers at random for each transaction. Alice's nonces 5, 6 and 7 therefore left her node
on three different sets of links and reached each remote node in an unpredictable order. Remember Section 11.2.3: a
node keeps a gapped transaction but does not relay it. Geth pull request #29034 (March 2024) describes the result:
random choice gave every peer "a sequence of nonce-gapped transactions", and "propagation will be choked from that
point onward".

The repair makes the choice deterministic per sender. For each transaction, Geth computes a score for each peer,

```text
score(peer) = siphash(key, self-ID || peer-ID || tx-sender)
```

sorts the peers by score and pushes to the first ⌈√n⌉ (`broadcastChoice` in `eth/handler.go`). The 16-byte `key` is
drawn at random when the node starts. All transactions of one sender now leave a given node on the same links, in
nonce order, so they tend to arrive in order everywhere. Different nodes, with different keys, choose different
peers, so the network as a whole still spreads each sender's traffic over random paths. Pull request #31714 ("eth:
stabilize tx relay peer selection", merged 2025-08-28) introduced this ranking. The rule before it pushed to a peer
when `hash mod d² < d`, with d = ⌊√n⌋, so a change of d reshuffled the whole set. Intermediate commits of the pull request
added hysteresis against that, but the merged code has none: the stability comes from the ranking itself. A peer that
connects or disconnects changes the chosen set by one or two members (`choosePeers`, `eth/handler.go` l.783-806 at
commit `6fe8b63d`, 2026-11-27).

> **Design decision: choose push peers per sender, not per transaction**
>
> - **The question.** Which ⌈√n⌉ peers receive a full copy of a transaction? Changed in Geth in March 2024 (PR
>   #29034).
> - **The options.** (a) A fresh random set per transaction (Geth before 2024). (b) A fixed set for all traffic.
>   (c) A set that is random per node but stable per sender (keyed hash of own ID, peer ID and sender address).
> - **The choice and the reason.** (c). Random choice per transaction reorders a sender's nonces on the way, and
>   nodes do not relay gapped transactions, so a burst from one account stalled. A per-sender path keeps the order;
>   the per-node random key keeps paths diverse across the network.
> - **If we had chosen differently.** With (a), every account that sends several transactions in a row - exchanges,
>   rollup batchers, bots - would see later nonces stall at nodes that missed an earlier one, until the slower
>   announce-and-fetch path filled the gap. With (b), one slow or malicious peer in the fixed set would delay all of a
>   node's pushes, and an observer in the set would see all of them first. Option (c) has its own side effect, which
>   the pull request does not discuss (our observation): a peer that is in Alice's node's push set for one of her
>   transactions is in it for all of them.
> - **Status.** Mainnet in Geth since 2024. A client choice; the specification only says "small, random fraction".

### 11.4.3 Large transactions are never pushed

Since pull request #27618 (June 2023), Geth pushes no transaction larger than `txMaxBroadcastSize = 4096` bytes, and
no blob transaction at all; both are only announced (`BroadcastTransactions` in `eth/handler.go`). The eth/68 size
field (Chapter 10) made this possible without a protocol change: the receiver knows from the announcement that the
transaction is large and plans its fetch.

The threshold follows from the numbers above. Pushing to ⌈√50⌉ = 8 peers sends 8 copies where about one is needed.
For a 200-byte transfer the 7 extra copies cost 1,400 bytes, less than 50 announcements; the push saves a round trip
at every hop, which is worth more. For a 4 KiB transaction the 7 extra copies cost 28 KiB per node, and for a
128 KiB transaction almost 900 KiB. Somewhere between, the duplicate bytes become more expensive than one extra round
trip per hop. Geth set the line at 4 KiB; the source gives no derivation for the exact value.

### 11.4.4 Fetch scheduling: the receiver's side

Announcements move work to the receiver. Bob's node now holds a list of hashes, each announced by one or more peers,
and must decide what to fetch, from whom, when, and how much at once. The specification says nothing about this; it
is the job of the **transaction fetcher**, a client component. Geth's (`eth/fetcher/tx_fetcher.go`) works in three
stages and keeps each hash in exactly one of them:

1. **Wait list.** A newly announced hash waits `txArriveTimeout = 500 ms`, because the full transaction may still
   arrive as a push from another peer, and a pull now would download it twice. Blob transactions skip this wait,
   because they are never pushed.
2. **Queue.** After the wait, hashes that have not arrived in full become candidates for a request to one of the
   peers that announced them.
3. **Fetching.** A peer that has no request in flight gets a request for queued hashes it announced: at most
   `maxTxRetrievals = 256` hashes and, by the announced sizes, at most `maxTxRetrievalSize = 128 KiB`. If the answer
   does not come within `txFetchTimeout = 5 s`, the missing hashes go back to the queue for another announcer.

Each limit answers an attack or a cost:

Table 11.2 - Geth fetcher limits and what each one answers

| Limit | Value | Attack or cost it answers |
|---|---|---|
| unique announced hashes per peer | `maxTxAnnounces` = 4,096 | a peer that floods announcements to fill Bob's memory |
| wait before pulling | `txArriveTimeout` = 500 ms | downloading the same transaction twice (push and pull) |
| requests in flight per peer | 1 | Bob always knows exactly what a reply is missing, and can reschedule it |
| hashes per request | `maxTxRetrievals` = 256 | "malicious announces which might cause us to request more data than we'd expect" |
| bytes per request | `maxTxRetrievalSize` = 128 KiB | "hogging a connection" (about one blob transaction at a time) |
| reply deadline | `txFetchTimeout` = 5 s | a peer that announces but never serves |
| recently refused hashes | 32,768 for 5 min | re-announcement of underpriced transactions (Section 11.2.4) |

The fetcher also relies on the response rules of Chapter 10: `PooledTransactions` keeps the request order and may
skip transactions, so Bob knows which hashes were not served. And Bob compares each delivered transaction with what
was announced: Geth keeps the announced type and size per hash and records a mismatch as a protocol violation of the
delivering peer (the `violation` field of a delivery).

> **Example.** Alice's node A in Lisbon pushes her 150-byte transfer at t = 0 to its push set, which contains Carol's
> node C (50 ms away), and announces it to Bob's node B (80 ms away), which is not in the set.
>
> ```text
> t =   0 ms  A pushes the transaction to C and announces the hash to B
> t =  50 ms  C receives and validates it (a few ms), pushes on, announces on
> t =  80 ms  B receives A's announcement; the hash enters B's wait list
> t ~ 110 ms  if B is in C's push set for Alice: the full transaction arrives,
>             the hash leaves the wait list, no request is ever sent
> t = 580 ms  otherwise the wait ends; B requests the hash from A
> t ~ 740 ms  the body arrives (one round trip of about 160 ms to A)
> ```
>
> On the second path B holds the transaction about 740 ms after Alice's push instead of about 110 ms. The 500 ms wait is the price of avoiding duplicate
> downloads, and it falls only on nodes that no push reached. Every newly announced hash enters the wait list, but
> blob transactions skip the wait: the fetcher dates their entry 500 ms in the past, "for blob transactions, skip the
> wait time since they are only announced" (`eth/fetcher/tx_fetcher.go` l.683-690 at commit `6fe8b63d`, 2026-11-27).
> Large non-blob transactions, which Geth also never pushes, still wait the full 500 ms.

On a new connection the two pools must be synchronised. Both peers announce their whole pool, in messages of up to
4,096 hashes (Chapter 10), and each side fetches what it lacks through the same fetcher.

### 11.4.5 Peers that announce but never deliver

The fetcher protects Bob against one bad request. It cannot tell him which peers are worth keeping. A peer that
announces everything quickly and serves slowly, or never delivers anything first, holds a connection slot that an
honest peer could use. Two Geth mechanisms address this.

- **Induced churn** (PR #31476, 2025). When a pool of connections (inbound or dialled) is full, Geth periodically
  drops a random peer, so that slots keep opening for new peers and an attacker cannot hold them forever.
- **CHAMP** (Geth v1.17.5, PR #34702, July 2026; described on ethresear.ch in September 2026). Random dropping also
  drops the best peers. CHAMP protects the top slice (about 10 %) of each pool in independent dimensions: a fast
  average of recently included transactions that the peer delivered first, and a slow average of finalized ones
  (about one day half-life). A third dimension, the peer's request latency among peers that deliver regularly, was
  merged into Geth's main branch on 21 December 2026 (PR #34771). At least 70 % of each pool stays droppable, and new
  peers are exempt for their first 10 minutes. Its author rejected a single combined score because "You have to pick the
  weights" and it "can overlook peers that are excellent along one axis". The anchor is the chain itself: a peer earns
  protection only for transactions that a block later included, which a Sybil peer cannot fake cheaply.

### 11.4.6 What Bitcoin does instead: set reconciliation

Bitcoin relays transactions with `inv` (hash), `getdata` and `tx`, without any push, and adds random (Poisson)
delays before announcing, against origin inference (Section 11.9). Its announcement cost led to **Erlay** (Naumenko
et al., 2019; BIP330, Draft): announce only to a few outbound peers, and periodically compute the difference between
two peers' sets of transaction IDs with a compact sketch (minisketch) whose size depends on the size of the
difference, not of the sets. This is **set reconciliation**. The paper reports that Erlay "reduces the bandwidth used
to announce transactions by 84%" and total bandwidth by 40 %, but the time to reach all nodes in simulation
"increases ... from 3.15s to 5.75s".

> **Design decision: flood hashes instead of reconciling sets**
>
> - **The question.** How should nodes learn which transactions their peers have? Ethereum chose per-transaction
>   hash announcements in eth/65 (2020) and kept them in every later version.
> - **The options.** (a) Hash announcements to every peer (Ethereum; Bitcoin before Erlay). (b) Low-fanout
>   announcements plus periodic set reconciliation (Erlay with minisketch, or rateless IBLTs).
> - **The choice and the reason.** (a). Ethereum's transactions compete for inclusion within a 12 s slot, builders
>   want them early, and the √n push already carries most small transactions without an announcement round trip.
>   Reconciliation saves bytes by batching, and batching means waiting. (The research notes record no explicit
>   Ethereum decision against Erlay; this is the reasoning they give.)
> - **If we had chosen differently.** With Erlay-like reconciliation, a node with about 100 peers would save most of
>   the 3 kB of announcements per small transaction computed above, but each transaction would reach the network
>   seconds later; Erlay's +2.6 s is more than a fifth of a slot. For data whose deadline is minutes rather than
>   seconds - pool synchronisation with a new peer, state sync - the trade would look better.
> - **Status.** Ethereum: hash announcements, Mainnet since eth/65 (2020). Erlay: BIP330 Draft; whether Bitcoin Core
>   enables it by default in 2026 was not checked.

## 11.5 Blob transactions: a pool of their own

### 11.5.1 What travels

A **blob transaction** (type 3, EIP-4844, mainnet since Dencun, 13 March 2024) carries up to six **blobs** of
131,072 bytes (128 KiB) each, which rollups use to publish their data. The blobs are not part of the execution block.
The block contains only the signed transaction body, which refers to each blob by a 32-byte **versioned hash**
(`0x01 || sha256(commitment)[1:]`). The blobs themselves travel next to the transaction in a **network wrapper**
(also called the sidecar) and are later carried by the consensus layer (Chapter 23).

The wrapper changed at Fusaka (Osaka, 3 December 2025), when EIP-7594 (PeerDAS) required senders to add a proof for
every cell. In the pool a type 3 transaction now travels as
`0x03 || rlp([tx_payload_body, wrapper_version, blobs, commitments, cell_proofs])`:

```mermaid
flowchart TD
    subgraph r1["the type byte, then the RLP list ..."]
        direction LR
        T["<b>type</b><br/>0x03"] ~~~ b["<b>tx_payload_body</b><br/>signed body"]
        b ~~~ v["<b>wrapper_version</b><br/>1 (since Osaka)"]
    end
    subgraph r2["... the RLP list, continued"]
        direction LR
        bl["<b>blobs</b><br/>128 KiB each"] ~~~ c["<b>commitments</b><br/>48 bytes per blob"]
        c ~~~ p["<b>cell_proofs</b><br/>128 × 48 bytes<br/>per blob"]
    end
    r1 ~~~ r2
```

Read the parts from left to right, first the upper row, then the lower row: the type byte and then the five fields
of the RLP list, in the order in which they are encoded.

Per blob that is 131,072 + 48 + 6,144 = 137,264 bytes. EIP-7594 also limits a transaction to six blobs, so the largest
blob transaction in a pool is about 6 × 137,264 = 823,584 bytes (about 804 KiB) plus its body; Geth's blob pool caps a
transaction at 1 MiB. The conversion is one-way: from the wrapper a node can build the block form, but from a block
nobody can recover the blobs. EIP-4844 calls this "only one-way convertibility". Section 11.6 explains why the cell
proofs are computed by the sender.

### 11.5.2 Never pushed

EIP-4844 forbids pushing blob transactions: they are only announced and then requested (Chapter 10, Section 10.5.4,
quotes the rule). Its "Mempool issues" section gives the reason, mempool denial of service: announce-only gives the
receiver control over "which and how many transactions to receive".

Apply the simulator's 100 kB amplification from Section 11.4.1 to a full six-blob transaction. With `sqrt-push`, a
node would receive about 10.9 copies: 10.9 × 804 KiB ≈ 8.6 MiB per node for data it needs once. With announce-only,
it receives about one copy and pays an extra round trip per hop, which costs little next to the 0.3 s that 804 KiB
alone needs on a home node's 20 Mbit/s uplink (823,584 × 8 / 20,000,000 ≈ 0.33 s).

> **Design decision: never broadcast blobs in full**
>
> - **The question.** How should blob transactions spread through the execution-layer pools? Decided in EIP-4844
>   (Dencun, March 2024).
> - **The options.** (a) Treat them like other transactions: push to √n peers, announce to the rest. (b) Announce
>   only; peers fetch when they want, one transaction at a time. (c) Keep blobs out of the public pool entirely and
>   send them only to builders.
> - **The choice and the reason.** (b). Blobs "must traverse the network the absolute minimum number of times"
>   (Geth's blob pool design comment); announcing lets every receiver throttle, choose its source and refuse.
> - **If we had chosen differently.** With (a), each node would receive about 8.6 MiB per six-blob transaction
>   instead of about 0.8 MiB (simulator amplification, our arithmetic); at Dencun's target of 3 blobs per block that
>   is the difference between about 0.3 Mbit/s and 3 Mbit/s of blob download per node. With (c), the consensus layer
>   could not reuse blobs that its own execution client already holds (Section 11.6), and every blob would cross the
>   consensus network inside the slot's critical path. Option (b)'s cost is an extra round trip per hop and the
>   out-of-order arrival problem of Section 11.5.4.
> - **Status.** Mainnet since Dencun (2024-03-13). eth/72 (Section 11.7) keeps the rule and goes further: blobs are
>   no longer fetched in full by most nodes.

### 11.5.3 Geth's blob pool: every rule an answer

Blob transactions differ from other transactions in size, in purpose and in the damage they can do, so Geth keeps
them in a separate **blob pool** (`core/txpool/blobpool`). Its design comment opens: "Blob transactions are special
snowflakes that are designed for a very specific purpose (rollups) and are expected to adhere to that specific use
case." Table 11.3 pairs its rules with the problems they answer.

Table 11.3 - Geth blob pool rules (master, 23 December 2026)

| Rule | Value | Problem it answers |
|---|---|---|
| stored on disk, not in memory | `Datacap` = 10 GiB / 4 = 2.5 GiB | blobs too large for memory; resend after restart ("the tx resend issue") |
| replacement bump | `PriceBump` = 100 % on fee cap, tip and blob fee cap | replacement storms re-shipping blobs (Section 11.3.3) |
| blob transactions per account | `maxTxsPerAccount` = 16 | "a private tx cancelling publicly propagated blobs" |
| blob and non-blob transactions | an account with blob transactions cannot also have normal ones pending | cheap cancellation of blobs by a normal transaction |
| nonce gaps | originally refused; since 2026 a reorder buffer of 1 min and 128 entries | free spam; but out-of-order arrival (Section 11.5.4) |
| announce only near-includable transactions | `announceThreshold` = -1 (eviction priority) | the pool is not "storage for limit orders below market" |
| keep blobs of included transactions | "limbo" store until finality | blobs cannot be recovered from blocks after a reorg |
| zero-blob type 3 transactions | refused | they break the pool's low-churn assumptions |

Two rows deserve the arithmetic.

**Cancellation.** Suppose there were no per-account cap and no exclusion of normal transactions. Mallory announces 16
blob transactions with six blobs each from one account, with nonces 0 to 15. Every node fetches 96 blobs:
96 × 131,072 = 12,582,912 bytes, 12 MiB. Across about 9,500 execution nodes that is about 120 GB of download. Then
Mallory sends a cheap normal transaction with nonce 0 privately to a builder. When it is included, all 16 blob
transactions become invalid at once, and Mallory has paid one small fee for 120 GB of network work. The design
comment calls this "a huge DoS vector" and notes that a block may contain such a transaction even if the pool refuses
it ("malicious miner or flashbotter"). The cap of 16 bounds the damage per account, and the exclusion rule removes
the cheap path through the public pool.

**Capacity.** 2.5 GiB holds about 2,684,354,560 / 137,264 ≈ 19,500 blobs with their proofs. At the BPO2 maximum of
21 blobs per block (mainnet since January 2026), that is about 930 full blocks, roughly 3 hours of blob space. When
the pool is full, Geth evicts by a priority that approximates time: fees move by at most a factor of 1.125 per block
for the base fee and about 1.17 for the blob fee, so it counts "jumps" on a logarithmic scale,

```text
jumps        = floor(log1.125(tx fee cap) - log1.125(base fee))
blobfeeJumps = floor(log1.17(tx blob fee cap) - log1.17(blob fee))
priority     = min(jumps, blobfeeJumps, 0)
```

A transaction with a fee cap of 5 gwei when the base fee is 10 gwei has jumps = floor(-0.693 / 0.1178) = floor(-5.9)
= -6: the base fee must fall for about six blocks at the maximum rate before it can execute. Any transaction that can
execute now gets priority 0; a higher fee cap buys no extra protection, which "could enable pool wars". Eviction then
removes the highest nonce of the account with the lowest priority, never the lowest nonce, so that eviction never
creates a gap.

### 11.5.4 Fetching blobs, and the order problem

The fetcher's 128 KiB request limit means about one blob transaction per request per peer. Bob's node therefore
fetches the blob transactions of one rollup batcher from several peers in parallel, and they complete in any order.
With gapped blob transactions refused, nonce 8 arriving before nonce 7 was dropped. A Geth developer
summarised the problem in October 2025: "when pulling from multiple sources, blob transactions can easily arrive
out-of-order." Geth added the small reorder buffer of Table 11.3 (`gappedLifetime` = 1 min, `maxGapped` = 128); Besu
keeps gapped transactions, including blobs, in a memory-bounded layer that evicts the oldest first.

EIP-8077 (Draft; declined for Hegotá on 17 December 2026) proposes a protocol answer: each announcement entry would also
carry the sender address (`txsource: B_20`) and the nonce. A fetcher could then request nonce 7 before nonce 8 and
avoid gaps entirely, which matters more as nodes start holding only part of the data (Section 11.7). Its author:
"I feel we are already suffering from having only limited info when scheduling pulls, and this will get much worse
as we scale mempool capacity and nodes start to have partial views." The EIP names the risks itself: announced
metadata is unverified until the transaction is fetched (a mismatch is a protocol violation), and a node must not
answer announcements by reading each sender's nonce from state, which an attacker could turn into a state-read
amplification. In the queue of drafts of Chapter 10 (eth/73 to eth/76, Section 10.13) this proposal has no version
number yet ("eth/XX").

## 11.6 What PeerDAS changed: the pool feeds the consensus layer

### 11.6.1 Two copies of the same data

Blob data travels twice. First, before any block, as transactions through the execution-layer pools. Second, inside
slot N, from the block's proposer through the consensus-layer network: as blob sidecars after Dencun, and since Fusaka
as erasure-coded **columns** of PeerDAS, where each consensus node keeps and checks only some of the 128 columns
(Chapter 23 tells this second journey). In the first design the two copies were independent: the consensus client
waited for the sidecars from gossip even when its own execution client had every blob on disk.

The **`getBlobs`** Engine API method joins the two. When the consensus client sees a valid block (or column) that
commits to blobs, it asks its execution client for those blobs by versioned hash, and uses what comes back as if it
had arrived from gossip. The versions record what the consensus layer needed at each step (Chapter 13 has the calls):

Table 11.4 - `engine_getBlobs` versions

| Version | Fork | Returns | Status (December 2026) |
|---|---|---|---|
| V1 | Cancun (2024) | blob and its single KZG proof, or `null`, per hash | Mainnet |
| V2 | Osaka (Fusaka, 2025) | blob and its 128 cell proofs; all-or-nothing: `null` if any blob is missing | Mainnet |
| V3 | Osaka document | partial: `null` only at missing positions | specified; partly implemented by consensus clients |
| V4 | Amsterdam document | only the requested cells (`indices_bitarray`), `null` per missing cell | specified for the sparse blob pool; few consensus clients |

Geth also added `engine_hasBlobs` (May 2026), which reports presence only and can be answered from memory.

### 11.6.2 How often the pool already has the blobs

Measurements by ProbeLab in 2025 show why this works. Over 1-15 March 2025, 81.91 % of the blobs included in blocks
had been public in the mempool before their slot started, 4.12 % appeared only after the slot started, and 14.5 % were
never public. In May 2025, `getBlobsV1` calls on a home machine returned all blobs of the block within 100 ms in
76.6 % of cases; in the remaining 23.4 %, 98 % lacked exactly one blob. Distributed blob publishing builds on this
(consensus-specs PR #4183): a consensus node that gets all of a block's blobs from its execution client converts them
into columns and publishes them itself. A proposer on a weak uplink then does not need to upload every column; in the
words of one researcher, "the block builder doesn't even have to send out the blobs, just the block".

So the public pool now does consensus work. It moves most blob bytes **ahead of time**, spread over the seconds and
minutes before a block, instead of inside the few seconds after it. A block whose blobs were all public reaches
data-availability completion faster, and a node whose execution pool missed one blob must wait for columns from the
consensus network. With `getBlobsV2` (all-or-nothing) one private blob makes the whole local copy useless for that
block, which is one reason for V3, V4 and partial messages (Chapter 23). The dependence also adds latency to the
consensus forwarding path: client teams measured `getBlobsV3` at 100-500 ms on devnets, against about 1 ms in an
in-memory benchmark, because "GetBlobsV3/V4 always hit the disk"; `hasBlobs` exists to answer "what do I have"
without that read.

### 11.6.3 Who computes the cell proofs

PeerDAS needs a KZG proof for each of the 128 cells of each extended blob, so that any node can check one cell
against the blob's commitment without the rest of the blob (Chapter 2). EIP-7594 makes the transaction sender compute
them: "computing the cell proofs for a blob is an expensive operation, which a block producer would have to repeat for
many blobs. Since proof verification is much cheaper than proof computation, and the proof size is negligible compared
to cell size, we instead require blob transaction senders to compute the proofs themselves."

> **Design decision: the sender computes the cell proofs and ships them in the pool**
>
> - **The question.** Who computes the 128 KZG cell proofs per blob that PeerDAS needs, and when? Decided for Fusaka
>   (EIP-7594; proposed as the "mempool change" in February 2025, mainnet 3 December 2025).
> - **The options.** (a) The block producer computes all proofs when it builds the block. (b) The sender computes
>   them before submission; they travel in the pool wrapper (`wrapper_version` = 1, 128 proofs per blob).
> - **The choice and the reason.** (b). Proof computation is expensive and verification cheap; option (a) would put
>   the expensive step on the builder's critical path for every blob of every block, while (b) spreads it over many
>   senders, ahead of time.
> - **If we had chosen differently.** With (a), a builder with 21 blobs would compute 21 × 128 = 2,688 proofs inside
>   the slot, and the cost would grow with every blob-count increase; the pool would stay 6,144 bytes per blob
>   smaller (128 × 48 bytes, about 4.7 % of a blob). With (b), every pool node verifies proofs it did not compute (a
>   measurement from February 2025: about 600 ms on one thread or 56 ms on 16 threads for 64 blobs), and transactions
>   signed in the old format stopped propagating at the fork.
> - **Status.** Mainnet since Fusaka (2025-12-03).

The new problem appeared with the next blob increases. On the consensus layer each node downloads only its columns.
In the execution-layer pool every node still fetches every blob in full. EIP-8070 reports that on Fusaka devnet 5,
"the average bandwidth consumption of the EL is ~4-5x that of the CL", dominated by the blob pool.

## 11.7 The sparse blob pool (EIP-8070)

### 11.7.1 The design

The **sparse blob pool** brings sampling into the execution layer. Chapter 10 gave the eth/72 wire format: a 128-bit
cell mask in announcements, `PooledTransactions` without blobs, and `GetCells`/`Cells`. Here is the behaviour. For
each newly announced blob transaction, the node draws a role:

- With probability p (EIP-8070: p = 0.15; the devp2p text: any local p ≥ `MIN_P` = 0.15) it is a **provider**: it
  fetches the transaction and all cells from a peer that announced full availability, checks them, and re-announces
  the transaction with an all-ones mask.
- Otherwise it is a **sampler**: it fetches only the transaction (body, commitments and cell proofs), waits until at
  least `AVAILABILITY_THRESHOLD` = 2 distinct peers have announced full availability, and then fetches only the
  cells of its consensus client's **custody columns**. When it asks a provider, it adds `C_extra` = 1 random column,
  the **sampling noise**.

The custody columns are the same ones the node's consensus client must hold under PeerDAS: at least 4 of 128 for a
node without validators (`CUSTODY_REQUIREMENT`), which still samples 8 per slot, and at least 8 for a node with
validators attached (`VALIDATOR_CUSTODY_REQUIREMENT`). The EIP's arithmetic uses 8. The consensus client tells the execution client its custody set in a new `custodyColumns` field of
`engine_forkchoiceUpdatedV4`, and reads the cells back with `engine_getBlobsV4`. This alignment is the core idea: the
execution pool pre-fetches exactly the cells the consensus client will need, so `getBlobs` stays useful, while the
node downloads about one eighth of the data for most transactions.

Two kinds of node behave differently. A block builder "SHOULD permanently act in eager mode", p = 1 for every blob
transaction it intends to include, because it must hold full blobs to build a block. The EIP advises against
switching to eager mode only 2-3 slots before building, because the change of behaviour would reveal the builder and
invite denial of service. **Supernodes** (nodes that custody all columns) spread their requests over samplers and
providers and rebuild blobs from 64 columns.

### 11.7.2 The numbers

**Bandwidth.** A sampler with 8 custody columns fetches 8 cells of 2,048 bytes per blob, 16 KiB of 128 KiB, so one
eighth. The EIP's average:

```text
0.15 × 1  +  0.85 × 1/8  =  0.15 + 0.106  ≈  0.26 of the full pool   ("~4x reduction")
with the noise column:  0.15 + 0.85 × 9/64  ≈  0.27
```

**Reliability.** With D = 50 peers ("Geth's default"), the number of providers among them is binomial:

```text
P(no provider among 50 peers) = 0.85⁵⁰ = e^(50 × ln 0.85) = e^(-8.13) ≈ 0.0003  (EIP: 0.000296)
P(at least 3 providers)       = 0.985811                                (EIP table)
```

Even if three providers all refuse, the other 47 peers are samplers with 8 random columns each. The EIP's table gives
124.3 distinct columns on average; our own calculation with independent random columns, 128 × (1 - (120/128)⁴⁷), gives
about 122. Either way any 64 are enough to rebuild a blob, so the EIP computes a rebuild probability above 99.99 %.

> **Example.** The home node in Lisbon at the BPO2 maximum of 21 blobs in every block (a worst case; mainnet usage
> was below 5 blobs per block in October 2026). Full pool: 21 × 131,072 = 2,752,512 bytes per 12 s, about
> 1.8 Mbit/s of unique blob download, before any duplicates or proofs. Sparse pool: × 0.26, about 0.5 Mbit/s. At a
> devnet-scale 72 blobs per block: about 6.3 Mbit/s against about 1.6 Mbit/s. These are our derivations from the
> EIP's ratio, not measurements; the upload that a node spends serving peers comes on top.

### 11.7.3 The attacks, and the answers

The pool now trusts announcements of availability, and Mallory can lie. EIP-8070's threat model and the client
discussion list these cases:

- **Partial disclosure.** A sender publishes a transaction but only part of its blob data, so the transaction can
  never be included but still occupies pools. Providers fetch everything, so a fraction p of nodes detects it.
- **Fake provider.** A peer announces full availability but stores only the few predictable columns that a victim
  will request. Sampling noise answers this: the extra random column costs "~12KiB" per request (six blobs × 2 KiB
  plus proofs), and a peer that repeatedly fails to serve it is disconnected.
- **Selective withholding and eclipse.** Peers withhold the blobs of one rollup, or surround a victim and serve only
  partial data. The answers are a large, diverse peer set and rotation of connections (Section 11.4.5). A forum
  participant objected in January 2026 that noise does not help if attackers "act normally to eclipse a node then
  not serve more than 50 percent of a blob"; the EIP does not claim to solve eclipse.
- **Free riders.** A peer requests full blobs far more often than p = 0.15 would explain and never announces. Nodes
  "MAY" disconnect peers that exceed a local fairness heuristic.
- **Pool poisoning** (a scenario analysed by a client developer in 2026). Mallory connects k = 2-4 peers to Bob's
  node and signals availability of blob transaction A0 only to Bob. If Bob samples (probability 0.85), Mallory's
  peers serve his cells; Bob's announcements of A0 are not backed by providers anywhere else, so A0 never spreads,
  and later nonces A1, A2 ... are gapped everywhere except at Bob. Bob holds transactions that will never be
  included, and cannot tell which peers misled him. Geth's cap of 16 blob transactions per account bounds the damage
  per account; Geth also caps the bytes of "blocked" transactions (an account whose lowest-nonce transaction is only
  partially held) at `BlockedRatio` = 0.5 of the pool, and the client team considers random full-fetch checks of old
  partial transactions and peer scores based on inclusion.

The authors decided against any normative peer score: "we deemed this approach brittle and dropped the feature ...
such mechanism would strongly encode assumptions and confine the system to conform to some modellic behaviour". Each
client chooses its own heuristics.

> **Design decision: sample blobs in the pool instead of replicating them fully**
>
> - **The question.** How can the execution-layer pool keep up with blob-count increases, now that it uses 4-5 times
>   the bandwidth of the consensus layer on devnets? Proposed October 2025 (EIP-8070), Last Call until 2026-11-01.
> - **The options.** (a) Keep full replication. (b) Shard the pool: assign transactions or blobs to subsets of nodes
>   (the "vertical" design, sharded blob mempools, blob tickets). (c) Blob streaming with a ticketed lane, or blobs
>   fetched by versioned hash (EIP-8094). (d) Probabilistic providers and custody-aligned samplers in the existing
>   unstructured pool (EIP-8070).
> - **The choice and the reason.** (d). It "preserves the unstructured, stochastic nature of the current blobpool
>   rather than introducing complex sharding architectures", and "preserves the CL's ability to satisfy its own
>   sampling needs with the pre-propagated data in the EL blobpool" (EIP-8070). Geth's statement: it cuts bandwidth
>   "for non-proposer nodes while preserving the current role of the blobpool".
> - **If we had chosen differently.** With (a), the home node would need about 1.8 Mbit/s of blob download at 21 blobs
>   per block and about 6.3 Mbit/s at 72 (our arithmetic above), before duplicates, competing with block and
>   attestation traffic. With (b), each node would hold a deterministic share; sharding can save more than 4 times,
>   but an attacker who knows the assignment can target the few holders of a shard, and the shards would not match the
>   consensus custody columns, so `getBlobs` would lose its value. Option (d) saves "only" about 4 times, adds the
>   attacks above, and needs new Engine API fields that were still disputed in August 2026.
> - **Status.** Devnet (Glamsterdam devnets; optional on devnet 7). devp2p text merged 2026-07-02, Geth implementation
>   merged 2026-07-15. On 23 December 2026 Nethermind offers eth/72 on its main branch when its blob pool is enabled,
>   reth only behind the flag `--eth.v72`, Besu serves and fetches cells without advertising eth/72, and Erigon has no
>   eth/72. EIP-8070 is in Last Call (its deadline, 2026-11-01, has passed) and listed among Glamsterdam's networking
>   EIPs, not scheduled as a fork requirement. Glamsterdam is scheduled on mainnet for 26 January 2027. On
>   the consensus side, a search of the main branches on 23 December finds `getBlobsV4` in Lighthouse, Nimbus and
>   Lodestar, and not in Prysm; for Teku and Grandine the search gave no clear answer. Open: the effect of
>   replace-by-fee and the split on the request-ID layout of `GetCells` (Chapter 10).

### 11.7.4 One step further: per-transaction cell requests

A sampler's request applies one mask to all transactions it lists. After partial responses, different transactions
can miss different cells, and the node must send several requests. EIP-8408 (Draft, created 2026-09-01, merged
2026-10-21), the draft that holds the number eth/73 (Section 10.13 gives its format and its own weak evidence of need), would add a table
of masks with one index byte per transaction. For the pool it has a privacy cost: per-transaction masks "reveal more
information about a requester's missing data".

## 11.8 Private order flow and what it does to the public pool

The public pool shows every pending transaction to everybody, including to searchers who profit from front-running
or "sandwiching" it. EIP-8184's authors put it bluntly: "Transaction ordering power has, in practice, made the public
mempool unusable for a large share of economically meaningful transactions on Ethereum." Users and wallets responded
with **private order flow**: transactions sent directly to builders, relays or order-flow auctions, which never enter
the public pool. In the 2026 ethPandaOps measurement window, 95 % of blocks were MEV-Boost blocks, built by external
builders that can include such transactions. For blobs, ProbeLab found 14.5 % of included blobs never public (March
2025).

For the network this has five consequences:

1. **Blocks contain transactions the pool never saw.** For normal transactions this only means that the pool's view
   of "what is pending" is incomplete. It is also why Bitcoin-style compact blocks, which rebuild a block from the
   receiver's mempool, would help Ethereum less (Chapter 5).
2. **Private blobs break the ahead-of-time path.** A blob that was never public cannot be served by `getBlobs`; the
   consensus client must wait for columns inside the slot (Section 11.6). The Geth blob pool notes the other side:
   "Blobs can arrive via flashbots", so `engine_newPayload` must hand such blobs to the execution client, which keeps
   them in its limbo store until finality for reorgs.
3. **Private cancellations hit the public pool.** A transaction sent privately with the same nonce can invalidate
   public blob transactions after every node fetched them (Section 11.5.3). The pool cannot see this coming; it can
   only bound the exposure per account.
4. **The public pool's job narrows.** It remains the permissionless entry point, the source for local builders and
   for fee estimation, and the ahead-of-time carrier of public blobs.
5. **Censorship resistance comes to depend on it.** FOCIL (EIP-7805) lets a committee of 16 validators per slot each
   publish an inclusion list of at most 8 KiB of transactions taken from their view of the public pool, and the
   next block must include them (Chapter 16). A transaction that the public pool never carries cannot be protected
   this way. EIP-8184 says so: FOCIL "relies on open propagation", so "it cannot provide CR for transactions subject
   to MEV extraction". FOCIL was scheduled for Hegotá, but its champions withdrew it on 3 December 2026, and the core
   developers declined it for that fork on 10 December (ACDC #193). It could only return in a later fork; the
   dependence on the public pool would come with it.

## 11.9 Origin privacy

The pool reveals what a transaction says by design. It should not reveal who sent it: the link between an account and
the IP address of the node where its transactions first appear. Nothing in the `eth` protocol protects that link. A
node that originates a transaction pushes it immediately to ⌈√n⌉ peers and announces it to the others; it adds no
random delay, and the specification contains no rule against origin inference. An observer that connects to many
nodes and records which node offered each transaction first can guess the origin (a "first-spy" estimate); the more
nodes it watches, the better the guess. Chapter 24 treats these attacks and their measurement.

Bitcoin's defences show the menu. Bitcoin Core delays announcements by random (Poisson) intervals, on average about
2 s on outbound and 5 s on inbound links before Erlay (Erlay paper), so that the first announcement is less likely to
come from the origin. BIP324 encrypts connections because a "global passive attacker eavesdropping on all Bitcoin P2P
connections can trivially identify the source and timing of a transaction". Dandelion-style routing (send a
transaction along a random path for a few hops before normal diffusion), Tor and mixnets were proposed for Ethereum
and did not ship (Chapter 24). Ethereum's 12 s slots make multi-second delays costly for exactly the reason of
Section 11.4.6.

In practice, Ethereum users who want privacy of origin either send through an RPC provider, which then learns the
link instead, or use private order flow, which moves the trust to a builder. The post-quantum transition changes none
of this: origin inference uses timing, not cryptography.

## 11.10 Encrypted mempools in one page

Private order flow hides content from the public by trusting a builder. An **encrypted mempool** tries to hide
content from everybody, including builders, until the order of the block is fixed, while keeping the public,
permissionless path. The generic recipe has three steps: the sender encrypts the transaction; builders commit to
including the ciphertexts without being able to read them; a decryption key is released only after that commitment,
and the transactions execute in the committed order. Front-running needs content before ordering, so it fails.

The design problem is in the details. Who holds the key? Who pays for a ciphertext that turns out to be invalid when
decrypted? How large are ciphertexts and keys? EIP-8184, **LUCID** (Elowsson, Florentine, Ma; Draft, 2026-03-04),
is the current Ethereum proposal. Its **sealed transactions** consist of a signed ticket that charges the sender and
names a **key publisher**, plus a ciphertext envelope that decrypts to the real transaction. Sealed transactions ride
in FOCIL inclusion lists (at most `MAX_ST_COMMITS_PER_IL` = 2 commitments per list and `MAX_STS_PER_BUNDLE` = 64 per
bundle); the builder commits to their hashes in its bid; key publishers release keys only after the proposer has chosen
the bid; the decrypted transactions execute in the next block. LUCID deliberately enshrines no encryption scheme,
because "no known construction fully satisfies" the list of requirements: "a silent setup with small public keys,
non-interactive decryption, no trusted setup, practical ciphertext sizes, CCA2 security, and a credible path to
quantum safety".

Note how LUCID answers the free relay problem of Section 11.1. A node cannot read an encrypted transaction, so it
cannot check its fee, nonce or balance. The signed ticket restores what the pool needs: a sender who can be charged
whether or not the content is valid. For the network, sealed transactions are new gossip objects with their own size
limits and validation rules. Status: **Proposed** (Draft EIP, requires EIP-7805, which was declined for Hegotá on 10
December 2026); the strawmap places encrypted mempools in the longer term, and a Discord channel
("Encrypt The Mempool") follows the work.

## 11.11 What changes in the post-quantum era

Every per-account rule of this chapter - the per-account slots, the nonce queue, the 16-transaction blob cap, the
per-sender choice of push peers - starts with recovering the sender from an ECDSA signature on secp256k1. Shor's
algorithm breaks that signature (Chapter 25). The replacement under discussion is account abstraction: frame
transactions (EIP-8141, type 6, scheduled for Hegotá). Until 5 December 2026 they carried a list of signatures in
several schemes. Since then the text of EIP-8141 has `PROOF` frames that protocol verifiers check. One verifier serves
the hash-based scheme leanSPHINCS, at 23,500 gas. That signature is 6,772 bytes with a 40-byte public key (state of 22
December 2026; the scheme is under audit). Chapter 39 treats the choice. Here we only look at what the size does to
the pool.

- **Propagation.** A single-signature transaction becomes larger than 4,096 bytes, so under today's Geth policy every
  such transaction would be announced only, with the 500 ms wait and a round trip per hop (Section 11.4.4), and the
  announcement overhead would become small next to the body.
- **Upload.** Without aggregation, a node uploads each transaction about once on average. At 15 transactions per
  second: 15 × 6,772 bytes = 101,580 bytes/s ≈ 0.8 Mbit/s of signatures alone. A simulation published on 2026-11-18
  (Kiraly, 1,000 nodes, 6 peers, 25 Mbit/s uplinks) found about 1 Mbit/s with the 7,740-byte signatures of that time,
  which fits the same formula (0.93 Mbit/s).
- **Validation.** Hash-based signatures are cheap to verify but large; EIP-8141 bounds the work a pool node spends per
  transaction (`MAX_VERIFY_GAS`, 100,000 gas; the price of the bytes does not count since 18 December 2026). Since 21
  December the public pool relays only frame transactions whose sender pays for itself and whose proofs the protocol
  verifies natively, at most one pending per sender (Section 39.3.3). An open pull request (#12644) would raise the
  bound, because post-quantum verifiers in the EVM need 101,000-223,000 gas. Every increase is extra unpaid work for a
  pool node per invalid transaction.
- **Aggregation in the pool.** EIP-8288 (Draft) proposes that pool nodes aggregate signatures into a recursive STARK
  proof (224-262 KiB in the simulation) about once per second, and forward transactions without signatures plus the
  proof. The simulation found that pushing proofs costs 11-13 Mbit/s of upload per node at 6 peers "regardless of
  load", and an announce-and-fetch design for proofs 7.9-8.1 Mbit/s at 15 transactions per second. The pool would
  become a proving network, and EIP-8437 (the eth/75 draft, merged 2026-11-23, Section 10.13) would add messages to announce and fetch
  the proofs: once more, a large object leaves the push path.
- **Blobs.** KZG commitments and cell proofs use pairings and are not post-quantum. EIP-8479 (Draft, unmerged pull
  request) would replace the 48-byte cell proof by a 224-byte Merkle authentication path (7 × 32 bytes) in `Cells`
  responses, in a provisional eth/76; its current text leaves the paths out when at least 64 cells per blob are
  returned, because the receiver can then rebuild the blob and check it. A second draft, EIP-8518 (pull request #12713),
  also claimed eth/76 until its author closed it on 2026-11-30; EIP-8479 is now the only candidate (Section 10.13).
  Chapter 40 treats data availability after KZG.

## Summary

- The transaction pool exists because a transaction must reach a block producer whose identity and address nobody
  knows in advance; gossip to every node keeps the path permissionless and the producer's address hidden.
- Relay is free for the sender until inclusion, so every network-relevant pool rule bounds the work one transaction
  can cause: validity checks, size slots, per-account limits, non-relay of gapped transactions, and eviction.
- A percentage price bump (10 % for normal transactions, 100 % in Geth's blob pool) makes n replacements cost the
  sender a factor of 1.1ⁿ or 2ⁿ, while each replacement costs the network a full propagation.
- "Push to √n, announce to the rest" sits between flooding and pure pull: in the gossip simulator it reaches all nodes
  almost as fast as flooding (0.30 s against 0.24 s) with a ninth of its duplicates, while pure pull is 2.8 times
  slower; real announcements are not free and cost about 36 bytes per peer.
- Geth chooses push peers per sender, so that one account's nonces arrive in order, and never pushes transactions over
  4,096 bytes or blob transactions; its fetcher waits 500 ms for a push, keeps one request per peer and caps requests
  at 256 hashes and 128 KiB.
- Blob transactions are announce-only and live in a separate, disk-backed pool whose rules (100 % bump, 16 per
  account, no mixing with normal transactions, announcement only when nearly includable) answer cancellation and
  replacement attacks that would otherwise cost the network gigabytes for one small fee.
- Since PeerDAS the consensus layer reads blobs from the execution pool through `getBlobs`, so the pool carries most
  blob data ahead of time; senders compute the 128 cell proofs per blob so that builders do not.
- The sparse blob pool (EIP-8070, eth/72; Devnet on 23 December 2026) makes each node a provider with probability 0.15
  and otherwise fetch only its consensus custody cells plus one random column, cutting blob bandwidth to about a
  quarter.
- Private order flow removes transactions and blobs from the public pool, which weakens `getBlobs` and would weaken
  FOCIL (declined for Hegotá); encrypted mempools such as LUCID (Draft) try to restore a public path for sensitive
  transactions.
- Post-quantum signatures of several kilobytes push every transaction onto the announce-only path, and in-pool proof
  aggregation would turn the pool into a proving network with a standing upload of several Mbit/s.

## Check yourself

1. Why does the specification forbid disconnecting a peer that sends an invalid transaction, and what does a client
   do instead to deal with bad peers?
2. Mallory replaces a transaction 30 times. By what factor must the final fee exceed the first one in Geth's legacy
   pool, and in its blob pool?
3. Why would random per-transaction choice of push peers slow down a rollup batcher that sends ten transactions in a
   row? Which pool rule turns reordering into a stall?
4. The gossip simulator says `sqrt-push` has amplification 10.85 and announce-pull 1.00 for a 1 kB message. Why is
   the real bandwidth ratio closer to 3 than to 11?
5. Compute the network-wide download caused by Mallory's cancellation attack with 10 blob transactions of 4 blobs each,
   for 9,500 nodes, if the pool had no per-account defences.
6. In the sparse blob pool, what does the sampling-noise column protect against, and why would custody columns alone
   not be enough?
7. With p = 0.10 instead of 0.15 and 50 peers, what is the probability that a node has no provider among its peers?
   What is the average bandwidth relative to the full pool (ignore noise)?
8. Why does private order flow make FOCIL weaker, and how does LUCID try to repair this?
9. A leanSPHINCS transaction is about 7 KB. Under today's Geth rules, how does its path through the network differ
   from a 200-byte ECDSA transfer?

### Answers

1. Peers may run "slightly different validation rules", and a transaction can become invalid between relay and
   receipt (a new block arrived). Clients judge peers over time instead: random churn and CHAMP's protection of peers
   whose delivered transactions were included.
2. 1.1³⁰ ≈ 17.4 in the legacy pool (10 % bump); 2³⁰ ≈ 1.07 × 10⁹ in the blob pool (100 % bump).
3. Different nonces leave on different links and arrive out of order; nodes keep gapped transactions but do not relay
   them, so nonce 8 waits at every node that got it before nonce 7, until the slower announce-and-fetch path fills
   the gap.
4. The simulator treats announcements as free. Each announcement costs about 36 bytes, and a node announces to about
   90-100 peers, about 3.2-3.6 kB per transaction, which is added to both strategies (about 14 kB against 4.6 kB).
5. 10 × 4 = 40 blobs × 131,072 bytes = 5,242,880 bytes (5 MiB) per node; × 9,500 ≈ 49.8 GB.
6. A fake provider that stores only the columns the victim predictably requests. The random column, unknown in
   advance, can only be served by a real provider; repeated failures lead to disconnection.
7. 0.9⁵⁰ = e^(50 × ln 0.9) = e^(-5.27) ≈ 0.0052 (the EIP table gives 0.005154). Bandwidth 0.10 + 0.90/8 = 0.2125.
8. FOCIL's includers take transactions from the public pool; a transaction sent privately is invisible to them, and a
   MEV-sensitive one is unsafe to send publicly. LUCID lets such transactions travel publicly as sealed transactions,
   committed to before decryption, so includers can list them without reading them.
9. It exceeds the 4,096-byte push threshold, so it is only announced; each hop adds the 500 ms wait (for nodes not
   reached by a push, here all of them) and a request round trip, and a 128 KiB request holds about 18 such
   transactions instead of hundreds of transfers.

## Terms introduced

- **Transaction pool (mempool)** - a node's local set of received, checked transactions that are not yet in a block.
- **Free relay problem** - the fact that relaying, storing and replacing a transaction costs its sender nothing unless
  it is included, so the network must bound this work by rules.
- **Pending / queued transactions** - transactions that could execute now, and transactions waiting behind a nonce gap.
- **Nonce gap** - a missing nonce between an account's current nonce and a pending transaction's nonce.
- **Slot (Geth pool)** - a 32 KiB unit of pool space; a transaction occupies ⌈size / 32 KiB⌉ slots, at most four.
- **Replace-by-fee (RBF)** - replacing a pending transaction with a new one with the same sender and nonce and higher
  fees.
- **Price bump** - the minimum percentage fee increase a replacement must offer (Geth: 10 %, blob pool 100 %).
- **Underpriced transaction** - a transaction refused because it pays less than the cheapest one a full pool holds.
- **Push set** - the ⌈√n⌉ peers that receive a full copy of a transaction; in Geth chosen per sender by a keyed hash.
- **Transaction fetcher** - the client component that schedules `GetPooledTransactions` requests after announcements.
- **Induced churn** - periodic dropping of a random peer when a connection pool is full.
- **CHAMP** - Geth's protection of the best peers in independent dimensions anchored to inclusion and finality, and,
  since 21 December 2026 on its main branch, to request latency.
- **Set reconciliation** - computing the difference of two peers' sets with traffic proportional to the difference
  (Erlay, minisketch).
- **Blob transaction** - a type 3 transaction (EIP-4844) that carries up to six 128 KiB blobs outside the block.
- **Network wrapper (sidecar)** - the blobs, commitments and cell proofs that travel with a blob transaction in the
  pool but not in the block.
- **Versioned hash** - the 32-byte reference to a blob in a transaction, `0x01 || sha256(commitment)[1:]`.
- **Blob pool** - a separate pool for blob transactions with stricter rules (disk-backed in Geth).
- **Limbo** - Geth's store for blobs of included but not yet finalized transactions.
- **`getBlobs`** - Engine API methods by which a consensus client reads blobs or cells from its execution client's pool.
- **Distributed blob publishing** - consensus nodes building and publishing columns from blobs their execution client
  already holds.
- **Sparse blob pool** - the EIP-8070 pool in which nodes fetch full blobs with probability p and otherwise only custody
  cells.
- **Provider / sampler** - the two roles of a node for one blob transaction in the sparse blob pool.
- **Custody columns** - the column indices a consensus node holds under PeerDAS, reused by the sparse blob pool.
- **Sampling noise** - one extra random column a sampler requests from a provider to detect fake providers.
- **Eager mode** - a builder's policy of fetching every blob it intends to include in full (p = 1).
- **Private order flow** - transactions sent directly to builders or relays, never entering the public pool.
- **Origin privacy** - keeping the link between a transaction's sender and the network address where it first
  appears hidden.
- **Encrypted mempool** - a pool that carries encrypted transactions whose content is revealed only after their
  inclusion and order are fixed.
- **Sealed transaction** - LUCID's encrypted transaction: a signed ticket that charges the sender plus a ciphertext.

## Sources and further reading

**Specifications and code**

- `ethereum/network-specs` (formerly `devp2p`), `execution/eth.md` -
  https://github.com/ethereum/network-specs/blob/master/execution/eth.md - "Transaction Exchange", validity rules, "Blob
  Transaction and Cell Exchange" and the eth/72 constants.
- go-ethereum `core/txpool/blobpool` at commit b05eff09 -
  https://github.com/ethereum/go-ethereum/blob/b05eff09c611accbd7e26bd491294177ec606c2a/core/txpool/blobpool/ - the
  blob pool design comment, its constants and the eviction priority (excerpts in
  `sources/raw/el-networking/history/geth-blobpool-design-2026.md`).
- go-ethereum legacy pool, `eth/fetcher/tx_fetcher.go` and `eth/handler.go` (excerpts in
  `sources/raw/el-networking/history/geth-txpool-fetcher-broadcast-2026.md`) - pool limits, fetcher stages and the
  per-sender push choice.
- `experiments/gossip-sim/README.md` - the push/pull trade-off measured in a model network.

**EIPs**

- EIP-2464, eth/65 - https://eips.ethereum.org/EIPS/eip-2464 - why announce-then-fetch.
- EIP-4844, blob transactions - https://eips.ethereum.org/EIPS/eip-4844 - the announce-only rule and "Mempool issues".
- EIP-7594, PeerDAS (`sources/raw/el-networking/eips/eip-7594.md`) - sender-computed cell proofs, six blobs per
  transaction.
- EIP-8070, sparse blob pool - https://eips.ethereum.org/EIPS/eip-8070 - parameters, reliability tables, threat model;
  discussion at https://ethereum-magicians.org/t/eip-8070-sparse-blobpool/26023.
- EIP-8077 and EIP-8094 (`sources/raw/discord-el-networking/`) - sender and nonce in announcements; blobs by
  versioned hash.
- EIP-8408, eth/73 indexed cell requests (`sources/_clones/EIPs/EIPS/eip-8408.md`).
- EIP-8184, LUCID encrypted mempool (`sources/_clones/EIPs/EIPS/eip-8184.md`) - sealed transactions and the
  requirements for an enshrined scheme.
- EIP-8288, in-mempool signature aggregation (`sources/raw/` copy listed in `sources/notes/pq-threat-roadmap-transport.md`).

**Research and discussion**

- Geth statement on EIP-8070 and the "Sparse blobpool adversarial peers" analysis
  (`sources/raw/discord-el-networking/hackmd-bosulmun-sparse-blobpool.md`, `hackmd-sparse-blobpool-attack.md`).
- CHAMP, ethresear.ch 26074 (`sources/raw/discord-el-networking/ethresearch-champ-26074.md`) - peer protection
  anchored to inclusion.
- ProbeLab, blob hit rates in the EL mempool - https://ethresear.ch/t/22147 and https://ethresear.ch/t/22475; Kiraly,
  "Is Data Available in the EL Mempool?" - https://ethresear.ch/t/22329.
- Naumenko et al., Erlay (arXiv 1905.10518; `sources/raw/p2p-foundations/btc_erlay_paper.md`) and BIP330 -
  https://github.com/bitcoin/bips/blob/master/bip-0330.mediawiki.
- Kiraly, networking cost of EIP-8288, ethresear.ch 26263 (`sources/raw/`, see `pq-threat-roadmap-transport.md`).
- Eth R&D Discord `#el-networking` and `#sparse-blobpool`, summarised in
  `sources/notes/discord-el-networking-blobs-slots.md`.

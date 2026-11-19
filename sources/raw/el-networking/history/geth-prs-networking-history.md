# Selected go-ethereum pull requests on EL networking (bodies fetched via GitHub API 2026-11-18)

## PR #29034: eth: make transaction propagation paths in the network deterministic

URL: https://github.com/ethereum/go-ethereum/pull/29034  
Author: karalabe  
Merged: 2024-03-02T20:39:22Z  
Milestone: 1.14.0

Geth currently propagates new transactions by sending them in full to `sqrt(peers)` and announcing their hashes to the rest of the peers. The exceptions are peers that already are known to have the transactions (neither is done for them) and large/blob transactions (which are always announced). For this PR's scope, we don't care about the special cases, only the normal new transactions.

The rationale behind the broadcast/announce split is that broadcasting to everyone in full would be very wasteful, as everyone would in essence receive the same transactions from all their peers. Announcing it to everyone on the other hand would minimize traffic, but would maximise distribution latency as everyone would need to explicitly ask for an announced transaction. Depending on whatever timeout clients would use, this could lead to multi-second delays in a single transaction's propagation time. Broadcasting to a few peers and announcing to everyone else ensures that the transaction ripples through well connected peers very fast and any degenerate part of the network is covered by announcements. The ideal ratio of the split between broadcast and announce is the topic of a different discussion.

The interesting tidbit for this PR is that the split between broadcast and announce is currently done at random in Geth. We calculate that a new transaction needs to be sent in full to N peers out of M, and just pick them at random. This randomness is very much desired as it ensures that the network load caused by transactions is evenly distributed across all connections. As long as transactions are arriving at a steady rate from different accounts, this mechanism works well. It doesn't matter who sends what, we randomly pass it across the network and everyone will receive it one way or another.

A problem arises however when there is a burst of transactions from the same account (whether insta-sending K transactions or individually in very quick succession). The problem is that evaluating whom to send in full and whom to announce by hash is evaluated randomly, independently across transactions.

- With K transactions arriving simultaneously from the same account, those would get randomly broadcast across our peer set. With a probability of 1, all peers will receive a sequence of nonce-gapped transactions, the gaps being announced only. This is a double issue: nodes will only forward executable transactions, so whenever a peer encounters a nonce gap, propagation will be choked from that point onward. Even though the gaps are announced, those will be received delayed (whether filled by someone else or needing explicit retrieval), time by which the gapped transactions might already be dropped.
- The issue is even worse for K transactions arriving individually in quick succession (say 50ms apart). There the exact same problem arises, but we can't even try to group transactions by account because we don't know what we've broadcast before and what future transactions will arrive. Tracking broadcast targets across time is a non trivial complexity.

Geth's current solution to this problem is the transaction pool. In the "legacy" pool, we track two sets of transactions: the pending set, containing all the executable transactions (no nonce gaps) and the queued set, containing a mixed bag of everything that's missing a nonce. As time passes and gaps are filled in, we move queued transactions to pending transactions. Whilst in theory workable, in practice this constant shuffling makes the pool extremely brittle and easy to attack. The only way to simplify the pool and make it both more robust and possibly have a larger capacity is to somehow get rid of this 2 set complexity. For that to happen, we need to fix transaction propagation somehow to get rid of nonce gaps altogether. Whilst it might be "unfeasible" to make propagation 100% accurate and thus completely remove the pool's complexity; if we could make propagation almost-perfect, we could probably also very agressively simplify the txpool to only track a minimal subset of gaps for "flukes".

Can we fix transaction propagation though? At least making it "approximately-correct". This PR is an attempt at saying Yes to that question. What we would like to achieve is to keep the current performance of transaction propagation (wrt bandwidth and latency), but avoid the nonce-gap-generation issue. The only way to do that is to ensure that if a tx is broadcast in full to a peer, all subsequent txs from the same account are broadcast in full. If on the other hand the tx is announced, all subsequent transactions are announced. The naive solution of tracking what we sent to who is a can of worms nobody wants to open (especially when we would like this mechanism to work across a longer time frame).

The solution this PR proposes, is to "define" a "semi-stable" transaction broadcast/announce topology, where every node "knows" to whom they should broadcast and to whom they should announce, without having a complete view of the network or the transaction pool. It's ok if this "topology" is not completely stable, but it should be stable "enough" to capture semi-instantaneous bursts and keep then on the same propagation path wrt broadcasts/announce.

Instead of picking sqrt peers at random to broadcast to; or instead of tracking to whom we've broadcasted before; the PR proposes to *hash* our own ID with a peer's ID and with the tx sender and use that checksum to select sqrt(peers) to broadcast to. The elegance of this algorithm is that as long as I have a relatively stable number of peers, the same peers will be selected over and over and over again for broadcasting, independent of what other peers are connected; and with exactly 0 state tracking. If enough peers join/leave to change the sqrt(peer) value, the topology will change, but apart from a startup wonkyness, the connections and pathways will be stable most of the time.

The immediate upside is that nonce 

## PR #31714: eth: stabilize tx relay peer selection

URL: https://github.com/ethereum/go-ethereum/pull/31714  
Author: cskiraly  
Merged: 2025-08-28T14:05:54Z  
Milestone: 1.16.3

When maxPeers was just above some perfect square, and a few peers
dropped for some reason, we changed the peer selection function.
When new peers were acquired, we changed again.

This PR will stabilize the selection function under normal operating
conditions by adding some hysteresis.

The first patch was a first implementation that worked only close to maxPeers.
The second version (second patch) works all over the spectrum.

## PR #27618: eth: send big transactions by announce/retrieve only

URL: https://github.com/ethereum/go-ethereum/pull/27618  
Author: MariusVanDerWijden  
Merged: 2023-06-28T09:06:21Z  
Milestone: 1.12.1

(no body)

## PR #28586: cmd, les, tests: remove light client code

URL: https://github.com/ethereum/go-ethereum/pull/28586  
Author: MariusVanDerWijden  
Merged: 2023-11-23T14:28:27Z  
Milestone: 1.13.6

This commit removes the light client (LES) code.
Since the merge the light client has been broken and it is hard to maintain it alongside the normal client. We decided it would be best to remove it for now and maybe rework and reintroduce it in the future.

This PR also removes the faucet, which has also been broken since the merge. There are great new faucet implementations out there which can be used to set up faucets on testnets

I've decided not to remove the light mode from the downloader as this will require a bigger refactor of the downloader and the tests for it.

The user is being warned about the deprecated flags now:
```
 ./build/bin/geth --light.serve 10 --light.ingress 3 --light.egress 10 --light.maxpeers 10 --light.nopruning 
--light.nosyncserve console
INFO [11-23|11:48:50.365] Starting Geth on Ethereum mainnet... 
INFO [11-23|11:48:50.365] Bumping default cache on mainnet         provided=1024 updated=4096
INFO [11-23|11:48:50.366] Maximum peer count                       ETH=50 total=50
INFO [11-23|11:48:50.367] Smartcard socket not found, disabling    err="stat /run/pcscd/pcscd.comm: no such file or directory"
WARN [11-23|11:48:50.368] The light server has been deprecated, please remove this flag flag=light.serve
WARN [11-23|11:48:50.368] The light server has been deprecated, please remove this flag flag=light.ingress
WARN [11-23|11:48:50.368] The light server has been deprecated, please remove this flag flag=light.egress
WARN [11-23|11:48:50.368] The light server has been deprecated, please remove this flag flag=light.maxpeers
WARN [11-23|11:48:50.368] The light server has been deprecated, please remove this flag flag=light.nopruning
WARN [11-23|11:48:50.368] The light server has been deprecated, please remove this flag flag=light.nosyncserve
INFO [11-23|11:48:50.369] Set global gas cap                       cap=50,000,000
INFO [11-23|11:48:50.369] Initializing the KZG library             backend=gokzg
INFO [11-23|11:48:50.385] Allocated trie memory caches             clean=614.00MiB dirty=1024.00MiB
INFO [11-23|11:48:50.479] Using pebble as the backing database 
INFO [11-23|11:48:50.479] Allocated cache and file handles         database=/home/matematik/.ethereum/geth/chaindata cache=2.00GiB handles=262,144
INFO [11-23|11:48:51.619] Found legacy ancient chain path          location=/home/matematik/.ethereum/geth/chaindata/ancient
INFO [11-23|11:48:51.682] Opened ancient database                  database=/home/matematik/.ethereum/geth/chaindata/ancient readonly=false
```
and errors if the syncmode is set to light
```
./build/bin/geth --syncmode light console
INFO [11-23|11:52:27.010] Starting Geth on Ethereum mainnet... 
INFO [11-23|11:52:27.010] Bumping default cache on mainnet         provided=1024 updated=4096
INFO [11-23|11:52:27.011] Maximum peer count                       ETH=50 total=50
INFO [11-23|11:52:27.012] Smartcard socket not found, disabling    err="stat /run/pcscd/pcscd.comm: no such file or directory"
INFO [11-23|11:52:27.014] Set global gas cap                       cap=50,000,000
INFO [11-23|11:52:27.014] Initializing the KZG library             backend=gokzg
Fatal: Failed to register the Ethereum service: can't run eth.Ethereum in light sync mode, light mode has been deprecated
```

Fixes https://github.com/ethereum/go-ethereum/issues/28591

## PR #21487: whisper: remove whisper

URL: https://github.com/ethereum/go-ethereum/pull/21487  
Author: gballet  
Merged: 2020-09-08T08:47:49Z  
Milestone: 1.9.21

Remove Whisper. Rework #21371 after the node refactor.

## PR #30302: eth: dial nodes from discv5

URL: https://github.com/ethereum/go-ethereum/pull/30302  
Author: fjl  
Merged: 2024-08-15T20:14:42Z  
Milestone: 1.14.9

Here I am adding a discv5 nodes source into the p2p dial iterator. It's an improved version of #29533.

Unlike discv4, the discv5 random nodes iterator will always provide full ENRs. This means we can apply filtering to the results and will only try dialing nodes which explictly opt into the eth protocol with a matching chain.

I have also removed the dial iterator from snap. We don't have an official DNS list for snap anymore, and I doubt anyone else is running one. While we could potentially filter for snap on discv5, there will be very few nodes announcing it, and the extra iterator would just stall the dialer.

## PR #30327: cmd/utils,p2p: enable discv5 by default

URL: https://github.com/ethereum/go-ethereum/pull/30327  
Author: lightclient  
Merged: 2024-08-20T14:02:54Z  
Milestone: 1.14.9

Now that #30302 is in, I think we enable discv5 by default.

## PR #33511: eth/protocols/eth: drop protocol version eth/68

URL: https://github.com/ethereum/go-ethereum/pull/33511  
Author: healthykim  
Merged: 2026-02-28T20:43:41Z  
Milestone: 1.17.1

This PR drops support for eth68.

## PR #33153: eth: implement EIP-7975 (eth/70 - partial block receipt lists)

URL: https://github.com/ethereum/go-ethereum/pull/33153  
Author: healthykim  
Merged: 2026-03-30T13:17:39Z  
Milestone: 1.17.3

This is a draft PR to add support for EIP-7975.
Overall changes
- Each response is buffered in the peer’s receipt buffer when the `lastBlockIncomplete` field is true.
- Continued request uses the same request id of its original request(`RequestPartialReceipts`).
- Partial responses are verified in `validateLastBlockReceipt`.
- Even if all receipts for partial blocks of the request are collected, those partial results are not sinked to the downloader, to avoid complexity. This assumes that partial response and buffering occur only in exceptional cases. (The complexity added to the queue can be checked in `1f32d8959`)

## PR #25980: eth: implement eth/68 to support only announcing certain tx types

URL: https://github.com/ethereum/go-ethereum/pull/25980  
Author: vdwijden  
Merged: 2022-10-31T14:23:26Z  
Milestone: 1.11.0

Implements eth/68 proposal which adds the transaction types to the tx announcement message

## PR #23120: eth: drop eth/65, the last non-reqid protocol version

URL: https://github.com/ethereum/go-ethereum/pull/23120  
Author: karalabe  
Merged: 2021-08-13T08:52:47Z  
Milestone: 1.10.8

This PR finally drops support for `eth/65` as announced last year. It should only be merged after mainnet forks into London to maximize the life span for lagging clients. Also, this PR only drops serving the old `eth` protocol, but followup PRs (or commits) are needed to clean up leftover assumptions in the fetcher/downloader and replace them with enforced request ids.

## PR #34047: core, eth: implement sparse blobpool

URL: https://github.com/ethereum/go-ethereum/pull/34047  
Author: healthykim  
Merged: 2026-07-15T12:41:05Z  
Milestone: none

This is a draft PR for sparse blobpool.

It applies the prototype changes that existed [here](https://github.com/healthykim/go-ethereum/tree/bs/cell-blobpool/sparse) and [here](https://github.com/ethereum/go-ethereum/pull/32583) on top of master (with assistance from AI).

## PR #34626: core, eth/protocols/snap, eth/downloader: snap/2 sync logic

URL: https://github.com/ethereum/go-ethereum/pull/34626  
Author: jrhea  
Merged: 2026-06-11T06:45:08Z  
Milestone: none

Adds snap/2 (EIP-8189), a block-access-list (BAL) based state sync, and wires it to run side by side with snap/1. It's opt-in (for now) behind a new --snap.v2 flag and chosen at startup. 

https://eips.ethereum.org/EIPS/eip-8189

## PR #34083: core, eth/protocols/snap: Snap/2 Protocol + BAL Serving

URL: https://github.com/ethereum/go-ethereum/pull/34083  
Author: jrhea  
Merged: 2026-04-03T06:10:33Z  
Milestone: 1.17.3

Implement the snap/2 wire protocol with BAL serving


## PR #20660: cmd/geth: enable DNS discovery by default

URL: https://github.com/ethereum/go-ethereum/pull/20660  
Author: fjl  
Merged: 2020-02-13T13:38:30Z  
Milestone: 1.9.11

This change adds auto-configuration of DNS discovery URLs for supported networks.
Users can override the enrtree:// entry points using the `--discovery-urls` flag (suggestions for
better names are welcome). Package eth applies this setting by injecting nodes from the given DNS roots as dial candidates.

The change works as-is, but will work a lot better in combination with #20592 because nodes found through DNS will be dialed faster.

The default lists live on the ethdisco.net domain and their content is tracked
at https://github.com/ethereum/discv4-dns-lists



## PR #34702: eth: protect high-value peers from random dropping based on tx inclusion stats

URL: https://github.com/ethereum/go-ethereum/pull/34702  
Author: cskiraly  
Merged: 2026-07-09T16:54:28Z  
Milestone: 1.17.5

The peer dropper periodically disconnects random peers to create churn. This was previously blind to peer quality.
This PR adds peer-score based peer protection, handling the multi-dimensionality problem of peer scoring through the concept of  protected peer pools. 

Assisted-by: Claude:claude-3-opus

## PR #35989: cmd, eth: auto-enable snapv2 with amsterdam activated

URL: https://github.com/ethereum/go-ethereum/pull/35989  
Author: rjl493456442  
Merged: 2026-10-21T16:41:44Z  
Milestone: 1.17.10

This PR auto-selects the snap/2 state syncer at startup once Amsterdam has been active for an hour. 

`--snap.v2`: unset is automatic, false forces snap/1, true forces snap/2 but falls back to snap/1 before Amsterdam. A node resuming an unfinished snap/1 sync stays on snap/1.

snap/2 serving is decoupled from the syncer choice: it is advertised unless the node is syncing via snap/1 in the current run, so synced nodes serve it even before Amsterdam.

## PR #19661: swarm: code cleanup. move to ethersphere/swarm

URL: https://github.com/ethereum/go-ethereum/pull/19661  
Author: skylenet  
Merged: 2019-06-04T13:35:37Z  
Milestone: 1.9.0

Removing the swarm codebase from `go-ethereum` 

New home is under [ethersphere/swarm](https://github.com/ethersphere/swarm)

## PR #14625: eth: remove les server from protocol manager

URL: https://github.com/ethereum/go-ethereum/pull/14625  
Author: alanchchen  
Merged: 2017-06-15T13:28:57Z  
Milestone: 1.6.6

`lesServer` is unused in `eth.ProtocolManager` so it can be removed.


# #el-networking

Eth R&D Discord, category: Execution Layer. Source: github.com/ethereum/eth-rnd-archive.


### 2025-09-05

**timbeiko** 17:51
<@857052906495017000> gm 🙂


### 2025-09-08

**ralexstokes** 15:03
gm


### 2025-10-06

**cskiraly** 07:59
Hi EL teams. As anticipated some time ago, we've created this el-networking channel to have a dedicated space to discuss ... guess what: el networking 🙂 . 
(original message at https://discord.com/channels/595666850260713488/688075293562503241/1405833836691980451)

Topics of interest that I'm aware of:

1) ** EL discovery,** improvements, improvement proposals, etc. (we have done a few changes recently in Geth and plan to do more ... maybe worth sharing experiences and syncing. there is also the question of discv5 vs discv4)

2) **devp2p improvements**: there have been new versions, but adaptation is still low.
There are also some new areas we are exploring:
- improving dial success rates: some type of peer filtering/scoring ... without risking network partitioning
- improving pull performance: extending announcements with sender address and nonce
- adding cell-level bitmaps and partial pull
- proposals to separate type3 tx from sidecar are also in the works


3)** mempool partial diffusion**: we have various sharding and partial diffusion related proposals in the pipeline. These are becoming increasingly important now that we start scaling mempool capacity agressively.

Tagging all those who reacted to the previous post 
<@857052906495017000> , <@194432762315407360>, <@1057495364564946944>, <@741651225576996935>, <@277500722655002624>, <@795439202732867594> , <@543900561460822016>, <@597504466337398784> , <@199561711278227457> 
Ideally, we would need an interested dev, also a point of contact, from each EL team. If you know who they are, please tag them here.


### 2025-10-08

**cskiraly** 08:51
As we are working on scaling blob capacity, one of the questions that came up is the handling of **nonce gaps** (handling transactions which are after a discontinuity in the nonce sequence for a specific address).

In Geth we have a quite strict policy, especially for blobs:
- First of all, we never propagate or announce transactions which are behind a nonce gap.
- Second, we also limit how many of these we store (waiting for the gap to be filled). For blobs, we don't even allow gaps at the moment, dropping transactions that are not in order. This can create inefficiencies, since when pulling from multiple sources, blob transactions can easily arrive out-of-order. I have a PR to change this in Geth, allowing a reorder buffer. I'm also thinking whether we should have more metadata in announcements, adding sender address and nonce.

I'm curious how other clients handle this at the moment, also to understand potential cross-client inefficiencies.

**fab_10** 14:12
In Besu, blob txs can have gaps like any other type, and any _gapped_ tx is kept in a special _layer_ called Sparse, that is limited by then amount memory it can occupy, and the eviction is by oldest seen first, this layer is a kind of buffer where gapped txs stays waiting for the gap to be filled (and usually that should happen during receiving out of order burst from the same sender), it is also lightweight, and can be quite large, since it does not impact the main ordering, that is only applied in the first an small Prioritized layer that as no gaps and only txs that can be actually executed.

The only, configurable, difference for blobs, is that in the Prioritized layer, we keep only a number of blob txs that can be included in a single block, since this first layer is limited by the number of txs (ideally only the max number of txs allowed in a single block)


### 2025-10-13

**mlettry** 11:04
Hi all, I had a quick question regarding discv4 and discv5

I am writing my own ~custom node

I have implemented discv4 and it works fine

I have not implemented (and  most probably will not) implement discv5

My issue is that a lot of nodes are trying to connect to my node using discv5, which ultimately fails

Is there not a way to advertise (say some enr flag) that my node does not accept discv4?

Thanks!

**cskiraly** 13:52
Good question. AFAIK there is nothing in the ENR that distinguishes nodes that support discv5 and those that don't.

**cskiraly** 13:55
CL clients are on discv5, and some EL clients also support v5. It would be good if we could move EL clients to v5 and eventually drop v4 support.

**tersec** 14:02
is there a way to track which? as far as I know, Geth support is enabled by default, Nethermind support exists but isn't enabled by default, and of the other non-Nimbus EL ones (it supports both) I don't know

**cskiraly** 14:12
We could start with a quick poll here. Then agree on where to go, and track status
- Geth default: discv4: on ; discv5: on (use `--discovery.v4` , `--discovery.v5` flags to change)

**tersec** 14:20
- Nimbus EL: both v4 and v5 supported and enabled by default. Flags are `--discovery=v4`, `--discovery=v5`, and `--discovery=v4,v5` depending on goal

**mlettry** 16:01
Nice thanks both for the clarification!

**cskiraly** 16:15
<@741651225576996935> , what about Besu?
- Is there discv5 support?
- Is it on by default?
- Do you share the same discovery codebase with CL?

**fab_10** 16:40
support for discv5 is a WIP https://github.com/hyperledger/besu/issues/4089, and yes the codebase is shared with Teku

**cskiraly** 17:01
<@654267572107083777> Is there a "usual place" where we do such trackers?

**.fjl** 17:47
I really want to turn off discv4 by default

**.fjl** 17:47
the only reason we still have it at all in Geth is to support clients which are not running v5

**.fjl** 17:47
we are now at the point where all major clients have v5 implemented

**.fjl** 17:48
so it would be good to decide the timeline of shutting down v4


### 2025-11-20

**__flcl** 14:12
It might be good to have all clients run both by default firstly, then shutdown v4. And yeah, having some deadlines helped to push history expiry to the success, let's agree on some too for this case


### 2025-11-27

**cskiraly** 08:45
Agree. I'm preparing the tracker document with the deadlines, but I could use some input. My initial version is: 
- v5 support by Jan 15, 2026 
- **v5 on** by default  by Jan 31, 2026 (obviously one can have it on well before the deadline)
- **v4 off** by default on main branch and in releases after March 31, 2026

Any thoughts on this timeline? From the Geth side we only miss the last step, and we could do it any time, so I'm curios what others think here
<@277500722655002624> <@654267572107083777> <@741651225576996935> <@194432762315407360>

**cskiraly** 08:48
It would also be good to pass all Hive test by Jan 15, 2026 🙂

**__flcl** 08:48
People don't upgrade nodes for long time, I'd deprecate right after the next fork probably

**cskiraly** 08:49
Technicall that's Fusaka .... did you mean that, or Glamsterdam?

**__flcl** 08:49
Yeah Glamsterdam 😄

**cskiraly** 08:49
I guess Glamsterdam 🙂

**cskiraly** 08:50
We can use that for deprecation as well.

**tersec** 12:21
similarly for Nimbus EL, we only miss the last step, so can do this any time


### 2025-11-28

**__flcl** 09:32
We probably need parallel fork-independent track of work with some common checkpoints; with ssz / discv5 / blob pool sharding / p2p tests readiness / etc there

**.fjl** 10:08
it's a nice idea

**.fjl** 10:08
btw, we finished implementing eth/70 - EIP-7975 (https://eips.ethereum.org/EIPS/eip-7975)

**.fjl** 10:09
it would be nice to have a call about that

**.fjl** 10:09
we need this EIP to scale beyond 80M gas so it is somewhat urgent to get it launched in clients

**.fjl** 10:09
I will also remove eth/68 in Geth very soon

**fab_10** 13:25
I haven't seen too much progress on v5 in Besu lately, so I need to double check with the team if these dates are reasonable for us, but since I also agree that deprecating it along with the Glamsterdam fork, then theoretically that gives use more time, and should not block any other client that wants to enable it first

**deme1744** 14:17
The work is fork-independent, but forks can be used to make sure that all nodes/clients are running with discv5 enabled, to then safely turn off / remove discv4.


### 2025-12-02

**cskiraly** 17:18
There are two EIPs I would like to introduce here and get feedback on. Not to be confused with the spase blobpool, which is EIP-8070, and I hope you all already heard about it.

**EIP-8077 eth/nonce - Announce Transactions with Nonce** (https://github.com/ethereum/EIPs/blob/master/EIPS/eip-8077.md):
the goal here is to  improve mempool propagation by adding each transaction's source address and nonce to the devp2p announce message (currently txhash, type, and size only).
I feel we are already suffering from having only limited info when scheduling pulls, and this will get much worse as we scale mempool capacity and nodes start to have partial views.

**cskiraly** 17:20
**EIP-8094 eth/vhash - Blob-Aware Mempool **
(https://github.com/ethereum/EIPs/pull/10853):
This is to address a huge inefficiency we have in the current mempool messaging design when blob transaction are replaced (RBF). Even if we change only a few bytes, the whole content is ristributed again. The core idea is to expose vhashes and use these to avoid the extra traffic.

**cskiraly** 17:42
The el-to-discovery-v5 tracker is here:
https://notes.ethereum.org/@cskiraly/el-discovery-v5-tracker

Please add comments in the doc where modifications are needed


### 2025-12-05

**macfarla** 00:46
Not sure end of January is realistic for besu but we're increasing the priority of this so should start seeing more progress next week!


### 2025-12-10

**anacrolix** 09:35
i'm not able to comment there, could you put erigon down as WIP targetting january too?

**cskiraly** 11:08
We can agree to move the target dates for implementing 2 weeks later, if <@680245613258211336> <@741547166656626700> prefers.

**cskiraly** 11:11
Commenting is set to "Everyone", in theory you can just highlight text and then a pop-up menu shows "comment". In practive I'm not sure   🙂

Anyway, I've added you. Do you have some link to an issue/branch I can add?

**cskiraly** 11:13
Anyone from Reth? If someone knows who's dealing with networking there, please tag him.

**rjected** 14:24
We have discv5 support in reth

**tersec** 14:46
enabled by default, today?

**rjected** 14:47
ah, no not enabled by default today

**rjected** 14:47
Just support

**__flcl** 16:27
Might be good to test it in a devnet

**elfan7asma** 18:18
Hi 👋, at Ethrex, we are actively working toward meeting the proposed schedule.


### 2025-12-11

**cskiraly** 09:19
I've added both Reth an Ethrex to the tracker. If you have a link (issue/branch/pr) to track progress, let me know here or comment in the doc.

**anacrolix** 12:56
yes, thanks. i commented but also here is the link https://github.com/erigontech/erigon/issues/18195


### 2026-01-04

**__flcl** 18:56
Is it easy for you guys to find hoodi peers using v5?


### 2026-01-06

**cskiraly** 00:27
It's not super fast, but it does find peers (here I've disabled discv4). Will check more in detail tomorrow.
[attachment: image.png]

**cskiraly** 08:42
Full ramp-up took until 1:55. Slow, because we are doing random search over many peers, searching for a few, and a large part of these are already full.
As I mentioned earlier, I'm planning to introduce a devp2p-level peer exchange mechanism to speed up small network discovery performance. I plan to prototype this sometimes this month, then we can see if it helps with devnets/testnets.
[attachment: image.png]

**__flcl** 14:56
Not bad actually. Any way we can improve discv5, like with topics? I think every small network that uses discv5 should get peers efficiently, not relying a lot on other protocols

**cskiraly** 15:24
Yes, there a few things in the works:
- we are working on faster random walk in our codebase. No protocol modification needed, just fast walk like in my crawler.
- there is now people working on topic index again.  If other clients are interested as well, we can move faster  🙂
- i would like to add a peer exchange extension. Planning to do this for a while, but I haven't got to implement it yet

**cskiraly** 15:26
The peer exchange extension seems better fit at the devp2p level, but related.

**cskiraly** 15:28
One more thing to note: we have an inefficiency due to shadow forks that would be good solve. That hurts small shadow fork networks a lot.

**__flcl** 15:37
It would be awesome to discuss all this stuff in details


### 2026-01-07

**cskiraly** 00:12
Indeed 🙂 . We have a few options for that:
1, have an ad-hoc call
2, set up an EL networking call
3, discuss it in one of the p2p networking calls
4, sit down at interop and discuss

My preference is 2 and 4, but I'm open to other ideas. If you agree, I would set up a call on which we (preferably people from several interested EL teams) sync about topics, discuss some details and directions, and decide how we want to follow up.


### 2026-01-22

**anacrolix** 05:00
I've commented on https://notes.ethereum.org/@cskiraly/el-discovery-v5-tracker for Erigon.
> discv5 is supported in Erigon now. discv5 setting is on. discv4 is *off* in main.
> https://github.com/erigontech/erigon/issues/18195#issuecomment-3782497286


### 2026-01-23

**cskiraly** 09:25
Thanks, I've updated the table.

For others: I've seen some issues were popping up in Hive tests, also for Geth. I will look into it next week, and let you know. AFAIK we did not change our code, so I expect it more to be a hive issue than anything else.


### 2026-01-27

**.fjl** 12:30
**Discussion thread for eth/70 - partial receipt lists.**


### 2026-01-28

**__flcl** 18:04
Periodic call might be cool

**__flcl** 18:06
Nethermind activated discv4+discv5 by default for Hoodi and Sepolia on master. If we find discv5 helps to discover nodes quickly, we activate discv5 only there and will try to activate both in mainnet


### 2026-02-03

**deme1744** 10:55
<@857052906495017000> https://notes.ethereum.org/@cskiraly/el-discovery-v5-tracker This table is a little confusing to me in the sense that the last column seems to represent the current state but what it should rather show is a commitment of the teams whether or not they will default turn it off before a first Glamsterdam release?


### 2026-02-09

**__flcl** 21:35
We could: 1. agree to activate v4+v5 by default on all devnets 2. track activation on testnets 3. discuss it during ACDTs


### 2026-02-10

**cskiraly** 15:39
We are planning to deprecate eth/68 soonish. We are not seeing it used in nodes we run, eth/69 had been out for quite some time, and we are moving on to eth/70 soon. Any objections?
<@741547166656626700> , since when you have eth/69 implemented?

**cskiraly** 15:42
Commitment is not even a question, right? 🙂

That's why I'm using it as a status tracker, planning to update towards off with release number ween it happens. If that feels wrong, happy to correct.

**cskiraly** 15:56
> We could: 
> > 1. agree to activate v4+v5 by default on all devnets
v4+v5 is already going on mainnet for most clients. Why not do v5 only on devnets?

> 2. track activation on testnets
By activation do you mean activation on fork boundary? I don't think we have to do the actual behavior change on fork boundary. Or do you mean just general transition risk?  

> 3. discuss it during ACDTs
I had to skip the last one, but we can

**cskiraly** 16:00
> Periodic call might be cool

Sorry, I had to delay this a bit. I will set it up for a date after EthBoulder/EthDenver.

**yperbasis** 16:55
eth/69 is implemented since erigon v3.2.0 (kudos to <@253514520142544899>)

**cskiraly** 23:14
I see your Fusaka release was v3.3.0, so that was before. Good!

Is there any client that **did not have** eth/69 in their Fusaka release?


### 2026-02-11

**deme1744** 10:04
Well, hopefully not, but is it?
e.g. Nethermind has set ⁨⁨`off`⁩⁩ currently in the ⁨⁨`Discv5 setting`⁩⁩. So there is no indication if this will be default turned on at some fork.
We would be happy to default turn off discv4 in Nimbus, but without indication/commitment that other clients will default turn on discv5, it could have an impact on the network and/or users of that specific client that does turn off discv4 default.

**deme1744** 10:11
This is why imo it would be good that client teams commit to enabling default discv5 in some release before a hard fork. 
So that their users have to upgrade then their client before the hardfork and you get discv5 enabled over all clients.
And then client teams can make releases as they see fit that default disables discv4.


### 2026-02-12

**__flcl** 14:45
Receipts' RLP sizes per block
[attachment: Figure_1.png]


### 2026-02-15

**jochembrouwer** 03:52
<@194432762315407360> regarding eth/70 I was wondering, EIP states:
"Partial receipt lists cannot be verified against the block header, so in responses with lastBlockIncomplete = 1, the last receipts list must be validated in a different way:"

Why can't we verify partial receipt lists? We can do so by reconstructing the trie and just attaching a range proof there. We don't need a left proof  because we assume that all values requested before or on "firstBlockReceiptIndex" are known.
If we want we can even extend this to omit the hashes already known by the receiver.

The downside of this is obviously that we have to reconstruct the trie, which might be somewhat expensive for the tries in question (> 10 mb data because we have to split them up).

I'm thinking if there is a smarter way to do this, because we can derive the trie size (amount of transactions), and because we know the trie structure we could maybe use that to lower the data size required, or maybe even the trie calculation necessary (need specific nodes to prove it, so might not need to compute the entire trie)

**jochembrouwer** 03:54
And actually this would be mitigated too then: 
> For a Receipts message, each block receipts list is validated by checking the full list against the tree root stored in the block header. When downloading a paginated list across multiple requests, the client must potentially buffer more than 10MB of unvalidated input. This cannot be avoided, since the protocol allows receipt lists of such size at a high block gas limit. However, we can at least bound the input size by applying sanity checks as recommended in the specification section.

With the proof we would directly validate it

**jochembrouwer** 07:18
Instead of using lastBlockIncomplete, we'd change to a list. If the list is empty, then the returned receipts are complete. If not, then it includes the nodes necessary to prove the trie items. (This is nontrivial because for responses which include key 0 and a key <= 127 we need proof for 0 and for the highest key returned. Because of RLP encoding 0x80 = 0. For >= 128 we thus assume all proof nodes were retrieved from previous requests and we thus include only the proof of the final value (this thus includes the 0x80 node proof)). Since we initially return 0-N based on these rules we know which paths the given nodes belong to as we know how the final trie structure will look like. (or the order does not matter, we hash the proof nodes and then build the trie up from the trie root, we can then directly see if items belong or not)

**.fjl** 08:40
We considered this, and the range proving primitive from snapsync could even be used. But the downside of attaching a proof is that it slows down the delivery. The receipt trie is not stored by any client, it always has to be reconstructed in memory for hashing.

Another issue is complexity. With the current approach, where we only validate complete lists, we can use the same verifier that we use for all the other block body constituents. If we add a proof to the receipts, we have to make a custom verifier.

**jochembrouwer** 09:45
Ok cool 🙂 That makes sense. Also realized the trie recalculation is a lot more work than just sending partial receipts. This is simpler and less viable for DoS.

Is sending partial receipts expected to happen a lot in practice (to make the devp2p messages "full"?), or is it mostly intended to solve the 10 MiB receipt problem? If messages have partial results often then it will create extra load for the node on the validation part (especially I/O)

In the validation part:

> Verify the total number of delivered receipts matches the count of transactions.
> Verify the size of each receipt against the gas limit of the corresponding transaction, i.e. reject if it is larger than gaslimit/8.
> Verify the total downloaded receipts size is no larger than allowed by the block gas limit.

This requires looking up the block and also the transactions inside it to check these things 🤔  Not sure how big the extra load is on the node. I guess can just request the next message and meanwhile attempt to verify the current one against these rules.

Also, how does Geth handle if a target node responds with super small messages, 1 receipt at the time? Just replace the peer?

**jochembrouwer** 15:31
Ah ok the block body is stored in Geth, guess it is stored in all clients for devp2p, that makes the data readily available


### 2026-02-16

**jochembrouwer** 14:26
It was just mentioned in ACDT that it is tested that for blocks with too large receipts the networking breaks for those blocks.
However, is it strictly necessary to download the receipts? I know gives one the data for the receiptsTrie, but it is not strictly necessary to sync to head of chain (blocks + state). I'm trying to understand why the receipts break snap sync if they are too large 🤔

**mariusvanderwijden** 14:27
Otherwise a snap syncing node will not have access to the receipts, but no they are not strictly necessary. Especially with history expiry, the demand to sync historical receipts will decrease significantly

**jochembrouwer** 14:29
Ok cool, thanks 😄 👍


### 2026-02-17

**deme1744** 13:39
<@857052906495017000> Any comment on this?
So it is not really a hardfork change imo. But you can use the hardfork boundary to get every client updated to the default setting.


### 2026-03-04

**usmans.info** 22:23
Hello, I am working on Besu to integrate discovery v5, is https://github.com/eth-clients/mainnet/blob/main/metadata/bootstrap_nodes.yaml valid and up-to-date list of "static bootnodes" to use? Thanks.


### 2026-03-09

**jochembrouwer** 15:07
<@792404665068158998> for snap/2 are the msgs the same as eth/71? 
If this is the case, snap/2 runs alongside eth/71, so not sure here but I don´t think we should take existing messages and add it to protocol if it already exists in there? Feels like a copy when we know it runs already. Unless this bakes in the msgs into snap/2 to guarantee it exists, so if it gets removed on eth protocol it is guaranteed to be on snap. 🤔 Maybe I just rubber-duck fixed the issue here 😛
Love SNAP BAL sync 😄

**nero_eth** 15:12
yes it's the same messages. Here's the eip:
https://github.com/nerolation/EIPs/blob/toni/snap-2/EIPS/eip-9999.md

Have only been talking with <@402853454126776320> so far but would love more eyes on it!

**nero_eth** 15:15
Right now it duplicates the messages in eth/71 and snap/2, following the "sync primitives belong in satellite protocols" philosophy, keeping snap self-contained for sync.
We could also have snap/2 only remove getTrieNodes/TrieNodes and using the eth/71 messages (GetBlockAccessLists (0x12/0x13)) for it. I don't have a strong opinion on neither.

**nero_eth** 15:19
One thing that could be done in the future (which would speak for keeping them separate) is splitting the state-diff in the BAL from the state locaitons (used for parallel IO) and only serving the state diff for sync.
The full BAL will be needed for reorgs for example but for snap sync we may only need the state-diff part.

**jochembrouwer** 15:20
I think there might be a problem with this approach. Has deleted nodes been taken into account? This collapses a branch node (2 branches) into a new one (extension/leaf node), and you need the contents of the branch which is not deleted there to construct the MPT. So you would have to do a range request in order to do get that node (this node would I think normally be retrieved via GetTrieNode)
Deleted node only possible in storage trie when storage item is removed

**jochembrouwer** 15:21
Maybe I'm misunderstanding it though and not so deep into snap sync, so maybe Gary knows how the deletion operation would work here (lemme know if I should clarify the situation)

**garyrong** 15:27
The cool part of snap/v2 is, you don't construct the trie alongside the sync, but only with a complete state

**garyrong** 15:27
It eliminates all the complex parts in snap/v1 🙂

**garyrong** 15:28
The pattern between v1 and v2 is very different. In v1, we synchronize the trie and derive the leaves (flat states), in v2, we synchronize the leaves (flat state) and rebuild the trie

**jochembrouwer** 15:47
Omg I already love it 😍  Wow this seems like a massive improvement

**nero_eth** 16:05
One thing I was just thinking is, "what happens if we reorg past the pivot block". With snap/1 things are fine and the node wouldn't need to start from scratch -> state can still be healed iteratively using GetTrieNodes + GetAccountRange/GetStorageRanges.

For snap/2, we would need do undo the state changes from blocks between the common ancestor and the pivot block (inclusive).
We could either (1) keep GetTrieNodes as a fallback for such a scenario, or (2) we live with the trade-off that such deep reorgs are practically impossible and have nodes restart in such cases

An optimization might be to request the BALs between the reorg block and the pivot block, delete their values from state and request them again from peers using GetAccountRange/GetStorageRanges, and then apply the new state diffs from the common ancestor forward to reach the new chain head. However, this relies on those BALs between the common ancestor and the pivot block still being available. In case they're not, we'd either have to restart sync or fallback to GetTrieNodes.

**nero_eth** 16:20
So, the 3 options are:
1) snap/1 as a fallback
2) Have nodes restart in case of such deep reorgs (most pragmatic)
3) Have nodes not discard BALs for reorged blocks for a certain time

My feeling is option 3 is the best + potentially having a fallback to snap/1  to handle catastrophic cases where we have no finality for 2 weeks (in case we reorg back more than 3533 blocks (~16 days, which is the BAL retention period) and then having a flag to trigger snap/1 sync instead).

**gakonst** 19:42
Chiming in to say that we're extremely excited for a BAL-native snap sync, seems like a nobrainer and epic thing. It seems fine to retain some BALs for a bit?

**jochembrouwer** 22:26
Note that if we have a reorg which is past a certain depth (for Geth I think default is 256? Snap pivot window) then the nodes we are syncing too are also messed up because they do not have access to the MPT nodes of that big reorg. In that case we would rely on nodes having this archived data (archive node). If no node has this, then the only (?) way to reorg back (in case node was pruned) is full sync

**jochembrouwer** 22:27
Keeping BALs on some nodes on a voluntary basis to use later in case this happens also works, but this relies on out-of-protocol voluntary nodes running this service

**jochembrouwer** 22:28
So in case of an attack on the network we have a problem. I'll give this some more thoughts but also good to know indeed to immediately take into the "worst case" - the deep reorgs - here


### 2026-03-10

**garyrong** 02:31
I also think Option 3 is the better approach. The additional overhead is acceptable if we also store the BALs of orphaned blocks within the weak subjectivity period.

When a deep reorg occurs, from the original pivot block P to a new pivot block P', with the common ancestor W, we can derive the required changes by collecting the mutation sets along the paths W -> P and W -> P'. By comparing these two sets, we can determine the mutations that exist in W -> P but not in W -> P'. These mutations must then be reverted.

Since the BAL does not retain the previous values of mutated states, the practical workaround is to delete those entries and re-fetch them using GetAccountRange and GetStorageRange (an empty response with proof is expected if these states are not existent). In most cases, this will likely result in a single-item range request, which is not particularly efficient from a networking perspective. However, given the constraints, this trade-off is acceptable.

There are also additional considerations, such as ensuring state consistency with an unclean shutdown while the pivot block is moving. These aspects are implementation details.

Anyway, from the protocol's perspective, we only need to improve the BAL's retention policy by storing the additional BALs of orphaned blocks, clients have the flexibility to choose the solution in case of deep reorg. It doesn't hurt even the BALs of orphaned blocks are not utilized at all.

**nero_eth** 09:55
I just published an ethresear.ch post for snap v2, expanding on the rational behind snap v1, its problems and why snap v2 improves it:
https://ethresear.ch/t/snap-v2-replacing-trie-healing-with-bals/24333

Feedback welcome!


### 2026-03-12

**jochembrouwer** 03:09
For these deep reorgs, how deep are those? I think Geth keeps a "diff layer" by default of a value somewhere between 64-256, so it can rollback chain quickly in case of mini reorgs? Then in case of a deep reorg we thus have > 256 reorg blocks (and already have a big problem then).

In that case the network/state has to survive on nodes which actually have access to that state to serve them the missing requests, which is indeed the storage/accounts which are in the W->P BAL but not in W->P' BAL (so the pre-value of that key in W). An interesting thing here is that state which has been untouched for a long time ("dead" accounts/storage) will thus not end up in this set. If it is only being read, then we have this value (not being marked as "dirty" by the W->P/W->P' comparison for BALs). The less-nice thing is that these writes are thus resurrecting old state. Since the rollback is so big, this is a huge reorg, and the network will then depend on "archive"-like nodes to save the network. These nodes will thus also get hit by a lot of traffic.

Due to this (this is a spike moment in network traffic for these nodes) I think we should bundle the account/storage requests to the specific ones which clients need. This will depend on which BALs the client has. If the client has a BAL missing to reach W "backwards" then for now I think the only solution is to restart snap sync? 

Note that if the account does not exist, we:

> The responding node is allowed to return less data than requested (own QoS limits), but the node must return at least one account. If no accounts exist between startingHash and limitHash, then the first (if any) account after limitHash must be provided.

This puts strain on the node if the account which is being fetched here did not exist at W.

I am thinking if we can somehow use the range proofs to hash inner tries inside in order to get extra information, e.g. assume accounts are empty and then find out they are not if the inner hash does not match...

**jochembrouwer** 03:11
How does the network handle these big reorgs currently? This should not happen in practice - right?

Also a small suggestion (but this assumes a specific data format/layout which is maybe not wanted): if code of an account < 32 bytes, then instead of account code hash report the code. If a response has a codeHash < 32 bytes it is implied and known that this is the code of the account (hash it to get codeHash)
This is nice for EIP-7702-delegated accounts as the storage of it is 23 bytes, so fits nicely, and saves requests on GetCode 🙂

**jochembrouwer** 03:12
(However this means that client lookups code of an account to check if it is small in order to send it, or that the account itself is already stored like this such that in a single lookup it has instead of codeHash the code)

**jochembrouwer** 03:25
I'm also thinking about the flat database and the trie nodes database, I think this can be synced in parallel too. What the syncing node does it with every request it retrieves with a range proof, insert these nodes directly into the trie database (lookup path -> node db). For each BAL retrieved, update the trie database: with the range proof given, we know that these trie nodes are correct (and also know the path). If for a specific BAL update this fits in a range already retrieved before, we can insert this change and we can start hashing. If this value falls within the already retrieved left/right nodes of the proof then updating this value should yield the state root of that block, because we already have the values of all nodes.
- Exception is if a storage key gets deleted, and a BranchNode with 2 items now collapses into an ExtensionNode: we need the contents of the branch the existing/old BranchNode points to in order to extend it correctly. This is thus if the remaining branch is left of the left proof or right of the right proof.

I'm not sure how much this helps but besides that the trie can be built in parallel we can thus also keep track of the changes and update the trie accordingly while downloading the other state. 
So in snap/1 if you had to change the targetHash of the block it would be unknown what values have updated (so not sure, might not make sense to already start building trie there?) but in snap/2 this is now known, the only nasty case where we want to get specific trie items are in the case of storage deletions 🤔

**jochembrouwer** 03:29
In case of deletion one could immediately call GetStorage to retrieve the range proofs for those values. We can also calculate the minimum key needed in case the left tree collapsed (depends on depth of trie where the branch collapsed/"snapped" 😜 ). Same for right, can adjust the limitHash of that accordingly.
For left we might not get what we want as we might hit the soft limit: for the right branch we are guaranteed it has the values/nodes we need.
Maybe for left we request the deleted key minus 1 as this gives a proof and thus the required nodes for that request 🤔

**garyrong** 13:47
> For these deep reorgs, how deep are those? I think Geth keeps a "diff layer" by default of a value somewhere between 64-256, so it can rollback chain quickly in case of mini reorgs? Then in case of a deep reorg we thus have > 256 reorg blocks (and already have a big problem then).
geth keeps diff layers of the latest 128 blocks, including the states of sidechain. The scenario here is a bit different though, it refers the original pivot block becomes the orphaned block, so we can't naively apply the BALs between the old pivot block P and the new pivot block P' to fill the state difference.

**garyrong** 13:47
In practice, geth chooses HEAD-64 as the pivot block, it's very unlikely the pivot block will be reorged out. But just in case

**garyrong** 13:52
> If the client has a BAL missing to reach W "backwards" then for now I think the only solution is to restart snap sync? 
True. If the original pivot block P is reorged out, and the BALs from P back to W is not reachable, the only solution is to restart unfortunately.

**garyrong** 13:54
> How does the network handle these big reorgs currently? This should not happen in practice - right?
> 
In snap/1, it doesn't really matter. The trie healer will detect all the inconsistencies and fix all of them

**garyrong** 13:58
> I am thinking if we can somehow use the range proofs to hash inner tries inside in order to get extra information, e.g. assume accounts are empty and then find out they are not if the inner hash does not match...
> 
I am not sure I understand it... 

If we need to retrieve a single item in state W, we can always craft a network requeest with starting hash as the item's ID alongside the limit hash as ID+1. If this item is not existent, the server will return whatever the next one is after the starting hash along with the proof. The proof is sufficient to tell the client this account is not existent

**garyrong** 14:00
> I think this can be synced in parallel too
It's unnecessary. With the snap/2, we can retrieve the entire flat state from the network with proof. In the end, the entire trie can be rebuilt locally. 

Building a trie is much faster than retrieving them from the network. Additionally, it's really really painful to deal with the trie data update along with a moving sync target 🙂 We handle it in the snap/1, but it took a lots of efforts to make it correctly

**jochembrouwer** 22:14
With BAL + snap sync we can track precisely which ranges of nodes we have to request. So if there is an item in the BAL we don´t have to request that specific item. I'm not sure if there is a benefit to split up the requests which then explicitly do not include those items. So for instance if we just start and we have a BAL with an account inserted at key 0xaaaa..aa then we do not need to retrieve this key anymore; we can send two requests for 0x00..00 to 0xaa..aa-1 and from 0xaa..aa+1 to 0xff..ff. It would reduce the bandwidth because we do not request the items which we already have, but we risk that at some point the requests get super small 🤔 

I think a nice gain here is that we now thus know exactly the progress (we can track the account trie completely as we know which ranges are unknown and which are not). This also applies to every storage (but we initially do not know how much storage tries there are to fetch, and we can only track per storage trie what the progress is for that trie). But it's nice that at all moments we know exactly the ranges which are unknown so we cannot end up in a situation where it turns out state which we thought was known is actually invalid/unknown 😄

**jochembrouwer** 23:19
Are there snap sync tests somewhere? I can´t seem to find it in hive


### 2026-03-13

**garyrong** 02:08
> So for instance if we just start and we have a BAL with an account inserted at key 0xaaaa..aa then we do not need to retrieve this key anymore;
Definitely, we only care about the states which are already existent locally. If the state 0xaaaa...aa is not fetched yet, we simply ignore it


### 2026-03-30

**bosulmun** 09:46
Hi, I’m also sharing the sparse blobpool document here that I shared during the previous ACDE

https://hackmd.io/@bosulmun/HyifHDRcZl


### 2026-04-17

**cskiraly** 12:47
Continuing on the discv5 migration, I've updated the tracker (https://notes.ethereum.org/@cskiraly/el-discovery-v5-tracker) but I need some input:
- <@&836981603216654336>: do you have discv5 support now?
- Ethrex <@391214735011479595> you pass the hive tests so I guess you have support, but please update the tracker.

Speaking of Hive tests .... I've now fixed the test harness ~~to make Geth pass ~~ 🙂 to correctly handle FindNode. Congrats to EthRex for passing all the tests. For the others, there seems to be some room for improvement. Please check what fails and why, and lets discuss. We could also schedule a meeting for this, if there is interest.
[attachment: image.png]

**cskiraly** 12:51
The picture above is quite red, but note that the status with discv4 tests is not significantly better. I'm planning to review discv4 tests to see if there are some that need to be migrated to the disc5 test suite.

We should also discuss sunsetting discv4, but lets first make sure discv5 is well covered.

**gtrintinalia** 13:12
Yes, but it is under `--Xv5-discovery-enabled` flag. cc <@991090153885941761>


### 2026-04-18

**cskiraly** 06:09
Please add any notes (flags, branches, versions) as comments in the tracker document. Thanks


### 2026-04-22

**cskiraly** 07:38
<@&836981603216654336> <@391214735011479595> , can you add the missing info in the tracker (adding comments)?
For all others <@&652918665943056397> <@&688101493978562687> <@&595681804422479873> <@&1070471163219824730> , there are already quite some failures on current discv5 tests, and I'm preparing new ones. Please have a look at it to avoid risking discovery failures.

**gtrintinalia** 21:42
I don't have permission to edit it. I've added a comment to the WIP link with the flag. Also, pushed a fix to Besu, and the next release should pass the hive tests


### 2026-04-23

**rjected** 03:07
we just enabled it by default https://github.com/paradigmxyz/reth/pull/23686

will be available in the next release

**rjected** 03:08
will take a look at any failures

**.just_kk** 12:15
Hey everyone!

May I ask to take a look on https://github.com/ethereum/execution-apis/pull/774 ?
That is an engine-api change required to support sparse-blobpools ([EIP-8070](https://eips.ethereum.org/EIPS/eip-8070)). 

PR introduces:
1. `engine_getBlobsV4`: provides the mechanism for the CL to request partial blobs data from the the EL's blobpool
2. `engine_forkchoiceupdatedv4`: updated with the column custody field to notify EL about CL's custody column set

cc <@1057495364564946944>

**bosulmun** 12:33
<@194432762315407360> Can we merge this ? What is the process of getting merged ?

**boma_naps** 12:55
I believe we could also include this in today’s ACDE just to get devs to look at it and basically agree to it then we can merge

**boma_naps** 13:02
I added this here https://github.com/ethereum/pm/issues/2015#issuecomment-4302015144  so if you, <@1057495364564946944> could attend the call, then if there are any questions on this, I believe you guys will be in the best position to answer them

**gtrintinalia** 13:06
We are enabling it on hive: https://github.com/ethereum/hive/pull/1442

**bosulmun** 13:23
Thanks, I'll be there


### 2026-05-11

**nero_eth** 08:53
I put up a PR for adding snap v2 to the devp2p specs, similar as it was done for caps/snap.md:
https://github.com/ethereum/devp2p/pull/269

I used it to clarify two things, pivot block advancement with applying BALs between old pivot and new pivot, and handling reorgs past the pivot block.
cc <@194432762315407360> <@425572898787426305> <@1465657769297182731> <@680337202521440470> <@402853454126776320> <@502272215203708930> <@845538039169286164> <@348512261955911691>


### 2026-05-12

**nero_eth** 11:53
Also, would be great to get eth/71 merged now that it's SFI'd:
https://github.com/ethereum/devp2p/pull/264
cc <@194432762315407360>

**.fjl** 13:46
I will review both!


### 2026-05-20

**cskiraly** 13:29
Following up on EL discv5 migration:
- hive tests are still bad for many clients.
- I still see lots of Discv4 only nodes on the network.
Please put some effort into it, otherwise your clients will feel lonely ones discv4 is off in other clients.
[attachment: image.png]


### 2026-05-21

**emmajamiesonhoare_30642** 10:59
got a fix for reth generic/eth failures: https://github.com/ethereum/hive/pull/1503


### 2026-06-17

**usmans.info** 04:27
Hello, can someone please approve this PR: https://github.com/ethereum/hive/pull/1546. This will allow Besu PR https://github.com/besu-eth/besu/pull/10624 changes to be picked up once merged. cc: <@194432762315407360> <@240180844130598912>

**cskiraly** 09:49
Done, merged


### 2026-07-01

**__flcl** 16:21
An update from nethermind side(master, not released yet): 
- discovery: we remade disc v4 and v5, enabled both on mainnet and v5 only hoodi,sepolia; added fork info in enrs; planning to test topic based discovery, if you are aware of better idea than looking for peers by topic = keccak(rlp([fork_hash, fork_next])), please let us know; 
- sparse blobs is still a working draft, we are testing against geth and (vibecoded) lighthouse


### 2026-07-02

**.fjl** 17:05
Regarding topic discovery, we recently merged the spec of the service discovery system

**.fjl** 17:05
If you want, we could have a call to discuss the details of that


### 2026-07-03

**__flcl** 20:42
The approach sounds great! For testing we can enable this in nethermind or in a light(discovery-only) app(we develop a separate discovery bootnode app)

**__flcl** 20:44
Do you think about any kind of metrics to collect?


### 2026-07-29

**cskiraly** 03:08
I was running discv5 only kurtosis tests in preparation for turning off discv4 support. Here are the results and some observations: 
```
| Client | joins discv5 mesh | supports discv5 only | discv5-only flag | discv5 from enode | discv5 from ENR |
|---|---|---|---|---|---|
| geth | ✅ 5 | ✅ | `--discovery.v4=false` | ✅ | ✅ |
| nethermind | ✅ 5 | ✅ | `--Discovery.DiscoveryVersion V5` | ✅ | ✅ |
| ethrex | ✅ 5 | ✅ | `--p2p.discv4=false` | ✅ | ✅ |
| erigon | ✅ 5 | ✅ | `--discovery.v4=false` | ❌ | ✅ |
| besu | ✅ 5 | ❌ | `--Xv5-discovery-enabled=true` (adds v5, keeps v4) | ❌ (enode→discv4) | ✅ |
| nimbus-eth1 | ✅ 5 | ❌ | `--discv5=true` (all-or-nothing) | ❌ (enode→discv4) | ✅ |
| reth | ❌ | ✅ flag, unusable | `--disable-discv4-discovery` | ❌ | ❌ |
```

- by default kurtosis is serving EL bootnodes as "enode", not as "ENR".  Only **geth/nethermind/ethrex** actually bootstrap discv5 from a bare **enode**; erigon, besu, nimbus and reth need an **ENR** for discv5. I had to patch to serve ENRs.
- I had to play around with the bootnode in kurtosis to make this work. Now there are 3 options (still in PRs):
   - use bootnodoor (open PR to support erigon)
   - use an EL client as bootnode (geth by default (in a PR)
   - use the geth devp2p tool as a bootnode (in a PR)

After these workarounds 3 issues remain:
- <@&836981603216654336> and <@&595681804422479873> has no option to turn off discv4 support. Please add it (I think there is already a merged PR for besu, maybe just not on the branch I've used).
- <@&1070471163219824730> fails to connect, please check and correct

**usmans.info** 03:14
If you are on Besu main branch, you can now use `--discovery-mode=AUTO|V5|V4`. The experimental flag has been removed.

**cskiraly** 03:16
thats the merged PR I've seen, but I think it is not on the glamsterdam-devnet-7 branch I'm using. Just make sure it is included in the -8 branch.

**tersec** 03:18
our plan is to remove discv4 entirely soon enough (https://github.com/status-im/nimbus-eth1/pull/4476), and we actually simplified the discovery options to turn both on/off deliberately to allow for this. but we'll make sure to have a version/branch/maybe temporary debug option to do this somehow

**tersec** 03:18
"soon enough" == when the network allows for it

**cskiraly** 03:19
Here is a Kurtosis config I've used. Note that this uses my bootnode PR. You can find it here https://github.com/ethpandaops/ethereum-package/pull/1460 

(or just remove the bootnode service and its params, and use bootnodoor after it gets the eragon fix).
[attachment: testnet-el-discv5-clients.yaml]

**cskiraly** 03:20
we only need the flag for testing, so disabling it on the right test branches will also work I think.

**tersec** 03:20
we can definitely do at least that much, yes

**cskiraly** 03:20
I know, I've checked the code 🙂

**usmans.info** 03:22
<@857052906495017000> Let me confirm from <@680337202521440470>  who has most commits on that branch, I'll cherry-pick discv5 related commits there (or on devnet-8 branch).

**cskiraly** 03:25
For <@&1070471163219824730> , I did not go into the details, but I've checked it with 3 different bootnode setups (bootnodoor, geth, devp2p tool), and none of those worked.  Also failing on some hive tests, so it needs some work for sure.
[attachment: image.png]

**cskiraly** 03:27
Thanks everyone, lets do this last small step so that we can finalize the switchover.

**tersec** 06:22
<@857052906495017000> https://github.com/status-im/nimbus-eth1/pull/4582

**deme1744** 09:20
Regarding the discv5 from enode. I would **really** prefer not to have to add that. I consider enode equally obsolete as discv4. And I've always considered discv5 from enode a hack. It defeats the purpose of ENRs.
Kurtosis should support ENRs and it should be the default. In fact, ENR to enode makes way more sense for keeping some backwards compatibility.

**__flcl** 09:37
Making a standalone disc v4/v5 bootnode too: https://github.com/NethermindEth/nethermind/pull/12601

**mysticryuujin** 12:18
fwiw I have PRs in reth to fix some of these issues, but they're very much vibe coded messes 😅 definitely needs some work

**mysticryuujin** 17:13
Does anyone other than geth use the DNS discovery mechanism? I asked claude to scan all the EL and CL code bases and it couldn't find anything except Nethermind has a PR for it. It's kind of annoying to maintain and with the move to discv5 do we want to keep it?  I don't think any CL uses it either.

**tersec** 17:14
Neither Nimbus CL nor EL uses it

**mysticryuujin** 17:29
EIP-1459 is marked as stagnant. I don't know if it's worth ripping out of go-ethereum? Right now we maintain a crawler and publish to ethdisco.net but only geth consumes it, it doesn't seem like it's worth maintaining if nobody is using it. cc <@194432762315407360> as the EIP author

**lightclient** 17:40
I mean, we use it 🙂

**mysticryuujin** 17:41
<a:PepegaTakeMyMoney:1157762161389600880>

**usmans.info** 22:30
Besu uses DNS discovery mechanism. It run independent of discv5,discv4 though ... and can be disabled.


### 2026-07-30

**cskiraly** 10:02
I would argue the DNS is part of our resilience, and wouldn't sunset it. Even for discv4, it will stay active in forks for quite long. We just want to make sure Ethereum mainnet itself is upgraded to support discv5 is both EL and CL, and that all clients could tap into this.

**deme1744** 10:23
I agree that it’s good to have a secondary mechanism like this (or something similar) around in case discovery network gets attacked somehow. It would still allow peering to continue for some time with the nodes already there. I’ve considered in the past adding it but never got to that.


### 2026-08-03

**emmajamiesonhoare_30642** 08:49
For @reth , I did not go into the

**rjected** 12:27
I like dnsdisc 😄

**rjected** 12:29
Anecdotally it is fairly useful for testnet peering, regardless of discv4/5

**mysticryuujin** 12:53
I think the consensus is to keep it, so that's fine, it's not going anywhere. We'll keep maintaining it. <a:PepeSalute:1157362497691590809>


### 2026-08-06

**mysticryuujin** 01:35
I did an audit of all the EL clients DNS discovery and submit PRs to fix the findings <a:PepeParty:1157360903742836828>


### 2026-09-18

**deme1744** 08:39
<@372731338031366165> I made a comment on the eth-clients bootstrap node PR, but thought I'd ping you here as it already got merged and might go unnoticed: https://github.com/eth-clients/mainnet/pull/15#discussion_r4045077880

Basically, I would prefer not to see ENRs go in the enode.yaml files. It is not clean in general but even less so due to the fact that in the near future we want to stop using discv4 and enodes.

**tersec** 09:09
hm, I missed this

**mysticryuujin** 12:17
I put up PRs to remove the enr records from the enodes.yaml - the same nodes already exist as enode records, so it's just a removal

**deme1744** 12:55
I would be in favor of adding those ENRs in `metadata/bootstrap_nodes.yaml`, not sure what other teams think about that of course.

**deme1744** 12:56
I don't see why we still need to make the split between EL and CL bootstrap nodes once discv4/enode goes away. As there is no actual protocol/network difference between those.

**mysticryuujin** 13:53
fwiw I think nimbus is the only client that uses these files at build time. I had to make PRs to every other client. I generally agree with you though, but I think it's a problem for later, once discv4 is fully depreciated


### 2026-09-20

**__flcl** 09:04
Btw we consider bootstrap enrs in discv4


### 2026-09-24

**cskiraly** 12:15
I've published a new post on our peer protection framework (CHAMP) and its driving principles. https://ethresear.ch/t/champ-hardening-the-mempool-with-chain-anchored-multi-dimensional-peer-protection/26074

Facilitating discussions on discovery, peering (difficulties), and peer management was one of the reasons we crated this channel for. Happy to discuss with other teams about strategies they employ.


### 2026-10-05

**deme1744** 13:25
What is the status of this? Did this change in any way or do some clients still have discv5 default off in latest releases?

**cskiraly** 13:30
AFAIK everyone is on default on, but let's ask in ACDT. Those not risk being left behind.


### 2026-10-07

**yorickdowne** 06:00
Besu defaults to discv4+discv5 from its next version. Current version `v26.9.0` has a switch for it, but defaults to discv4. <https://github.com/besu-eth/besu/pull/11344>

**yorickdowne** 06:11
Erigon defaults to discv5, a switch to enable discv4 exists
Ethrex defaults to discv4+discv5
Geth defaults to discv4+discv5
Nethermind defaults to discv4+discv5
Nimbus EL/Unified defaults to discv5, there is no `--discv4` switch. The wording of the `--discv5` switch suggests that it is the only implemented protocol: "When disabled, peers must be added manually"
Reth defaults to discv4+discv5

**yorickdowne** 06:12
That's from `--help` texts; definitely worth confirming on ACDT


## Thread: Following up on EL discv5 migration_


### 2026-05-20

**cskiraly** 13:32
<@277500722655002624> , can you look into the hive failures?

**__flcl** 13:32
Hello

**__flcl** 13:33
We actually enabled discv5 for testnets and mainnet in new release

**cskiraly** 13:34
You can find some intuition about Hive failures in this doc (mostly AI generated): 
https://notes.ethereum.org/B5LLNkLHTUWUP7rWlJJi9Q

**cskiraly** 13:34
So now you have both v5 and v4 supported on Mainnet?

**cskiraly** 13:35
Still, worth investigating the hive failures, if you an find some time.

**__flcl** 13:35
Sure, we are remaking discv5. Will consider the tests while testing new version

**__flcl** 13:39
Sorry it's just on the testnets, for some reason we have v4 only on mainnet, but we plan to active v5

**cskiraly** 14:05
Indeed, that was my impression from crawling a bit

**cskiraly** 14:20
<@275441691312390144> , what's the status on your side? I see you are still failing the tests, which is down to a port publishing issue AFAIK.

**cskiraly** 14:34
Some clients have issues handling both Discv4 and Discv5 on the same UDP port (<@&836981603216654336>, maybe also <@&1070471163219824730> ?). The issue with this is that you would have to switch version at one point, and that will break communications between your own versions. 

In Geth we have a simple fall-through design: get packet, if it's not v4, pass it on to next handler, which happens to be v5.

You can find the gist of it here for reference: https://github.com/ethereum/go-ethereum/blob/918d46b942b9d9f2a13c02cf12a651ba9ccae879/p2p/discover/v4_udp.go#L555-L563

**cskiraly** 14:36
<@741651225576996935>, please check above

**emmajamiesonhoare_30642** 15:29
https://github.com/ethereum/hive/pull/1501 pls for reth

**emmajamiesonhoare_30642** 15:34
yeah i think this is fine for reth. reth already has shared-port support, so setting `--discovery.v5.port=30303` doesn’t make it bind two separate sockets.

it triggers the shared socket path: discv5 owns the socket and anything it doesn’t recognize gets forwarded into discv4, basically the same fall-through idea as geth but the other way around.

the hive failure was just testing discv5 on `30303` while reth was listening on `9200`.

**cskiraly** 17:15
merged

**fab_10** 17:21
<@761154847432769577> could you check?

**usmans.info** 22:43
Besu either run with disvc4 or discv5. I'll check the latest hive tests failure and report back.


### 2026-05-21

**boma_naps** 00:53
Fixed this one missing test due to a macOS Docker issue, had to exclude it.
[attachment: Screenshot_2026-05-21_at_01.44.44.png]

**emmajamiesonhoare_30642** 10:59
when will we get another hive run on discv5 so i can see if my fixed worked?

**cskiraly** 14:21
runs are at 9am CEST, at least I remember so. If you just clone and run, results are supposed to be equivalent.

**cskiraly** 14:28
I know that's the current state. What I'm saying is that you might want to change that for a smoother migration path, and the solution is easy in most languages.


### 2026-05-22

**cskiraly** 08:54
<@1465657769297182731>  its running now. Still a few failed test, but it's testing the right thing.

**emmajamiesonhoare_30642** 14:53
will take a look!


### 2026-06-03

**marekm3498** 07:06
<@277500722655002624>

**__flcl** 11:33
We have a PR just shared for review, it should pass all tests and work better in prod. It again activates V4+V5 for the mainnet and V5 for the testnets: https://github.com/NethermindEth/nethermind/pull/11728


## Thread: For @reth , I did not go into the


### 2026-08-03

**emmajamiesonhoare_30642** 08:49
we just rebased our branch - could you try again now? it should work 🤞

**emmajamiesonhoare_30642** 09:00
cc <@429719902363058177>

**cskiraly** 13:50
I've tried with your main branch a few days ago and it worked. Yet to try with the rebased one.

**cskiraly** 14:05
So which branch should I try? devnet 7, or you have a new one? I guess devnet-7 was rebased, just asking for confirmation 🙂


## Thread: Receipts' RLP sizes per block


### 2026-02-12

**__flcl** 14:46
Just for 100 blocks! Running for 7200(a day) now

Blocks analyzed:         100
Total receipts:          31354
Total receipts RLP size: 20.72 MB

Average size per block:  212.13 KB
Median size per block:   205.39 KB
Min size per block:      26.71 KB
Max size per block:      534.66 KB
95th percentile:         383.41 KB
99th percentile:         416.70 KB
Worst case (max):        534.66 KB (block 24441313)
Average receipts/block:  313.5

Average size per receipt: 693 bytes


Method(needs an rpc): https://gist.github.com/flcl42/059a88f80eb5774db18bbe1008cdcb90

**__flcl** 16:05
interesting worst case cc: <@892053833121923094> <@827653956955406406> <@1057495364564946944>

**__flcl** 16:05
[attachment: Figure_2.png]

**marioevz** 17:00
Thanks, do you have a theory on  24441313?

**__flcl** 18:04
https://etherscan.io/block/24441313 looks like a regular block that just full

**__flcl** 18:07
but https://etherscan.io/block/24436065 is funnier it has 10M gas airdrop tx with quite big receipts https://etherscan.io/tx/0x6bf963808d27c2ed3b2fa08452ed5ceb95682a26707af0e524a67776a2e45ec1 470KB receipt which means we need like 240MGas block full of such txs to start having problems


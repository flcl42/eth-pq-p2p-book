# #state-network

Eth R&D Discord, category: Portal R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2025-01-22

**kolbyml** 16:12
State go bur

**kevaundray** 16:19
Hello! What is the state of the state network?

**kolbyml** 16:22
I am bridging state diffs from block 21 million to a latest with delay of 8 blocks.

**kolbyml** 16:22
But I need to make some optimizations to Trin so we can sustain the load of gossiping the data on the network. As currently the nodes running the State Network are at their rate limit, so they are declining new content being gossiped

**kolbyml** 16:23
I am looking to 10x the performance of Trin

**pipermerriam** 16:26
<@240180844130598912> in theory, is it possibly to query state from block `21 million exactly`

**kolbyml** 16:27
That depends if the big storage nodes are online yet, <@261161007982968833> could comment if they are online or not

**pipermerriam** 16:27
Anyone who wants to test state queries can also do anything on blocks `0 - 1 million` as that's been live for a while.  Trin can do `eth_call` against this data.

**kevaundray** 16:41
Oh nice, what would the delay be with a 10x improvement?

**kevaundray** 16:42
Also what are the plans for integrating this?

**kolbyml** 16:43
The delay is due to the engine api and re-org support not being finished for Trin Execution which is our execution client which we use to gossip latest state, because of this we gossip at a delay to avoid re-orgs

**kolbyml** 16:44
By a 10x performance improvement I am referring to wanting to 10x the throughput of network bandwidth Trin can handle

**kevaundray** 16:44
Ah okay makes sense -- so in the future there will be no delays

**kevaundray** 16:44
What do you also envision the use cases for querying the state from blocks very old blocks are?

**kolbyml** 16:45
Ideally I want Trin to be able to saturate a networks bandwidth

**kolbyml** 16:45
I am more focused on providing access to latest state

**kolbyml** 16:45
<@364458974906548225> can respond querying old state

**kevaundray** 16:45
Yeah this makes sense -- this is useful for not needing the state at all

**pipermerriam** 16:46
Global archive node.  Currently access to an archive node is expensive.  I envision supporting for archive state to reduce the barriers to entry for those that want to do any form of research that requires old state.  The ability to re-execute old blocks directly from the network without needing huge amounts of local storage.

**kevaundray** 16:46
For the latest state, is it similar to portal network where a client can choose to contribute 1GB to the state network?

**kevaundray** 16:47
Makes sense! -- I was wondering if there was another usecase apart from archive nodes (this is also valid)

**pipermerriam** 16:47
Correct.  Individual clients will always be able to tune how much storage they provide to any of the networks.

**kevaundray** 16:48
Do you need certain nodes in the network to store large amounts of data?

**kevaundray** 16:48
I guess this is also dependent on the number of nodes in the network?

**kolbyml** 16:49
I would think of it in terms of network capacity and total storage required to store the data

**pipermerriam** 16:49
At present, we're working on a hybrid approach to bootstrap things that includes a few large nodes that store a disporpotionate amount of data.  Longer term it's unclear exactly how the distribution will look.

**pipermerriam** 16:50
Core requirment will still be that lightweight nodes can exist on the network and have access to the data.

**kevaundray** 16:50
Ah makes sense -- what would be the next steps for integrating this?

**pipermerriam** 16:51
When you say integrating, what do you mean?

**kevaundray** 16:51
In my head, I'm thinking on the lines of a EL node that:

- use history network for block history
- uses state network for the latest perhaps 256 state diffs

**kevaundray** 16:53
So in the end we could have a full node, that only uses 256GB or less of storage and only uses RAM to perhaps cache state for performance purposes

**pipermerriam** 16:57
We have two state storage models.  A: stores individual trie nodes B: flat storage that does leaf-level storage

B is not live in any form yet in the network and depends on A being live first

A is going live right now, in a limited format, going forward from block 21-million.  The snapshot from 21-million is mostly deployed.  Next step is to get the gossip mechanism live that walks forward from 21-million to HEAD.  We hit a throughput bottleneck that is currently being addressed in our clients, after which, this step will proceed.  This will get us to having live state in model A roughly on an 8-block lag from the HEAD of the chain.  That 8-block is for re-org protection.  Once our clients can handle re-orgs, the 8-block lag goes away and we should have HEAD state live.

Once A is live at HEAD or the 8-block lag, I think that the gates are open for people to run with stateless experiments.

Model B would in-theory start going live once A is done.  We expect the 8-block lag model of A to be done within a short timeline (end of Q1 or Q2).

**pipermerriam** 16:58
I think that experiments can be run on model A, but the real power will probably be locked behind model B going live because flat state storage is just way-better/faster

**kolbyml** 17:01
There would still be a lag of 4/3 blocks due to the delay from utilizing sync committees if they are using a Beacon Light client to follow the head

**kevaundray** 17:02
Thanks for the explanation! 

It seems that we could perhaps integrate with A (even with the 8 block lag) and then once B is live with re-org protection, it will be a performance increase?

**kolbyml** 17:02
[Add EIP: Delayed Execution Layer State Root](<https://github.com/ethereum/EIPs/pull/9241>)

If this EIP is deployed our network would have a delay of accesing state of 2 slots

**kevaundray** 17:57
<@364458974906548225> When you say stateless here, how does it differ from what we are calling stateless in verkle land?

**pipermerriam** 17:58
Out-of-protocol stateless that isn't viable for in-protocol use cases like staking because it is subject to network latency when fetching state data from the network.

**pipermerriam** 17:58
So, an execution client that does stateless execution by fetching data live from the network as fast as it can, maybe with a small local cache of recent state.

**kevaundray** 18:01
Does this come accompanied with a proof that the state that was fetched is _correct_ ?

**pipermerriam** 18:01
Yes.  All data from any of Portal network is always cryptographically anchored.

**pipermerriam** 18:02
And to be clear.  This is a theoretical use case that needs someone to experiment with it and it's going to have engineering problems that need solving... like being able to fetch enough of the state fast enough.... etc.

**kevaundray** 18:05
Is there somewhere where I can find out the size of these proofs?

**kevaundray** 18:09
I'm guessing they are MPT proofs, so would be interested in the network latency/bandwidth needed to fetch state.

I imagine the stateless client pipeline here would be:

1. Receive a block (without verkle)
2. Start executing the transactions in that block
3. Whenever a state read is made, it will make a request to the state network, if the client does not have that piece of state in memory

**pipermerriam** 18:11
Standard MPT proofs for Model B.  For Model A you're doing trie-walking so the hash you request proves the response data.

**pipermerriam** 18:12
Spec here: https://github.com/ethereum/portal-network-specs/blob/master/state/state-network.md

**milos88** 20:39
Not yet. I expect that to be possible in a week or so


### 2025-02-04

**kolbyml** 07:48
Ok the Trin State nodes are updated with a default max radius of 5%. Trin Execution now has a 0.048% to 0.052% decline rate on offering State diffs. Currently we offer to 2  nodes minimum then if those are declined keep trying to offer until we get a success or 8 declined/failed offers then give up.

**kolbyml** 07:50
That is pretty decent compared to our decline rate before this change where it was extremely common for state content to not make it to the network or at least find logs of it, I forgot to record the numbers to compare it with.

**kolbyml** 07:53
Hopefully with a few more bug fixes and performance improvements we can get the success rate to 99.9999% instead of our current 99.9476%, 99.9476% is good, but not good enough of course

**kolbyml** 08:08
I am still waiting for 3 more state nodes to deployed near the end of the key range, but we have coverage so it will be interesting to see if it makes a difference, but I am not sure if it would be that notable, as we already have coverage on the full key range


### 2025-02-07

**pipermerriam** 00:32
<@843971820994822184> it would be really nice to have glados start being able to tell us meaningful success/ fail statistics for state data starting at 21mil


### 2025-02-11

**grapebaba** 03:35
After we launched the state network, some nodes' discv5 processing capacity exceeded the load, continuously discarding requests, leading to a failure to respond to PING. I want to know if other clients are experiencing this problem. Is it because our utp/discv5 implementation has poor performance?

**pipermerriam** 22:22
<@240180844130598912> can you answer this?  Are the state bridges for 21 million and onwards running? What's load looking like on the trin state nodes?

**kolbyml** 22:26
> Are the state bridges for 21 million and onwards running?
 They are running. Currently only 90% of content being offered is making it onto the network

**kolbyml** 22:30
>  What's load looking like on the trin state nodes?
Extremely low
[attachment: image.png]
[attachment: image.png]

**kolbyml** 22:32
So I would say Trin's performance isn't good, but that doesn't appear to be due to a lack of resources


### 2025-02-12

**grapebaba** 05:33
We started 10 nodes, one node continues suffer this problem

**grapebaba** 05:34
<@1184109442191609856> <@914716217229586462> could we check again our  dashboard and log


### 2025-02-20

**b.hartnett** 12:34
Has anyone spent time looking into the performance of `eth_call` and considered ideas of how it might be improved? I'm working on the `eth_call` implementation in Fluffy and I've got an initial version working. I tested the performance and compared to the Trin version using the same example which is documented in the Trin docs and the response for both Fluffy and Trin from my network would take somewhere between 12-20 seconds. Of course this slowness is due to the fact that the EVM needs to lookup each piece of state sequentially and there are no concurrent lookups occurring.

I've been looking at the Helios code which is a light client implementation that also implements `eth_call` and there are some similarities to the portal `eth_call` implementation. They run an EVM and lookup the state from a downstream RPC provider. They also use a performance optimization where before executing the call transaction in the EVM they build a transaction access list using `eth_createAccessList` sent to the RPC provider. This access list is then used to prefetch all the expected state lookups concurrently before executing the transaction. Now in order to implement `eth_createAccessList` it requires executing the transaction in the EVM to find the addresses and storage slots touched by the transaction. Unfortunately it doesn't really help for the portal implementation of `eth_call` because we don't rely on a downstream RPC provider which can provide the access list. But I wonder if there is a way to do something similar in our portal clients where we can somehow get the expected addresses and slots so they can be pre-fetched concurrently before and while the call transaction is executing. Does anyone have any ideas on how this could be done?

**sky.cactus** 12:40
There are probably a handful of educated guesses you can make about what a call is likely to touch, but I don't think there is any way to get the full set up front.

**sky.cactus** 12:41
My guess is that you can guess correctly for 80% of cases, but the other 20% are going to be incredibly hard to get right.

**sky.cactus** 12:42
For example, ERC20 transfers are incredibly common and you can probably estimate what reads will be done if you detect a .transfer Calle.

**pipermerriam** 14:30
To echo what Micah already said.

- There's a number of things that can be pre-warmed and fetched concurrently.  `sender`, `to`, the code for `to`.
- In some research that someone did a while back, someone in one of the first cohorts of apprenticeship program which is now EPF, it was found that at least 50% of state access during EVM execution could be predicted ahead of time.

I expect this to be a heavy R&D focus as soon as HEAD (or near HEAD) state is live on the network.

**pipermerriam** 14:32
Yeah, common transaction formats like this are gonna be easy to special case since the lookup pattern is predictable

**sky.cactus** 14:33
The biggest trouble with ERC20 and similar is that they don't all have the same memory layout.  I'm not sure how to deal with that, but I think you may need at least 2 round trips (one to get the code, second to use that to figure out where to do the various lookups that are likely necessary).

**sky.cactus** 14:33
That is still likely better than having to do every single lookup sequentially though.

**pipermerriam** 14:34
Oh, reminder that current state network is full trie, and the subsequent planned upgrade for state is to add the flat state so that we don't have to do trie traversal which will have it's own inherent speed increase.


### 2025-02-21

**b.hartnett** 00:33
Yes true, we should be able to guess correctly most of the time.

**b.hartnett** 00:47
The performance could be improved in two areas: 
1. The state network full trie data structure requires many sequential network lookups in order to walk down the trie to get the state - This can be improved by using the flat trie structure so that we don't have to do as many lookups to fetch each leaf.
2. The execution of a transaction is sequential and therefore lookups for different state leafs is done sequentially when it theory they could be fetched concurrently - Perhaps we can execute the transaction in memory without any state lookups, to collect the estimated/approximated touched addresses and slots, we then lookup these leafs concurrently then execute the actual transaction.

**b.hartnett** 00:48
Yes good point


### 2025-02-24

**kevaundray** 10:42
What happens when the total amount of state we need to store is more than the network capacity?

ie if there are 100 nodes whom all signal that they want to allocate 1MB to the network totalling 100MB capacity, but the total amount of data to store is say 200MB

**sky.cactus** 11:05
The network breaks.

**sky.cactus** 11:05
IIUC, it is assumed that the total storage space across the network is `>= state * replication_factor`.

**kevaundray** 12:02
Do you know in what way it breaks and if it’s possible to know what is the network capacity?

**sky.cactus** 12:03
A good question for <@364458974906548225> I think (or at least he can ping the right people to answer).

**kevaundray** 12:35
Would also be interested in the replication factor or maybe the docs that specify it!

**milos88** 14:00
Nobody on the network would store the content, therefore you won't be able to find it if you search for it

**milos88** 14:02
`replication_factor` is not some parameter that is configurable or something...
It's just a ratio between total network capacity and required capacity, that we use as a reliability/discoverability measure, nothing else

**milos88** 14:03
<@427491045308235776> , does this answer your question?

**pipermerriam** 15:10
I think degrades is a better term than breaks in this situation.  Of the network only has capacity for 50% of the data, then only 50% would be available. 

It would be broken in the sense that much high level functionality would not work.  It would be degraded in the sense that you would still be able to retrieve some information. Simple things like some account balance lookups would still work.

**sky.cactus** 16:37
Data is unprioritized right?  There is no mechanism for preferring higher replication factor for "recently touched data" or anything like that?

**kolbyml** 16:55
Nothing on the protocol level, but a client implementation could potentially do that

**kevaundray** 20:27
Yep! Thank you

**kevaundray** 20:28
Is there no way to know when this is the case, without something not working for users?

**pipermerriam** 20:30
Yes, it is very easy to monitor for this condition, and in general, to derive total storage capacity and replication value in the network.

**kevaundray** 20:31
Is the replication factor the same or basically the same for all data?

**pipermerriam** 20:31
In fact, we already do.  

https://glados.ethdevops.io/

This graph on glados shows current replication value.
[attachment: Screenshot_from_2025-02-24_13-30-36.png]

**pipermerriam** 20:32
All data in a single network is "equal", so in history network, headers, bodies, and receipts are all "competing/sharing" the same pool of storage capacity and "equally" reprisented in the databases of the nodes that are part of that network.

**pipermerriam** 20:34
So yes, replication factor in a given network will be the same for all data in that network.

**kevaundray** 20:34
Ah I see, gracias


### 2025-03-20

**milos88** 19:58
There is interesting problem when dealing with ephemeral state content. I wrote short summary and would like people to read/comment on it:
https://github.com/ethereum/portal-network-specs/issues/382


### 2025-03-21

**b.hartnett** 05:01
Is there a write up or draft spec anywhere on the proposed flat state data structure which will be used for accessing the recent state near the head of the chain? I've read this https://github.com/ethereum/portal-network-specs/issues/194 already and I understand that there may be some similarities to how Besu stores state in Bonsai tries using the path based scheme but I haven't found anything the describes what the content keys and values/offers would look like. I assume that ephemeral state content is related to the flat state scheme?

**milos88** 09:51
The ephemeral state content issue is related to the trie-based format.

**milos88** 09:54
We currently don't have detailed spec written down for the flat format. It's something that we should do, but it was never a priority and there are still few minor things to figure out.
<@902806914252021830> , is there somewhere a documentation on the Bonsai trie? Would be interested to look into it

**b.hartnett** 12:17
Sure, I found this blog post very helpful to understand the Bonsai Tries data structures: https://consensys.io/blog/bonsai-tries-guide

**b.hartnett** 12:28
The basic idea is that there is a single trie that stores all the MPT trie nodes but each trie node is stored by the path into the trie instead of by hash of the node. This is the same path that we already use in the state network. The root node path is the empty string. Account leaf paths are the hash of the address. Storage tries are path based as well and the path of each storage trie MPT node is just the (address hash + storage path) if I remember correctly. Storing by path allows you to update the values in place which deletes the old state when new state is applied.

**b.hartnett** 12:30
The trie logs mentioned in that blog post are the state diffs I was referring to


### 2025-03-26

**b.hartnett** 03:41
I've written up an initial idea/proposal on how we might want to structure the content types for the state network flat storage model here: https://github.com/ethereum/portal-network-specs/issues/194#issuecomment-2753135360

**b.hartnett** 03:42
Open to feedback and discussion


### 2025-03-28

**pipermerriam** 15:09
<@240180844130598912> given that there's been a few improvements to trin performance in the last weeks, have you experimented with turning all the state bridges back on again to see how the situation has improved?

**kolbyml** 16:47
What improvements are you referring to?

**pipermerriam** 17:35
https://github.com/ethereum/trin/pull/1700

**pipermerriam** 17:36
https://github.com/ethereum/trin/pull/1662

**kolbyml** 17:38
I already tested/deployed these and the Portal Nodes were still getting congested unfortunately (At least those are my assumptions, which can be confirmed* if we deploy Accept Codes)

**pipermerriam** 17:40
Ok, alternative option? Can you artificially slow down the rate at which the bridges process blocks? How slow do we have to be for things to work?

**kolbyml** 17:41
Is it fine if we try this after `Accept Codes` are deployed? Just because `Accept Codes` remove a lot of the guessing from knowing how our bridges perform.

**kolbyml** 17:42
I am fine running this experiment after `Accept Codes` are deployed, but it will likely be delayed due to requiring the `pv` rollout. Well `pv` has some initial cost, but after clients implement it it should be easier to ship changes in the future.

**kolbyml** 18:15
I remember now, these performance improvements increase the performance of Block Bodies and Receipts on the history network, but not Headers. So these changes wouldn't really make a difference for the State Network. There seems to be a bottleneck around initializing the offer/accept, because Trin is able to send Bodies and Receipts so much faster after those fixes above


### 2025-04-09

**milos88** 21:35
Created PR for the first version of the spec for Head-MPT State network: https://github.com/ethereum/portal-network-specs/pull/389 

I plan to talk about it during next weekly call and clarify things that aren't clear (and maybe justify certain design choices).


### 2025-05-27

**b.hartnett** 12:15
<@240180844130598912> I'm looking at the E2SS file structure and it looks to me like we only store state values at each block without the proofs. Is that correct, we don't store any MPT proofs?

**b.hartnett** 12:18
Sorry not every block, I meant at specific block numbers

**milos88** 12:19
E2SS stores entire snapshot of a state tree, at a given block.
Meaning, you can use it to recreate entire MPT trie, which you can use to create MPT proofs that you need.

**b.hartnett** 12:19
I see, makes sense

**b.hartnett** 12:20
So I guess it can't be used to reply the full state history then right? Because if some state gets created then deleted, or in the reverse order then the state snapshot won't have that data right?

**milos88** 12:22
yes, correct

**milos88** 12:26
basically, we plan to use it in the following way:
1. initialize state bridge at a certain block (using e2ss)
2. execute blocks going forward and gossip state diffs
3. reach head of the chain, follow it, and gossip state diffs

steps 1 and 2 can be used for backfilling the state network as well

**b.hartnett** 12:29
Ok interesting. I guess even just gossiping all the state from each state snapshot would put the majority of the state into the network anyway and then doing the execution and sending state diffs can fill in the gaps

**b.hartnett** 12:31
I was thinking that I would be able to just execute the full history from these files initially, perhaps if they just contained the state diffs (new/updated state) at each block then that would be possible

**b.hartnett** 12:32
Has anyone considered the state diff approach? Because in that case you could avoid the execution of the blocks when backfilling the historical state from these files

**milos88** 13:08
There are tradeoffs. You could go and generate all state-diffs and put them in some e2store format (inluding the MPT proofs). Those files would probably be very big, but it would make bridges very simple.  And this only works for backfilling bridges.

If you want to follow the head of the chain or even to generate these files, you have to be able to execute blocks and create state-diffs. Executing blocks and creating state-diffs is relatively cheap (logic is not trivial, but it's not very expensive operation), so having a bridge do that doesn't seem like a big cost (i.e. gossiping the state-diff is much more expensive than generating state-diff).

**b.hartnett** 13:49
True. Storing proofs for every block would make the files very large indeed and yes we will always need to execute in order to generate the files in the first place or to gossip the head the chain in real time. I see the files use case as just for seeding historical data and it is something very simple that anyone can simply download the files and run a bridge to contribute to seeding content into the network.

**b.hartnett** 13:52
Actually we could have a file format that stores the state diffs without proofs for the entire state history. I think the file sizes would be more reasonable in that case. It would just require starting from genesis or from one of the E2SS state snapshots.

**b.hartnett** 13:56
One downside of the state snapshots if that any two snapshots may contain duplicated state. For example the second state snapshot will likely contain much/most of the state that is in the first state snapshot. So if we regularly use the state snapshots to seed content then we may end up sending redundant state.

**b.hartnett** 13:58
Of course this would only happen if you seed all the state in the snapshot. If you only use the snapshot to initialize your local database before starting the execution then this is not a problem

**b.hartnett** 14:00
<@261161007982968833> Another question about the E2SS format. What is the CompressedHeader? Is this the compressed rlp of the block header?

**milos88** 14:03
> Is this the compressed rlp of the block header? 

Yes, that's correct

**kolbyml** 14:08
The state is massive

**kolbyml** 14:12
If you reconstruct the MPT from an E2SS file you get all the proofs, so it wouldn’t make sense to include the proofs in the archival format

**kolbyml** 14:13
I don’t think it makes sense to store diffs in a archival flat form due to the size. As you can just execute from a checkpoint to the state you need, also the state is just massive

**b.hartnett** 14:43
I wasn't suggesting that we should store the proofs, just asking to clarify my understanding of the file format.

**b.hartnett** 14:46
Yes your method makes sense but does require executing the transactions/blocks in an EVM which is more complex but not a problem once implemented

**kolbyml** 18:11
Well the idea would be that this is an Option of Nimbus EL, you wouldn't use the EVM in the bridge, the EL would be the bridge and gossip a portion of the diff

**kolbyml** 18:12
So if you have a fleet of 100 EL's they could also bridge a small slice of the state every block

**kolbyml** 18:17
You will need a EVM regardless to gossip latest state, so the complexity is required regardless


### 2026-01-30

**abrar1687** 12:14
Hey, Can anyone explain how the witness size is 200 bytes for a single key in verkle trie ? As far as I understand, if key size is 32 bytes and node width is 256, there will be 32 levels of the tree, now as there is no path compression like merkle patricia trie, witness for a single key should contain 32 commitments. Each commitment is a 2D point where each coordinate is 32 bytes. So 32 * 64 = 2048. Where did I calculated wrong ?


### 2026-03-17

**xrs_01** 11:24
Hello people
Is there a producton ready in-browser library for trustless network access?
Absolutely furious that it's so difficult to access the decentralised ethereum network in any way other than centralised gateways in 2026
Defeats the whole purpose

**samyxandy** 13:34
Helios or nimbus trusted proxy ?

https://nimbus.team/about/clients#verified-web3-proxy


### 2026-07-20

**nixo.eth** 22:10
this channel hasn't been used in ~4 months, but more pertinently, the other channels in this category indicate that R&D is not happening on portal anymore. if no one has any objections, will archive in ~48 hours


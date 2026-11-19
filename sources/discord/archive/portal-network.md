# #portal-network

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2021-01-05

**pipermerriam** 16:50
I've been digesting the "on demand state availability" problem over the last few days.  I've got a messy hackmd document and 7 pages of hand written notes trying to write down every facet of the problem.  These aren't well formed for external consumption but I'm working on translating them so that they are.  It's an ugly problem....

At present, I'm seeing a couple of paths forward, none of which are solid.

1. we do it GetNodeData style.  The network is an archive node.  It holds all historical state.  It's a blunt but effective solution.  It side steps all of the complex pieces that arise in other approaches at the cost of multiple different types of inneficiencies.  we could build this today.  It's unclear how hard it would be to make it scale to the necessary performance level.
2. we do it Firehose/RedQueen style.  We try to store data more effeciently using things learned by flat database layout approaches.  We have hard problems to solve like dealing with the imbalanced nature of contract storages.  We have to store proofs alongside the data and update the proofs.  Here we accept complexity as a trade-off for "maybe" making the network more efficient in some meaningful ways.
3. we do something completely new.  Maybe it involves actually changing the core protocol in some way.  We come at the problem as if we had zero existing design constraints and try to find a workable solution and then work back from there towards something viable.

I'm all over the place with respect to how to move forward.  Two days ago I was leaning into option 3.  Before that I've been picking option 2 apart forever and it just consistently feels complex.   Today I'm  leaning towards trying to invalidate option 1 because as maybe it can actually work and if it can.....

**pipermerriam** 16:55
Invalidating option 1 requires something like:

1. getting the count of total nodes in an archive node
2. running the numbers on rough rate of growth (how many new nodes per hour/day/month/year)
3. running the numbers on average size of each node in the trie
4. running the numbers on the number of trie nodes each node in the network would need to hold for the network to be healthy.
5. determining how long it would take to retrieve the necessary state to estimate the gas for a transaction based on number of network round trips and estimated latency of these requests.

This all assumes a DHT of some sort for storing the data.

**pipermerriam** 16:57
The solution isn't viable if:

- It takes an unreasonably large amount of time to run a simple transaction like an ERC20 token transfer.
- The size of the stored data that each node would need to house for a healthy network ends up being prohibitively large such as the network needing to have 100k nodes each storing 100mb of data or something like that....
- Other things.....  (I'm figuring this out as I go)

**holiman** 16:58
Option one is basically 'light client'. Ok done 🚎

**pipermerriam** 16:58
I don't understand that statement, can you elaborate?

**pipermerriam** 16:59
I also just realized that option 1, if it worked, could be a viable way to eliminate `GetNodeData` from the devp2p core protocol....

**pipermerriam** 17:00
Option 1 would be a DHT, where each node stores trie nodes who's hash is "near" them in the network, evenly distributing all of the trie data across all of the nodes in the network.  It's not clear to me how this is "light client"?

**holiman** 17:01
A les client assumes the network has all that may be relevant, and fetches state as needed on demand. It already exists, but has problems actually finding servers to serve them

**pipermerriam** 17:01
Yeah, those aren't the same because LES exists in a client server model.  I'm proposing a homogenous network and no presumption that any node has all of the data.  The DHT provides routing to "find" the network nodes that have the data you want.

**sky.cactus** 17:01
Why homogeneous?

**holiman** 17:02
The trolley-bus was also meant to signify that I wasn't 100% serious

**pipermerriam** 17:02
Ah, that didn't translate for me 😅

**sky.cactus** 17:02
I thought everyone knew what the 🚎 meant.  😄

**sky.cactus** 17:03
More specifically, why are you starting with the requirement that the network be homogeneous?

**pipermerriam** 17:04
Homogenous because the client/server architecture of LES makes it so that it depends on the altruism of a few nodes and doesn't make it possible for the light nodes to contribute back.  By removing the client/server and making it homogenous **AND** making it easy for light nodes to contribute back, my assertion it is that it can work without incentivization.

**sky.cactus** 17:04
Why do you want to avoid incentivization?

**sky.cactus** 17:05
I want to run Ethereum on my phone.  I would rather pay someone with a computer a small amount of money that have to upgrade my phone to the ZX9000 with a 500GB SSD.

**pipermerriam** 17:05
Because the UX sucks and it's also hard problem.  Who's paying.  How do they pay.  Nobody wants to pay for things....

**sky.cactus** 17:06
To me, incentives are better than a homogeneous solution because reality isn't homogeneous.

**sky.cactus** 17:06
I have a phone, you have a data center.  You can store data way cheaper than I can.

**sky.cactus** 17:07
I save money by paying you, instead of upgrading my phone.

**pipermerriam** 17:07
Right, but wouldn't it be nice if 100k lightweight clients (1 CPU, 100MB of memory, minimal bandwidth) running on a myriad of different devices were able to support the network....

**sky.cactus** 17:08
You can achieve that by constraining the network sufficiently.  😄

**pipermerriam** 17:08
I'm looking for  a solution that would actually allow you to make a meaningful contribution with a raspberry pi plugged into a consumer grade internet connection.

**pipermerriam** 17:08
And I'm not sure it's possible, but I haven't seen anything that convinces me it isn't possible.

**sky.cactus** 17:08
As seen by PoW, specialized hardware is just so many orders of magnitude better at specialized tasks that you'll never be able to make it so the raspberry pi is *reasonable* on a network with data centers.

**sky.cactus** 17:09
You can constrain the network such that the pi *can* function, but it seems better to allow the network to grow by leveraging specialization where we can.

**pipermerriam** 17:10
<@!301186049323958275> I agree that specialized hardware can do these things well.  I'm not arguing with that.  I just think there's a different way and that's where I'm focusing my efforts right now.

**dryajov** 17:10
I disagree, eth2 runs on a raspberry pi and does a lot of the things that a network like this would do

**djrtwo** 17:11
I don't believe homogeny in this context means that all clients will be the same and serve the same amount, but that small and large clients can both produce and consume

**djrtwo** 17:11
the les server *is* the network rahter than particular nodes

**sky.cactus** 17:11
I also suspect it is possible to build a state network that would distribute data replication across a large number of nodes without requiring they all store everything.  I just suspect it isn't worth it compared to a world where we leverage specialization and incentives.

**pipermerriam** 17:12
I will happily/begrudgingly look at an incentive based solution, I'm just not personally going down that road at this time.

**sky.cactus** 17:13
ETH2 also doesn't do much at the moment.  🙂  In particular, it doesn't have much state nor complex and frequent state transitions.

**dryajov** 17:14
<@!364458974906548225> (sorry, I still owe you that writeup) - just a quick recap of what we attempted with mustekala, which is very similar to this:
- We did more or less the same ting you're suggesting with splitting the state into chunks/subtries and storing them on nodes close to the chunk/subtrie
- We kept those subtries up to date, by propagating updates to them over pubsub (gossipsub)
- The big issues is contract storage, which potentially requires a change to the patricia merkle trie to something more predictable/balanced

**pipermerriam** 17:14
I think I wrote off the DHT/`GetNodeData` based solution a while back because `GetNodeData` has been a "thorn in the protocol's side" for a long time, and the inefficiencies bothered me.  But after spending time this last week going back over thing, those inefficiencies feel reasonably given the complexities I've run into every other way I've tried to come at the problem.

**dryajov** 17:15
overall, the model works, like I said, the issue is with the unbalanced nature of the patricia trie

**pipermerriam** 17:15
> - The big issues is contract storage, which potentially requires a change to the patricia merkle trie to something more predictable/balanced
Yeah, this is the wall I run into over and over again and I haven't seen a way around it

**djrtwo** 17:15
does code merkilization fix that?

**dryajov** 17:15
My conclusion was that this wouldn't be possible without a protocol change

**pipermerriam** 17:16
I have even thought about dividing the problem in two.  One network for accounts, and then try to figure out the contract storage separately.

**dryajov** 17:16
a binary merkle trie for example or going all the way with ssz

**pipermerriam** 17:16
I'm leaning this way too

**pipermerriam** 17:17
also, `SELFDESTRUCT` seems really hard.  Did you have any thoughts on how to deal with a contract with huge storage that wipes itself?

**dryajov** 17:18
no, but I don't think it's a problem, the network stores a snapshot of the data, so for block 12345, contract AAABBBFFF, will be there, but for block 67890, it wont...

**pipermerriam** 17:19
would data simply "expire/naturally-fall-off"?

**dryajov** 17:19
the snapshot tracks the block essentially

**pipermerriam** 17:19
or is the network an archive node?

**dryajov** 17:19
you can do either, there might be different types of nodes, historical nodes will hoard all the states, others will cache more recent stuff...

**dryajov** 17:20
the beauty of this approach is that it allows for all sorts of clever/flexible schemes

**dryajov** 17:21
casual nodes might for example serve/store some chunks that they've recently used that other nodes would request from it

**dryajov** 17:21
think of it as a dynamic cdn

**s1na** 17:21
sth like merging storage tries and the account trie?

**dryajov** 17:22
well, the problem is in the data-structure itself, the patricia trie is unpredictable

**dryajov** 17:22
so chunking it becomes a real issue

**dryajov** 17:23
as for what data goes there, it really doesn't matter as long as it's uniform/predictable enough

**pipermerriam** 17:25
<@!453997683431178243> any thoughts on the less fancy DHT+`GetNodeData` approach.  Anything that you know of that firmly stands in the way of it working?

**dryajov** 17:25
basically storing individual nodes?

**dryajov** 17:25
I don't think so, it might actually not be such a bad idea

**pipermerriam** 17:25
I recognize that it sucks to have to make ~7 round trips to get down to the actually account, walking your way down the tree....

**dryajov** 17:27
so, anecdotal, but we tried this with IPFS/IPLD, essentially mapping the merkle patricia on top of IPLD and that was the killer issue - too many roundrips

**pipermerriam** 17:27
but it also side steps:

- chunking
- updating proofs
- needing proofs at all for most things
- dealing with imbalanced contract storage

**dryajov** 17:27
yeah, as I remember it now, we landed on chunking precisely because of the roundtrip issues

**pipermerriam** 17:28
Yeah, at 50ms per round trip which is probably generous in many contexts, thats 350ms per account lookup, which probably translates to 3-10 seconds for a very simple ERC20 transfer...

**dryajov** 17:28
honestly, I think the chunking approach is actually not as hard to implement at all, given that we have a better merkle data structure to work with

**pipermerriam** 17:29
That doesn't solve the imbalanced nature of contract storage does it?

**dryajov** 17:29
yeah, I mean with the addoption of a more balanced structure

**dryajov** 17:29
wasn't there a proposal to use a binary merkle trie?

**dryajov** 17:29
how far out is that?

**pipermerriam** 17:30
not close

**dryajov** 17:30
😦

**pipermerriam** 17:31
soonest, next fork after berlin if it gets seriously prioritized.  maybe more realistically the one after that as the soonest....  It's a significant change/migration

**dryajov** 17:32
hmm, yeah I'm honestly not sure if we can do this without that, that was the major blocker I ran into

**dryajov** 17:34
so, I think without going down that rabbit hole, option 2 might be a viable stop gap solution

**pipermerriam** 17:36
I *think* that I'm going to focus on trying to eliminate option 1 because otherwise I'm going to keep coming back to it when I dead-end elsewhere

**pipermerriam** 17:38
Even if it takes 30 seconds to do gas estimation on a transaction.....  it isn't the only option people have.... and maybe it can even serve as the foundation for a layer on top of it that can do it more efficiently

**dryajov** 17:39
yeah, thats not a bad path forward, tbh

**dryajov** 17:40
some/most of it can be reused I suppose

**dryajov** 17:40
also, keep in mind that we attempted to do this on top of IPFS/IPLD and that might have added additional overhead

**dryajov** 17:41
tho I still think that most of the overhead is simply from the amount of roundtrips themself

**pipermerriam** 17:44
<@!211091239112671234> curious to know whether such a network that could effectively serve `GetNodeData` requests would be compelling for use with SNAP

**pipermerriam** 17:44
(let me know if there's someone better for me to direct that question towards)

**holiman** 18:02
Maybe I'm not understanding the full context of the question. But snap is good for serving parts of a large trie, in chunks of leafs, trustlessly. Snap is less good for serving small portions of state efficiently, since then the proofs take more space than the data

**holiman** 18:03
Clarification: good for transmitting maybe 20k leafs per chunk

**dryajov** 18:03
whats snap if you don't mind me asking, it sounds pretty interesting

**holiman** 18:04
https://github.com/ethereum/devp2p/blob/master/caps/snap.md

**dryajov** 18:04
thanks!

**holiman** 18:05
Merged into geth, coming in next release. The next generation sync as far as geth is concerned

**pipermerriam** 18:38
<@!211091239112671234> My question was targeted at a mechanism of SNAP sync, not the actual protocol.  My understanding is that SNAP gives you a snapshot, but that snapshot ends up with some holes in it.  So, `GetNodeData` is used to patch up these holes.  Which prevents us from dropping `GetNodeData` from the `eth` protocol.  My question is: supposing there was a DHT that could serve `GetNodeData` style requests, is there enough interest in getting rid of `GetNodeData` to migrate that mechanism onto this new imaginary network.

**holiman** 20:13
Snap doesn't rely on eth getnodedata

**holiman** 20:15
See https://github.com/ethereum/devp2p/blob/master/caps/snap.md#gettrienodes-0x06

**holiman** 20:15
> Requests a number of state (either account or storage) Merkle trie nodes by path. This is analogous in functionality to the eth/63 GetNodeData, but restricted to only tries and queried by path, to break the generality that causes issues with database optimizations.

**pipermerriam** 20:33
Am I correct that a previous iteration of SNAP did use `GetNodeData` or did I just pull that from thin air?

**holiman** 20:56
Maybe a very long time ago

**holiman** 20:58
And originally it wasn't by-path requests, but by-hash, like getnodedata


### 2021-01-06

**pipermerriam** 02:39
I need to do some thinking.  I realize I don't think I've explored the idea of still exposing the full trie (both leaves and intermediate nodes), but addressing them by their path in the trie.  Not at all clear how to do that and still side-step the problem of contract storage being imbalanced.

**pipermerriam** 02:40
All of my exploration into solutions that use trie paths (either intermediate or full paths to the leaf nodes) have only dealt with intermediate nodes as part of proofs.

**_shemnon** 16:09
Would we also need to pair paths with block hashes for those paths?  Addressing trie nodes by hash had the implicit point in time semantics and would always be the same, whereas location will change over time.

**pipermerriam** 16:11
Yes. Those are the complexities that arise once you start addressing using trie paths. I'm trying to find a way to layer some sort of indexing scheme on top of the node by hash base layer.

**pipermerriam** 16:15
Unrelated. There may be a "thundering herd" problem for the unlucky nodes in the network that end up closest to the most recent state root or holding the state root for a popular contract.

**holiman** 16:26
Yes, it becomes tied to root hashes (not blocks per se (in the case of e.g. clique, where the same root can repeat itself)). The same problem is already present in fast-sync today, where we have to move the pivot point, as the remote part prunes older states

**holiman** 16:26
So, for snap aswell, we need to move the pivot from time to time

**holiman** 16:27
(and that's really the basic reason why a snap sync doesn't wind up with a complete trie, but a mismash of individually verified slices of tries)

**pipermerriam** 16:27
Supposing we have a DHT that houses all historical trie nodes by their hash...  (`node_hash -> node`)

IIRC the current trie requires traversing down ~7 layers till you hit the leaves where the account information lives.  That means 7 network round trips to get account data.

The more efficient scheme is to do this as `(state_root, trie_path) -> node`.  This allows bypassing the intermediate nodes at the cost of 1) needing an accompanying proof and 2) losing de-duplication for trie nodes that don't change since the network would need to house a new record for each state root, regardless of whether the node changed.

So maybe we can do this as layers:

- layer 0: `node_hash -> node`
     - data is "durable" and the network is designed to house all the historical data without any concept of expiration
- layer 1: `(state_root, trie_path) -> (node + proof)`
    - data is "ephemeral" expiring relatively quickly, typically only available for recent blocks, not necessarily available for all trie paths, maybe only lazily added to the network as it's accessed by someone.

So a consumer of data in the network might use the scheme of first attempting to hit layer-1 and then falling back to layer-0 if the data they need can't be found in layer-1.  And then, if they do fall back to layer-0, they can pipe the discovered data into the layer-1 network.

**holiman** 16:30
Have you done any sort of modelling on the feasibility of storing trie hashes in a DHT. Like, if we have 2K modifications per 14 seconds, how large/small would such a DHT need to be? What kind of network RTT's would be required to manage that kind of rapidly changing data? Spontaneously, I get the feeling that it might not be practically doable, but I can't back that with any kind of scientific reasoning

**pipermerriam** 16:38
That's what we're working on now.  Trying to nail down accurate numbers to prove/disprove feasibility.  I agree that it could very realistically exceed some level of reasonable bounds.  I'm guessing we're looking at >1billion hashes which is an annoyingly large number.

**holiman** 16:49
Yeah, 650M+ in a single trie.

**pipermerriam** 19:28
Rough numbers just using the current state (not archive because I don't know how much bigger it would be).

Assuming each node in the network stores 1GB of data, 700 million trie nodes, 320 bytes average per trie node, 10x replication factor

we would need a network of ~2,000 nodes to store this data.  That number is larger than I like and the individual node responsibilities are more than I'd prefer (1GB is too much for casual user).  But it doesn't eliminate this as a potential solution.

**pipermerriam** 19:30
320 bytes average per trie node is a really rough estimate too.  32 bytes for the hash, full intermediate trie nodes are about 512 bytes, accounts are about 128 bytes, contract storage entries are 32 bytes.  320 bytes seemed like a decent filler number that probably over-estimates the real value.

**dryajov** 19:55
> Like, if we have 2K modifications per 14 seconds, how large/small would such a DHT need to be?

I can think of two possible solutions for fast mutating data. They both assume that the trie is chunked tho.

1) Use gossip channels to distribute updates. Suppose that the trie is chunked using a prefix - iirc using 4 nibbles as a prefix yields 64K chunks (for the state trie). One way to keep the sub-tries/chunks updated is to propagate periodic updates over gossip channels (gossipsub or similar for example). As long as the latest state root is known, it should be possible to verify that the update, which can be a full chunk or a delta, is valid. No node in the network would subscribe to 64K topics, but with enough nodes it should be possible to cover the entire range.

2) Assuming that the trie is chunked as in 1). Suppose that instead of storing the data on the DHT, it's used as a finger table that points to nodes that store that sub-tries/chunks. Now, the DHT doesn't need to be updated with changes to the state at all, nodes simply announce that they provide a subtrie(s) and keep it updated out of band, for example using a full node or even option 1), which gives us a hybrid approach.

**pipermerriam** 20:01
Under the `node_hash -> node` scheme, I'm pretty sure data ingress won't be a problem.  I don't have hard numbers to back this up, but based on the network size and number of nodes coming into the network I am reasonably confident that this won't be the bottleneck (but I'll be looking to back this up with hard numbers)


### 2021-01-08

**pipermerriam** 21:08
We're starting to try and disprove the approach that I'm going to start referring to as the "GetNodeData DHT".  A DHT that simply stores all trie nodes by their hash.  We have a few open questions that we are going to try and get concrete answers for:

1. At expected latencies and number of networking round trips required to retrieve trie data, how much time do we expect it to take to do gas estimation for transactions.  Basically, is the network going to be fast enough.
2. Understanding cold state.  The simplest network design simply has cold state being discarded from the network when the network is "full".  How much of the state is cold after 1k/10k/100k/1M blocks?  How often do transactions touch cold state?  If the network loses cold state occasionally how much impact will it have?  How difficult will it be to detect and then patch up missing parts of the state?
3. Coming up with hard numbers on data ingress.  How many trie nodes per second does the network have to ingest to stay up-to-date with the latest state?

These should inform whether this approach is viable.

**dryajov** 21:11
I agree that this is a good thing to try out, the assumption (confirmed by some early experiments) has been that this wont scale, but it just might 🙂 👍

**pipermerriam** 21:24
Yeah, the latency numbers for doing gas estimations are the first priority because they are the primary place where performance is going to make or break this approach.


### 2021-01-09

**pipermerriam** 00:35
If it doesn't work out, the next most promising avenue would be to do the account trie using the method you described above with subtree proofs housed in the DHT that are kept up to date and then to do contract storage via a separate mechanism.  In theory we could do contract storage the naive `node_hash -> node` way, and do accounts the more complicated but efficient way.  My gut says that if the GetNodeData DHT is too slow, but not by a significant margin this could gain us the performance necessary to push it across the line.

**dryajov** 00:37
Yeah, the cool thing is that it seems relatively simple to try out

**pipermerriam** 00:39
Means we have one more thing to measure which is the porportion of typical transaction reads that access storage vs account data so we can grok how significant each of the two play into overall execution cost.


### 2021-01-12

**__lithp__** 03:07
Taking out a reservation: I'll be spending this week working on (2). TurboGeth has a mechanism for running analytics over the chain, I'll be trying to get something working which goes from block # -> list of touched accounts and storage locations. From there we can easily figure out things like how cold each access is and how quickly the network can forget things without losing track of important data

**guilhermesalgado9479** 09:06
> I'll be trying to get something working which goes from block # -> list of touched accounts and storage locations
<@!296630428754771968> would that also allow us to answer to (3)?

**__lithp__** 09:14
Yes, good point, seems like it's most of the way there!

**guilhermesalgado9479** 11:35
I was going to work on that, but probably no point then

**nick.ghita** 15:20
> TurboGeth has a mechanism for running analytics over the chain
<@!296630428754771968> what mechanism are you referring to here? like a custom script/lmdb to iterate through the "change sets" table? or is there a native tool in turbo-geth that i'm missing?

**guilhermesalgado9479** 16:14
<@!364458974906548225> since <@!296630428754771968>'s work is likely to answer (2) and (3), I set out to investigate (1) and think about how I'd approach it, but I'm a bit lost so I'd appreciate if you have any suggestions

**pipermerriam** 16:26
I know I should know, but where are we getting these numbers from?

**pipermerriam** 16:26
lol, never mind, I scrolled up

**pipermerriam** 16:29
I think we can do a simpler version of what Jason did for beam sync.  

Take a look at the PausingVM thingy here: https://github.com/ethereum/trinity/blob/65609f8fda7d880c0efe859ea84a7d0935c02edb/trinity/sync/beam/importer.py

**pipermerriam** 16:29
We'd want to have some set of representative mainnet transactions that we use as benchmarks.  simple value transfers, ERC20 transfers, more complex uniswap stuff....   things like that

**pipermerriam** 16:30
We'd want to be able to run the transactions once to collect all the state needed, and then run them again injecting artificial latency each time we go get some state.

**pipermerriam** 16:32
We can probably drop the `async` complexity entirely and just do blocking calls

**pipermerriam** 16:33
<@!482518216019542016> ^  let me know where you've got questions

**nick.ghita** 16:35
it seems to me like brian's work might also provide some (rough) insight into #1? if all we're looking for is a very general relationship between # of db tries hit / unit of gas?

**pipermerriam** 16:37
There is overlap, but I think there is still value in seeing if our numbers line up when we come at things from different directions.

**pipermerriam** 16:38
Also, if you're using Py-EVM, lets make sure we get good timing numbers on the execution parts, specifically mega-gas-per-second, so that we can adjust our numbers to what would be expected on a faster EVM implementation.

**guilhermesalgado9479** 16:38
ok, I was thinking you wanted to analyse a more extensive dataset, which, AIUI, would require modifying the evm of a fully synced geth node. I should be able to get started, but I'm sure I'll have more questions soon

**nick.ghita** 16:39
i've been exploring nethermind which seems to have some tidy built in metrics - but i'm still trying to figure out if it's possible to adjust the metrics collection for a /tx execution - https://docs.nethermind.io/nethermind/ethereum-client/metrics/modules/store

**pipermerriam** 16:41
<@!482518216019542016> yes, a decently extensive dataset of representative mainnet transactions is what I'm wanting.  I just listed a few examples.

**pipermerriam** 16:44
Another thing with the latency numbers.  It's looking like it may be possible to model the Account trie using a more efficient `(state_root, trie_path) -> trie_node` structure which would allow us `O(1)` lookups on accounts.  Contract storage would still be `node_hash -> node`.  It would be nice if we could see both numbers:

- How many network round trips if everything is `node_hash -> node`
- How many round trips if account lookups are `O(1)` and contract storage is `node_hash -> node`

Also, we should assume that trie nodes are cached during speculative execution.  First account lookup may end up requesting the state root node, next lookup shouldn't have to re-fetch that node.

**pipermerriam** 16:46
<@!453997683431178243> would it be accurate to say that the account trie can be done using the more efficient mechanism and that we could model accounts efficiently and contract storage the other way?

**pipermerriam** 16:46
(based on your previous work)

**dryajov** 17:52
If I understand your question correctly, I think both should be modeled the same way. The difference between contract storage and account storage is that contract storage has one more level of indirection, because you need to first lookup the `(state_root, trie_path) -> trie_node (ie account?) -> storage_root` and from there do the mapping to the specific storage keys/addrs using `(storage_root, trie_path) -> trie_node`. So I guess the question is why use two different methods to fetch relatively similar data?

**pipermerriam** 18:14
Why use two methdos:

The account storage is balanced so we can reliably distribute the data evenly around the network using the trie path.

The contract storage is imbalanced and there's no known mechanism that I'm aware of that lets us distribute the data evenly around the network if we do it based on `(global_state_root, account_state_root, trie_path)`.  But if we do contract storage the "naive" way of `node_hash -> node` the data can easily be distributed evenly around the network.


### 2021-01-13

**nick.ghita** 11:22
Here's the approach I'm considering for #1. Sync a nethermind node, expose jsonrpc server & metrics - then restart sync at block xxx with max peers set to 0 (effectively pausing the sync). then call `eth_estimateGas` with a various set of common txs & collect data from the reported metrics (# of state read/writes, # of storage read writes, # of trie operations, etc.) for the corresponding tx. I've tested this all locally on a small scale (without a fully synced node) - and the plan appears to be working as expected. But if anybody would like to help validate/invalidate this approach before I replicate this on a fully synced node, that would be great


### 2021-01-15

**__lithp__** 01:18
I'm making some progress on (2) and (3), have a couple hundred lines of go which have TurboGeth read from the database and trace blocks and emit the set of touched accounts: 

Currently working on making sure I haven't missed any places it reads from the database, then I'll be ready to run it over the last million blocks.
[attachment: Selection_289.png]

**__lithp__** 01:19
Does anyone have ideas for what format would be useful for sharing this with others? I think this dump could answer a lot of different questions and it might make sense to work on them in parallel. My current thought is to build and share a sqlite file with a schema which looks like a bunch of (block #, touched account) rows ?

**pipermerriam** 02:30
We can iterate on the format.


### 2021-01-20

**guilhermesalgado9479** 15:20
An update on where I'm at with the ddht-performance work:
- Implemented a basic GetContent/Content, which simply looks up the content for the given key and responds with it. Using a FileSystemContentStorage with a set of 10k items
- Initially used the existing APIs that keep track of responses, but that seemed to add too much overhead on the node generating traffic, causing timeouts and other issues
- Changed to using fire-and-forget APIs, with bursts of 1k requests and 1s sleep, then the serving node was handling approximately half of the total requests, but the remaining seem to have been silently dropped somewhere because as soon as I stopped the traffic-generating node, the serving node became idle
- With bursts of 100 requests and sleeping 1s, no requests were being dropped
- With bursts of 100 requests and sleeping 0.2s, again I started seeing a lot of requests dropped

**guilhermesalgado9479** 15:22
<@!364458974906548225> whenever you have time it'd be great to have a call to talk about next steps

**pipermerriam** 17:28
<@!482518216019542016> sure, just getting started with my day at the office.

**pipermerriam** 17:29
still available for a call or do you want to schedule it for another time?

**pipermerriam** 17:29
digging up the 1/2/3 list from higher up in the chat:

1. At expected latencies and number of networking round trips required to retrieve trie data, how much time do we expect it to take to do gas estimation for transactions.  Basically, is the network going to be fast enough.
2. Understanding cold state.  The simplest network design simply has cold state being discarded from the network when the network is "full".  How much of the state is cold after 1k/10k/100k/1M blocks?  How often do transactions touch cold state?  If the network loses cold state occasionally how much impact will it have?  How difficult will it be to detect and then patch up missing parts of the state?
3. Coming up with hard numbers on data ingress.  How many trie nodes per second does the network have to ingest to stay up-to-date with the latest state?

**pipermerriam** 17:33
To test 3: we need a scheme for how we'd push data into the network after each block.  We'll need DOS protection.  We can assume clients have the block header and thus, the state root.  I think that we need to:

- 3.A: Sketch out how the data will flow into the network in a manner that a node with the block header can verify the data against the state root before storing it.
- 3.B: Figure out how to produce this data (modified geth/nethermind/etc?) and pipe it into the network
- 3.C: Setup a testnet and actually do this at a small-ish scale

**pipermerriam** 17:35
One piece of this is establishing a gossip mechanism for the DHT.  So going out and finding established methods of doing gossip in DHT networks needs to be done as well.

**guilhermesalgado9479** 18:10
<@!364458974906548225> can we do it tomorrow before the stand-up?  I'm a bit confused, though, as before you'd said the goal of this was to "[...] measure how many messages per second nodes can send and receive and use that as a baseline for expected network performance and latency", so that is why I was playing with these bursts of requests


### 2021-01-23

**__lithp__** 01:18
I have some preliminary results for (2), I'm looking into how cold each touch is:

```
(turbo-api-examples) brian@pop-os:~/turbo-api-examples$ ./plot.py                                      
lastBlock=10980418
found all touches in this block. len=365
min=     1.000 max=     4.014 count=131
min=     4.014 max=    16.114 count=50
min=    16.114 max=    64.687 count=44
min=    64.687 max=   259.672 count=28
min=   259.672 max=  1042.392 count=10
min=  1042.392 max=  4184.441 count=11
min=  4184.441 max= 16797.463 count=57
min= 16797.463 max= 67429.498 count=13
min= 67429.498 max=270680.000 count=5
min=270680.000 max=       inf count=1
reads too old to track: 15
```

Each line is a bin. The first bin records every access which touches an account last touched 1-4 blocks ago, the next bin counts every access which touches an account last touched 5-16 blocks ago. I've only run it over the touches which happened in block 10980418, and I'm not able to attribute any touches which happened more than ~300000 blocks ago, and I was working off of a corrupted tg database so I don't have much confidence in this data. It's coming together though, once I have a fresh tg (which should be later today 🤞 ) I'll be able to re-run the analysis and come up with numbers I'm more sure of. This is interesting though if it's true! Just in a single block we're already found ~16 reads which access state last accesed 270k blocks ago

**lightclient** 04:23
<@!296630428754771968> this is cool! can you share how you generated the data?


### 2021-01-25

**__lithp__** 04:15
Absolutely, I have ~500 lines of go in a script which traces block execution using turbogeth, and another ~60 lines of python to analyze the results. I'll share them this week!

**lightclient** 04:42
Great, thanks!

**pipermerriam** 22:24
Nice analysis.  Will be good to get the results validated for correctness.  It doesn't mean very much but, I think this lines up with my "gut".  It'd be nice to ratchet this up to a million blocks or so to see how the long tail behaves.  Same with just having a list of block numbers and the "oldest" state touched in each.


### 2021-01-26

**sky.cactus** 15:45
Is there a stateless call happening right now or in the near future?

**0xraino** 15:45
Yes, in 15 mins

**sky.cactus** 15:46
How does one acquire a link?  I think I got an invite, but I cannot find it now.

**0xraino** 15:46
Let me see who sent it out and get you on the list, for now, here's the link:

**0xraino** 15:46
https://www.google.com/url?q=https://consensysmesh.zoom.us/my/rdrost&sa=D&source=calendar&ust=1612100268106000&usg=AOvVaw1p0VfrTLQa8uoSFm9PeC6F

**nick.ghita** 16:34
i've put up a small dashboard with preliminary findings from looking into how often txs access state. https://txstateaccess.herokuapp.com/ i'm considering running the experiment against another block to enhance / validate the findings. lmk if there are any questions or suggestions on how to tweak it

**sky.cactus** 17:06
<@364458974906548225> Where can one find your 3 part blog post you mentioned toward the end?

**pipermerriam** 17:07
https://snakecharmers.ethereum.org/the-winding-road-to-functional-light-clients/

**samwilsn** 17:31
Is there a written description of how the state is addressed in alexandria? Curious to see how that works.

**pipermerriam** 17:58
Alexandria isn't doing state.  It was focused on chain history only

**pipermerriam** 17:58
<@!689161464829050960> right now we're looking at addressing state the naive way, using the node hash of the trie nodes.

**pipermerriam** 17:59
It's simple, it naturally extends to being an archive node, it minimizes individual node responsibility since the data never changes or has to be updated, it side-steps the imbalanced nature of contract storage.

**pipermerriam** 19:13
Some very preliminary results:

1. It looks like `GetNodeData` style DHT lookups for state data for common transactions are going to be doable in a reasonable amount of time.  Using the estimates of 100ms per lookup, and measurements of mainnet transactions showing us that most transactions are touching less than 50 trie nodes, that gives a 5 second rough bound on total time to do gas estimation.  There are optimizations that can likely cut that number in half reasonably easily.

**pipermerriam** 19:14
So the conclusion there is that we need to do more measuring to validate the numbers on a larger sample size, but if the numbers hold, a `GetNodeData` style DHT with 100ms average latency for looking up a single trie node will be usable.

**pipermerriam** 19:18
2. We need to look closer at data ingress.  DHT packet sizes are roughly 1kb (1280 bytes-ish).  In the hexary trie, we expect the first 3-4 layers of the trie to be completely full in mainnet.  A "full" node is 16 * 32 byte hashes -> 512 bytes per full trie node.  That means our "base" size for a proof against a new trie node is likely on the scale of about 3kb (this needs to be measured).  So we need to figure out how data ingress will work.  The "questions" we want to answer are.  A) How big are the total proof sizes for blocks today, and how big are the individual "proofs" for all of the individual trie nodes that are part of that witness, and B) How do we send these into the network in an efficient enough manner when they don't fit into a single UDP packet.

**pipermerriam** 19:22
3. Brian's work on accessing *cold* state shows that blocks regularly reach deeply into the history.  I believe these results are preliminary and need to be validated, but they match our intuition.  That means that **either** the network must be big enough to be an archive node  **or** we need some kind of garbage collection so that the *cold* state doesn't get evicted since we've found that cold state gets touched quite regularly....    

So that leads to a second question which is to prototype generating exclusion proofs for each block for all for all of the trie nodes that were removed from the trie.  We want to know that we can do this in a sane manner, and that the proofs themselves are manageable in both total size, and when they are split up into individual proofs for each node that gets deleted.

**pipermerriam** 19:26
So our open questions:

1. Larger sample size experiment to validate our assumptions about how many trie nodes individual transactions touch.  Ideally, this would be run across something like 1000 recent blocks, and we could group transactions by their 4-byte selector to measure average number of trie nodes touched for each different type of function call.  <@!439193900096290816> speak up if you're going to continue working to measure something like this.
2. Mainnet block proof sizes.  How big are the overall proofs?  How big are the individual proofs for each trie node at various depths?
3. Garbage collection:  If we do garbage collection... how do we create exclusion proofs for all deleted trie nodes?  How big are the individual proofs for each individual node?  What is our expected worst case scenario for `SELFDESTRUCT` which deletes lots of storage.....

**samwilsn** 20:37
I'm not sure I follow with the deletion/exclusion proof stuff, but that's probably just a lack of understanding on my part. Clients aren't expected to follow the chain when participating on the state network?

On another note, does using the "node hash of the trie nodes" lose locality of contract storage?

**pipermerriam** 20:47
deletion/exclusion proof stuff....  the network has some "total" capacity.  10k nodes, 100mb per node, maximum possible storage.... 10k * 100mb -> ~1TB.  The sum of all trie nodes for all of history comes in at somewhere in the 6TB range.  *if* the total storage of the network is less than the size of an archive node, then the least recently used data will get discarded from the network once it hits capacity....   

The "least" recently touched stuff tends to be part of the active state.  Things like genesis accounts that have never transacted...  So when the network gets full, the things that will go away are going to include pieces of the active state (state that is still part of a recent state root).  Our other research shows us that blocks regularly touch old state (300,000 blocks old or more).  So, if the network isn't big enough to house the full archive state, then at capacity, it will start dropping the *coldest* parts, which will include state that is still part of recent state roots.....

So, if the network is to remain healthy, we either A: need to guarantee that the network has enough capacity to be an archive node or B: actively delete nodes from the network that are no longer part of a recent state root.  Achieving A, in the early days of the network is possible, but it will require massively subsidizing the network with a bunch of nodes that are run by us until the network grows sufficiently large.  Achieving B, is what the exclusion proofs accomplish, allowing us to garbage collect nodes that aren't part of a recent state root.

**pipermerriam** 20:48
I'm not sure what the work locality means in this context.

**samwilsn** 20:50
Maybe locality is the wrong word, but the property that: more of the required data for a transaction can be requested in fewer packets.

**pipermerriam** 20:50
Yes, that's the big trade-off for this approach.  Multiple lookups needed to dig into the trie before you get to the leaf data.

**pipermerriam** 20:51
For accounts this is roughly 7x (7 layers of trie nodes between the root and the accounts at the leaves on average)

**samwilsn** 20:56
Lemme get my definitions in order:
 - active state is any bit of data used to compute the state merkle root for recent blocks, for some definition of recent?
 - old state is still active state, but hasn't been modified/read in recent blocks?
 - coldest state == oldest state?

**samwilsn** 20:57
Wait, so you actually have to do multiple lookups to retrieve a single piece of state?

**pipermerriam** 20:57
Yes, you would need to fetch the state root node, then follow it down until you hit the leaf.  Each step of the way would be a network request.

**samwilsn** 20:57
Oof, that's rough.

**pipermerriam** 20:58
preliminary numbers suggest ~23 lookups for a simple value transfer transaction and ~35 lookups for an ERC20 transfer.  at 100ms per network request, thats 2.3 and 3.5 seconds respectively.  Totally viable for tons of use cases (like estimating the gas in an ultra light client)

**samwilsn** 20:59
For sure! It's well within reasonable.

**samwilsn** 21:00
How effective is `LastUsedDate` as a predictor of "will this item be used in a transaction"? Seemed like you have some preliminary research into that question.

**pipermerriam** 21:03
<@!296630428754771968> might be better suited to answer that question.  I'll refer to this as "how cold" the state is, ranging from 0 meaning it's very warm/hot and was touched in the most recent block to ~11 million for something that hasn't been touched since genesis.  The distribution of what gets touched "appears" to be heavily skewed towards the "warm/hot" stuff with an exponential fall off and very long tail towards the very cold stuff.  We don't know how far that tail goes at this stage.  At least 300k blocks.

**samwilsn** 21:15
Don't feel obligated to answer me immediately, btw, I'm mostly asking out of curiority!

That said, how would the network "age out" the coldest state? If we're using the same radius system from what I read before, wouldn't each node contract its radius as its storage was consumed?

**samwilsn** 21:17
Ah, right. The radius is just for announcements. Each node would be free to evict based on whatever criteria it wants.

**pipermerriam** 22:13
* Model A: Network is just an LRU cache.  New trie nodes get pushed in.
* Model B: Network uses exclusion proofs.  Trie nodes that are no longer part of recent state roots are actively evicted.

Under both models, the oldest un-accessed nodes get evicted when the network is full.  

Under model A the network gets unhealthy if the total capacity is below the threshold needed to store all historical state (archive node).  I believe this number is about 100 TB which maps roughly to a million nodes each offering 100 mb of storage.   If each node offers 500mb then we need 200k nodes, etc.  Trade-offs.

Under model B the network gets unhealthy if the total capacity is below the threshold needed to store the trie nodes for the most recent N state roots.  The value for N is probably 256 but I bet it could be decently larger.  Today I think the necessary storage capacity would be roughly 500GB which maps to 5k nodes each offfering 100mb of storage.

The likely route to model A is to start with model B and then grow the network once it starts gaining popularity.


### 2021-01-27

**rjdrost** 03:05
Thanks to all who attended today's Stateless Ethereum Call #11 for a great discussion! 
Here is the video recording link and password for it:
https://consensysmesh.zoom.us/rec/share/k942Ns_Q0dyNZ1rBktYU9kcWfyAvHAcRfSxf6VL61v7ZJwsJ52og7CfIU3eTWsGV.sjH_gMYvOOSPlZVB Passcode: j7=dgWQ!

**sky.cactus** 04:11
> 3. Brian's work on accessing cold state shows that blocks regularly reach deeply into the history.  I believe these results are preliminary and need to be validated, but they match our intuition.  That means that either the network must be big enough to be an archive node  or we need some kind of garbage collection so that the cold state doesn't get evicted since we've found that cold state gets touched quite regularly....
Why would you need an arcchive node because people are accessing cold state?  Cold state would just need a full node I would think?

**sky.cactus** 04:11
<@364458974906548225>

**pipermerriam** 04:14
Archive node is simpler to build but the more I think about it the more I think we're going to have to launch with "full node" version of the state which only holds the most recent N state roots and lowers the storage requirements by something like 2 orders of magnitude.

**sky.cactus** 04:14
Reading more, I'm starting to think you are using the term "archive node" differently than Ethereum 1 uses it?

**pipermerriam** 04:15
Archive node == can access all historical state tries

**sky.cactus** 04:15
That seems unrelated to accessing cold state?

**sky.cactus** 04:15
For example, a genesis account that has never been touched is part of the *current* state trie.  No need for an archive node to access it.

**pipermerriam** 04:15
Correct, they are mostly orthogonal.

**sky.cactus** 04:15
I would consider that the most cold state possible.

**sky.cactus** 04:16
> That means that either the network must be big enough to be an archive node
This is the piece of what you said above that has me confused.

**sky.cactus** 04:16
We went from talking about cold state access to "this means we need an archive node".

**pipermerriam** 04:17
They are related in the context of what happens when the total data stored in the network approaches and exceeds the total storage capacity of the network

**pipermerriam** 04:18
*if* your network has enough capacity, then designing it as an archive node simplifies the design.

**sky.cactus** 04:19
Ah, I think you are saying that things are simpler if you have *no* eviction policy?

**pipermerriam** 04:19
But otherwise, when the network has less capacity than is needed for an archive node, you need to implement garbage collection to ensure child state is not the first thing dropped when the network is operating at capacity

**pipermerriam** 04:20
Yes, things are simpler when you don't need a eviction policy more complex than radius

**sky.cactus** 04:20
Okay, I think I get it.  If we have no eviction policy, everything is fine.  If we have an eviction policy, LRU is easy but it is wrong, so we need something hard.

**pipermerriam** 04:20
Yes!

**samwilsn** 04:32
I suppose the approach we kind of thought of originally, where the state network is more of a CDN for actual archive nodes, is unworkable?

**pipermerriam** 04:40
No, not unworkable, it needs a large network. So we start with the other thing, and then later we can simplify the protocol at whatever point the network grows sufficiently large

**sky.cactus** 04:50
<@364458974906548225> Is your general thought on the non-incentivized state network that if you give people desktop app that is relatively easy to use/simple to run and has low requirements that people will just altruistically run it and help the network because it is easy?

**sky.cactus** 04:51
Kind of like how if you give people a BitTorrent client which lets them download files, they'll generally leave it running to *serve* those files because it requires essentially no extra work on their part.

**pipermerriam** 04:57
Yes, that's the idea, you need the networks to make that type of client and you need that type of client to hold up the networks.

**pipermerriam** 05:00
And once you have them, the chain history network may look really appealing to current mainnet clients as an easy way to drop 150gb of disk footprint, or the state network as an easy way do garbage collect really cold state and just look out up on demand when you occasionally need it.

**pipermerriam** 05:01
They are powerful tools that can make clients way more diverse and way better in numerous ways.

**sky.cactus** 05:47
<@364458974906548225> This may be answered later in your blog posts, but couldn't we address the data indexing problem by just having two new state roots, one for transactions and one for blocks combined with SSZification of block headers and transaction trie within a block?  These state roots would just be the root of a merkle tree that simply maps `blockNumber => ssz_merkle_path_to_block` and `transactionHash => ssz_merkle_path_to_transaction`.

**nick.ghita** 08:22
> speak up if you're going to continue working to measure something like this.
<@!364458974906548225> yup, I'll keep on working on it!

**pipermerriam** 15:16
<@!301186049323958275> IIUC, you are proposing two new pieces of global state.  There would be two new merkle tries.  Miners would need to maintain these tries.  Each block, the transaction hashes and block number would be be inserted into these tries.  The tries would grow larger at each block.

Maybe I'm missing something.  But it seems like given a transaction hash, a light client would either A) need to have their own copy of this trie to do the lookup themselves or B) they would need to ask someone who has the whole trie to look it up and provide them with a proof.

- A: puts too high a load on the light client since managing a copy of these tries would take of many GB of disk
- B: Follows the same flaw that LES suffers from, with light nodes depending on the benevolence of full nodes to serve data

**sky.cactus** 15:25
Whatever mechanism you find to distribute data across light nodes (e.g., distributing by node ID hash or whatever) you could distribute this data as well (for B).

**pipermerriam** 16:39
I think this approach takes the consensus part of the protocol in the opposite direction that we want.  It would add 500MB for the block index and 32GB for the transaction index into the total "state" necessary to validate and execute blocks.  I *think* that this effectively doubles the total amount of state that any node would need to hold.

**sky.cactus** 16:41
Hmm, is it really that big?

**sky.cactus** 16:42
Just for transaction_hash => 32 bytes and block_number => 32 bytes?

**sky.cactus** 16:42
(assuming a tree path is 32 bytes)

**pipermerriam** 16:47
Ballpark numbers.  1 billion transactions, absolute minimal data storage is roughly 64 bytes to map `txn_hash -> block_hash`,  1e9 * 64 bytes -> 59GB if I'm doing correct maths.

**pipermerriam** 16:48
The 32GB is from a level DB database used by geth, I expect there's some compression or maybe its mapping `txn_hash -> block_number` and block number is being efficiently encoded?  dunno.

**pipermerriam** 16:49
Actual number of transactions is in the high 100's of millions but we're closing in on 1 billion fast.

**sky.cactus** 17:37
Huh, your numbers do seem correct, assuming the 1B is reasonable (I have no clue on that).

**pipermerriam** 17:37
https://gist.github.com/pipermerriam/c93a2975fb91d35b12003a87b5443a9c

**pipermerriam** 17:37
```
| Key-Value store | Transaction index  | 31.83 GiB  | 949230978 |
```

**pipermerriam** 17:38
that last item is "number of items"


### 2021-02-02

**pipermerriam** 16:13
I know it's last minute but we're starting to have a weekly call on this topic to update on in-progress work.  Anyone is welcome to join: https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09

**__lithp__** 16:57
For our call today I have a document I want to talk about re some of the cold storage questions: https://notes.ethereum.org/@lithp/HymFXB8gu

**pipermerriam** 16:58
This is also probably relevant for the cold storage topic: https://ethresear.ch/t/alternative-bounded-state-friendly-address-scheme/8602/8

**pipermerriam** 17:00
call linked above is starting now

**pipermerriam** 20:26
We talked a bit about data ingress/egress this morning in the state network.  I think we should start investigating what our gossip network might look like because it seems potentially silly to have A) A "gossip" network for new blocks, transactions, and eventually witnesses  B) A state network with it's own gossip and C) A chain history network with it's own gossip.

Combining the state network and chain history network gossip into the single "One gossip network to rule them all" should be investigated.

**pipermerriam** 20:28
We have no firm architecture requirements but Gossip would likely be either DevP2P or LibP2P based.  We'd want to pay special attention to the network topology to be sure it can work well for both long lives nodes as well as "ephemeral" nodes that may only be part of the network for a few minutes, and everything in-between.

**pipermerriam** 20:30
And there would likely need to be some sort of "capabilities" that each node publishes since different nodes will probably be interested (and explicitely not interested) in certain types of gossip data.

**pipermerriam** 20:31
I think this deserves a new channel: `accessible-gossip` or maybe `flexible-gossip`


### 2021-02-03

**sky.cactus** 03:57
<@364458974906548225> I would like to push back a little bit on your claim that a stateless client today wouldn't be valuable on its own.  I tentatively argue that if we were to build a stateless client of the form we have been talking about, people would still need infrastructure providers like Infura but they would no longer need to *trust* those infrastructure providers.  A user could run a small stateless client (potentially even in their browser) and point that at some infrastructure as a service provider like Infura for data access.  They would not need to trust that the data from this provider is accurate because as a stateless client they would be able to validate all proofs provided by that infrastructure provider.

**sky.cactus** 03:57
As an example, if someone wants to do an `eth_call`, the stateless client would ask the backing infrastructure provider for a proof of the `eth_call`, but that proof could be fully validated by the stateless client in-memory.

**sky.cactus** 03:58
While this seems like a minor thing, it has potential to allow people to use completely untrusted infrastructure providers. We could potentially create a network of infrastructure providers (maybe even discoverable via P2P network in the light clients) that stateless clients can connect to.

**sky.cactus** 03:59
This to me feels like a big win over the status quo, even if we never are able to achieve a fully stateless world like you are imagining.

**sky.cactus** 04:00
Perhaps I'm missing something about the levels of trust required for a stateless client, or my analysis of the utility of an IaaS backed stateless client is incorrect?

**pipermerriam** 14:42
<@!301186049323958275> please correct me if I'm mis-understanding

your argument doesn't seem to be that a stateless client would be useful on it's own (without the extra JSON-RPC functionality).  but rather that we could make a useful stateless client that used block witnesses in combination with a centralized provider to fulfill the rest of the client functionality.

**sky.cactus** 14:43
I suppose that is a reasonable interpretation, and you and I are just drawing lines in different places (but the specific placement of the lines doesn't actually matter).

**sky.cactus** 14:43
Fell free to re-interpret my above as a proposal for a potentially easy path to useful statelessness.  🙂

**sky.cactus** 14:44
I believe such a design would be simpler than some of the designs you have proposed, and thus let us get *something* out the door sooner while we work on a better long term solution (fully decentralized).

**sky.cactus** 14:45
My goals are: trustless and censorship resistant.  I actually don't care much about decentralized, other than that is *often* a good solution to achieving trustless and censorship resistant.

**sky.cactus** 14:45
I believe we can greatly improve trustlessness and censorship resistance by building what I proposed above, and I don't think it requires solving any new hard problems beyond what we have been talking about regarding stateless Ethereum.

**sky.cactus** 14:46
Certainly a lot of engineering still, but mostly just "integration work" rather than "research work" (beyond the stateless stuff itself of course).

**pipermerriam** 14:50
I appreciate these perspectives (still getting my kids ready for school, I'll get you a real response a bit later once my day formally starts)

**0xraino** 14:54
<@364458974906548225> be like: "wait, so I maybe I don't need to pull all my hair out?"

**sky.cactus** 14:55
Heh, I think Piper still needs to pull all their hair out so we can get something better than the intermediate solution I proposed above.  😛

**sky.cactus** 14:55
🧑‍🦲

**pipermerriam** 14:59
The intermediate solution above is actually a nice way to prototype the real thing so I like the idea.  I just am not moved to displace the larger solution with it.

**sky.cactus** 15:00
I am not either.  🙂

**sky.cactus** 15:01
However, I think if we are unable to solve the harder problem of fully functioning light clients, it would still be worth it to build stateless even if it only got us the intermediate solution.

**sky.cactus** 15:02
Basically, I agree with your sentiment that we shouldn't build out a stateless solution that isn't actually useful by anyone.  I only argue that I think this intermediate solution is "good enough" to be useful to a lot of people (compared to status quo) and thus it is worth pushing forward on stateless without waiting to fully solve the stuff you are working on.

**pipermerriam** 15:10
(just to write it out, not to argue as it seems we're not in any real disagreement)
The larger solution:

- fixes the un-enforceable assumption that all clients have the chain history via the chain history network, allowing existing clients to clear out almost 200GB of HDD footprint.
- fixes the un-enforceable assumption that all clients hold the full state, allowing things like stateless clients and UX improvements like beam sync
- gives us actually light clients
- makes building full clients easier
- gives current clients more options for how they build their client functionality.  The client landscape might finally look meaningfully different afterwards
- gives us infrastructure that is well suited to support regenesis or other mechanisms that sweep active state into an official "cold" status.
 
I don't think doing this actually slows down any of the current stateless efforts.  It doesn't de-prioritize anything on the existing roadmap or suggest we slow down work on reducing witness sizes or enshrining witnesses in the protocol.

**sky.cactus** 15:20
Was there a recording of this call?

**pipermerriam** 15:31
No, but call notes available on request (publicly editable so not sharing link in this channel right now)

**pipermerriam** 18:04
<@!301186049323958275> I'm moving this to <#688075293562503241> because it's more applicable there


### 2021-02-04

**__lithp__** 07:13
Here is the (embarassingly research quality) script I used to collect the data: https://github.com/lithp/turbo-api-examples/blob/master/cmd/accesses/main.go

I can polish it up and give you some building/usage instructions if you'd like


### 2021-02-09

**pipermerriam** 17:14
I know we just had the general public stateless call.  More focused call to talk about state availability research happening now: https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09


### 2021-02-16

**__lithp__** 05:14
I'm currently working on figuring out how large the state trie is with and without node deduplication by hash. If we store the trie in the network keyed by (path, hash) rather than keyed by (hash) how much extra space will this consume?

It's taking me a bit to get acquainted with how TurboGeth stores trie nodes but I've got something which can scan through the state. Turbogeth is great! I wrote something a few years ago which iterated through all the state in a Geth node, it took about 24 hours. With TG it takes ~30 minutes. There are apparently 118,498,304 accounts and ~413,901,703 storage items which consume a total of ~5,8GB (not counting any intermediate nodes).

**sky.cactus** 13:47
Hmm, your estimation is that a non-deduped state trie would take up 5.8GB?  Is that "optimal" (meaning you assume that each entry is only path+hash+data and there is 0 overhead for the trie otherwise?

**sky.cactus** 13:48
6GB Feels *way* too low for mainnet...

**sky.cactus** 13:48
Unless perhaps you meant that 6GB *just* for the path+hash (not the actual data)?

**pipermerriam** 15:21
Yeah, that number seems low (6gb)

**pipermerriam** 15:22
Call in 1h38m (weekly research update call)

**sky.cactus** 15:28
Sadly for me, too late for me to make it.  Luckily for you all though as I won't be pestering you with stupid questions!


### 2021-02-17

**__lithp__** 02:08
Hmm, let me go back and look at this. I was only considering the (value), but you're right a more accurate count would be (address, value) for accounts and (address, slot, value) for storage items.

**sky.cactus** 02:15
Isn't that number like 100x smaller than *current state*.

**__lithp__** 02:59
Right now I think I'm slightly overestimating and I'm getting ~31GiB when considering every (address, value) and every (address, slot, value)

**__lithp__** 03:00
I shouldn't be surprised that the hashes are so heavy, but I'm still surprised! Currently writing something to include intermediate nodes in that count

**pipermerriam** 16:11
From a geth node that fast synced:

```
| Key-Value store | Contract codes     | 1.65 GiB   |    342754 |
| Key-Value store | Trie nodes         | 90.95 GiB  | 734913979 |
| Key-Value store | Trie preimages     | 1.48 GiB   |  22404303 |
| Key-Value store | Account snapshot   | 5.28 GiB   | 112674883 |
| Key-Value store | Storage snapshot   | 28.08 GiB  | 395129891 |
```

**pipermerriam** 16:14
I'm not 100% sure how to interpret each of those numbers but my guess is that the snapshot storage doesn't de-duplicate so for the leaf data we can expect something around 5.28+28.08GB  But those 90.95GB of trie nodes are.... large

We'll also have to duplicate contract code....

**sky.cactus** 16:17
What is a storage snapshot in this context?

**pipermerriam** 16:17
Geth's flat database layout

**sky.cactus** 16:17
What is trie nodes then?

**pipermerriam** 16:17
And the storage is the contract storage part (I'm infering)

**pipermerriam** 16:17
geth uses both flat and naive database layouts concurrently IIRC.  I don't know exactly why...

**sky.cactus** 16:17
Oh, trie nodes are non-leafs, account/storage are leaves?

**sky.cactus** 16:18
If so, I didn't previously realize how much more expensive trie maintenance was compared to actual data storage.

**sky.cactus** 16:19
I guess I shouldn't be surprised given that most storage is less than 256-bits, and it will require >256-bits of branch space in most cases.

**pipermerriam** 16:20
Not definitive but I think "Trie nodes" is the full trie, both intermediate and leaf nodes.  and "XXX snapshot" are just the leaf data.  I don't know what preimages are referring to

**ajsutton** 20:04
preimage will be the original key and then it's actually stored in the trie under the hash to ensure an even distribution.


### 2021-02-19

**pipermerriam** 23:36
Does anyone have any leads on prior work done in any of the clients for generating witnesses or state diffs for each block?

**axic3354** 23:37
I think turbogeth had something like that.

**axic3354** 23:39
Back when they published the witness numbers Feb-March 2020.


### 2021-02-20

**ryanleeschneider** 00:13
`trace_replayBlockTransactions` with the `stateDiff` option will give you the state diffs for a block (but no proofs or witnesses): https://besu.hyperledger.org/en/stable/Reference/API-Methods/#trace_replayblocktransactions (available in besu and OE).  For example https://gist.github.com/ryanschneider/804786dae0507a42f3b9cf49f640ed23


### 2021-02-21

**__lithp__** 06:37
Okay, this took longer than I expected but I think I have an answer <@364458974906548225> !

I patched TurboGeth enough to convince it to build the trie for me and emit the hash and size of each node. If I sum up every node (so, if I do no deduplication) I find 715M trie nodes, which cumulatively consume ~52GB of space. When you store nodes by (key, value) you effectively double-count each hash, so adding in all 715M 32-byte hashes gives me a total trie size of ~73GB of space. I believe this covers everything!

When I group all nodes by hash and then sum, to emulate deduplication, I get 675M trie nodes which collectively consume 50.2GB of space (70GB of space once you double-count the hashes)

It seems that like duplication does make a difference but not a very large one, it only removes about 40M trie nodes, or about 3GB of space, we don't have to pay a high price for not deduplicating state.

I'm not sure why these numbers are much lower than what your geth node is telling you. Has your node been running for a while, maybe longer than a few weeks? If the geth node is also storing a bunch of outdated-and-not-garbage-collected-nodes that could explain the difference. It's also possible Geth is storing something slightly bigger than the raw RLP on disk, or that it's counting the size of files on disk and catching leveldb internals.


### 2021-02-22

**pipermerriam** 20:31
<@!296630428754771968> that sounds like it's in the "good news" realm.

At our weekly call tomorrow I want to start mapping out next steps for the state network, probably with some focus on the network component itself and how we model the network.

**samwilsn** 20:32
So address by path, and this dramatically simplifies removing ~~unused~~ unreachable state?

**pipermerriam** 20:32
Yes, it allows for garbage collection that doesn't require refcounting

**samwilsn** 20:33
That is good news!

**samwilsn** 20:34
Does that also reduce round trips while looking something up in the trie?

**pipermerriam** 20:35
I don't think so, since we are addressing by `(path, node_hash)` which doesn't allow you to *jump* down into the trie since you won't know the hash of the node...

**pipermerriam** 20:35
and if we remove `node_hash` then we run into problems with de-duplicating data that is present in multiple state roots....

**pipermerriam** 20:36
Oh, another thing for us to look at...  How would migrating to Verkle Tries effect our plans.

**.vbuterin** 20:39
So I actually think that because each node is so wide, you probably can't practically store them in the current immutable-data-structure style, unless you make a base-16 overlay over them; you would probably have to just store the tree in-place

**.vbuterin** 20:39
Which is not that hard, there's a PoC: https://github.com/ethereum/research/blob/master/generic_in_place_tree/tree.py

**pipermerriam** 20:39
Can you explain what you mean by "each node is so wide"

**.vbuterin** 20:40
Each node in a verkle tree has 256 members (or possibly more, witnesses get a bit smaller if you go up to 2048)

**pipermerriam** 20:40
got it, so the individual "nodes" are just large

**.vbuterin** 20:40
yeah

**.vbuterin** 20:40
And you don't actually _want_ to give people these nodes

**.vbuterin** 20:40
Unless you're passing down the whole state

**.vbuterin** 20:41
You want to give people a proof, and a proof just requires a short chain of commitments plus the proof object

**pipermerriam** 20:43
so at present, to walk down into the trie, you'd fetch all the nodes along the path, which currently in the hexary patricia trie means getting up to 15 "extra" sibling node hashes per node you retrieve.

IIUC, in the Verkle world, that would mean getting at worst 255 "extra" sibling node hashes per node if we did it the "naive" way

And you're saying that the "better" way would be each node would come back with a "committment + proof" that only contains the node at the index we are drilling down through (eliminating the extra 1-255 sibling nodes)?

**.vbuterin** 20:47
by fetch you mean from the network or the DB?

**.vbuterin** 20:47
from the DB you can't avoid fetching siblings, but then again, page sizes are 4 kB anyway

**.vbuterin** 20:48
from the network, the better way would be to have an explicit method to fetch the commitment+proof directly

**pipermerriam** 20:48
Cool, still filling in large swaths of knowledge gaps for Verkle stuff, this helps


### 2021-02-23

**sky.cactus** 15:48
I have a note on my calendar that there is something stateless happening soon.  Is my calendar telling me the truth?

**timbeiko** 15:59
Yes, in 1 minute there's a call!

**timbeiko** 16:00
IIRC it's to discuss the various state rent/stateless/regenesis proposals that have popped up over the past few weeks

**pipermerriam** 16:00
Verkle Tries!

**pipermerriam** 17:02
public stateless call is going long,  will move into our "network research call" here in a few minutes once the public call concludes

**Deleted User** 17:03
Oh, I missed that one

**pipermerriam** 17:04
(it is being recorded, poke robert/joseph after the call and they should be able to give you the recording link)

**Deleted User** 17:04
ok, thank you

**pipermerriam** 17:06
network research call happening in 5 minutes: https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09

**pipermerriam** 20:06
<@!425615769280315392> to expand on the idea of having benevolent nodes regularly "Walk" the full state and gossip it into the network.  There might be value in our previous merry-go-round ideas.  Define an `EPOCH` size.  Use `block.hash` at the epoch boundary to pick a location in the trie to start enumerating the state from...  Walk outwards from that location for the duration of the epoch... rinse-repeat.

This gives us effectively two types of gossip messages.

1. new trie data that was produced in a recent block.  Can we easily validate that data is "new" to the trie?  Validation of this seems to require looking into the previous state root and walking the trie to the location of the new node to see that it wasn't there on the prior state root.... If validation requires requesting data from the network, that probably opens us up to some form of amplification attacks...  which might mean that these type of *ingress* proofs would need to provide both an exclusion proof against the previous state root, and an inclusion proof against the new state root.... which is kind of ugly....  
2. merry-go-round messages.  Validation of these messages would be something like A) is it against the state root for the most recent epoch boundary block and B) is the proven data close-enough to the `block.hash` (what does close enough mean?)

**pipermerriam** 20:07
The merry-go-round concept is in-effective against enumerating large contract storages... so that is unsolved if implemented naively.

**jason.carver** 21:50
<@!364458974906548225> Hm, setting aside the MgR, let's revisit this idea that nodes always rebroadcast valid received data. That seems like a problematic amplification vector for network traffic. Maybe:
1. only rebroadcast data if it's not locally stored
2. a date on every key for the last time it was broadcast, and a non-rebroadcast window since the date
3. something probabilistic, only rebroadcast to <1 peer on average if the data is already present

For reference, this reason for bringing up the full-state scan was to make the LRU version of garbage collection work. In that context, we already had to track the data for #2 above anyway, so it seemed like the natural choice. Maybe things change with deletion proofs, though I'm not sure quite how, yet. We still seem to have to solve the traffic amplification.

**samwilsn** 22:03
Has the DHT poke strategy been completely explored and eliminated as an alternative to gossiping?

Instead of a variable radius, have a fixed radius. More powerful machines would advertise multiple nodeids and radii (not sure this would work in practice, but could work something out with announcements instead.)

As you search for a particular piece of state, record a list of the peers you searched on the way to your target.

Once you find your target data, POKE it back to each of the nodes you searched on the way there.

**pipermerriam** 23:48
<@!689161464829050960> I've considered it but I haven't written anything down for it.  I think this can be done without needing to use a fixed radius as you would learn about the advertised radius of each node as you navigate towards the content and then you POKE it back at the nodes you asked along the way who's radius contains the requested content.

**pipermerriam** 23:49
this has the really beneficial property of automatically replicating/spreading content that is being actively requested


### 2021-02-24

**pipermerriam** 00:09
Zooming out the desired gossip network properties (off the top of my head) are:

- New state data is quickly gossiped to the nodes interested in storing it, in a format that is easily verified by DHT nodes (aka a witness)
- Missing state data (that might be old/cold) can be injected into the network
- Network mitigates DOS via flooding the network with large quantities of random (but valid) state.
- Network mitigates any form of amplification of invalid data.

**pipermerriam** 00:12
There's also stuff like:

- New nodes joining the network can "quickly" discover data within their radius (even really cold data?)
- The more popular a piece of data is, the more likely it will be widely replicated.

**samwilsn** 01:20
How would you discover a node with a huge radius, without the announcement indirection?

**pipermerriam** 01:39
I think that there is a point where expanding your radius beyond a certain amount won't help, so there will be some kind of "emergent" radius (maybe something like 90th percentile) that it makes no sense to extend your radius beyond that because nobody is likely to request data from you.

**pipermerriam** 01:40
So the intend is not to allow for full radius nodes at this point, more that it seems nice to let this number be dynamic.

**pipermerriam** 17:00
Ok, I think I have a workable starting point for gossip.  It's basically identical to the transaction gossip network structure.

- The network is TCP based with long lived connections (libp2p or devp2p)
- Nodes maintain a `radius` which is announced upon connecting to a new node **and** can be updated during the course of that connection.
- Nodes manage their peer pool so that:
    - They first prioritize having peer connections that fully *cover* the part of the keyspace that their radius covers.
    - They second prioritize having peer connections that cover the remainder of the keyspace.
    - They *prefer* connections with nodes that have a similar radius to themselves.
- We use the 3-message pattern of `AdvertiseProofs/GetProofs/Proofs` that is used in the `ETH` gossip protocols
    - Minimal advertisement that data is available via `AdvertiseProofs`
    - Request/response messages to retrieve data advertised.
- Nodes should only advertise data that was interesting to them (If someone advertises X and X wasn't interesting to me, I should not advertise X to my peers).

This seems to fully cover both our new data ingress needs and patching up data that is found to be missing.

Combined with the POKE mechanics that Sam suggested above, I think this gives us a functional starting point.

**pipermerriam** 17:01
This seems to cover the DOS and amplification vectors since gossip messages dead end on any node that isn't interested in the data.

**sky.cactus** 17:02
A client doesn't prefer partial radius overlap to "similar size"?

**pipermerriam** 17:05
The exact semantics of how they balance radius overlap with similarity of size is a little fuzzy at this point.  We want to avoid peer pool churn, but also want to occasionally drop connections with "worse" peers for "better" peers.

**pipermerriam** 17:09
"better" might be definable as equal or greater radius overlap and closer match to local radius, but implementations would need to be careful for griefing since a node could advertise a specific radius just to try and cause pool churn by getting you to drop a connection (which inturn is a vector for eclipse attacks)

**sky.cactus** 17:10
I would love to see an artistic rendition of the radius concept and the peer choice mechanism.

**sky.cactus** 17:11
Out of curiosity, how many dimensions is the "radius" over?

**sky.cactus** 17:11
1d, 2d, 3d, etc.?

**sky.cactus** 17:11
Is it just a section of a hash (1d, a line)?

**sky.cactus** 17:12
Like I handle everything where `hash & 0x000000F000000 != 0`?

**pipermerriam** 17:12
And the more connections a malicious actor has to you via some set of sybil peers, the more knowledge they have about what other connections you would be interested in, so there's a real problem that needs mitigation here.

**pipermerriam** 17:13
I think 1-dimension with the line wrapping around on each end.

**sky.cactus** 17:14
Given the first priority rule, is there a risk that with a sufficient number of nodes you could end up with partitioning because a bunch of nodes just all peer with each other?

**sky.cactus** 17:14
For example, if each node has 256 peers, and there are 256 nodes for a given slice, they would all end up peered with each other and no one else.

**samwilsn** 17:14
I think the peer preference system will need buckets to prevent that, so you peer with some amount of each category.

**pipermerriam** 17:15
I don't think so, because your peers would extend out in both directions on the line, and those peers would have a pool that also extends out in both directions, and so on, so even if all the peers are low radius, they should still form a large interconnected chain of peers (and they should also have some set of peers that cover other parts of the keyspace outside their radius.

**sky.cactus** 17:16
Does the system have a mechanism for ensuring that peer radius doesn't end up in this state?

**sky.cactus** 17:18
Imagine a network with 500 peers on it, but the system was only divided into 4 slices, where the slices were like 0-2, 1-3, 2-0, 3-1.  You would end up with 125 peers on each slice.  If the max-peers for each node was less than 125, they would partition.

**sky.cactus** 17:18
By dividing up into 8 slices you would partition with less than 62 peers per node, 16 slices with less than 31 peers per node, etc.

**sky.cactus** 17:19
So we definitely *can* ensure what you want, but I think it requires knowing how many nodes are in the network and adjusting the slice count accordingly.

**sky.cactus** 17:19
Or do what <@689161464829050960> suggested, which would solve the problem.

**samwilsn** 17:25
I've been wondering about the scenario where:

 - Each node has 99 max peers.
 - Each node has a radius of exactly `R`, where `R <<< 2^256`
 - 100 peers exist initially. Their node ids are all "close" to some middle point `P`.
 - 100 peers are added later. These node ids are "far" from `P`.

Would the initial group of peers ever connect to the second group of peers?

**pipermerriam** 17:36
Well, node ids are random, so the premise is already un-natural since it wouldn't occur without all parties on the network being "weird"

**pipermerriam** 17:38
So for any reasonable scenario, I think there needs to be some  non-trivial portion of the network that you assume has randomly distributed identifiers.

And then there's going to be variability in how long nodes stay on the network.  Some will be always on, many will only be present for some limited amount of time... this naturally creates churn in the available slots each peer has, which should move the *honest* nodes towards the natural equilibrium of being widely interconnected.

**samwilsn** 17:38
Right, but once you have a large enough pool of nodes, you'll end up with pockets of closeness. You could get a segmentation if an ISP goes down for some time, then comes back up.

**sky.cactus** 17:38
How does slice size get determined?  Too small and the network may be missing slices.  Too big and nodes have to store too much.  This changes as number of nodes grow/shrink.

**samwilsn** 17:39
silce == radius? If so, each node chooses their own radius based on bandwidth/storage available

**sky.cactus** 17:40
What happens if you have a bunch of light nodes with very small radiuses and not enough to cover the whole space?

**sky.cactus** 17:40
I guess just accept that the system doesn't work (not enough altruism)?  😬

**samwilsn** 17:49
Yeah, exactly.

**samwilsn** 17:50
Hm, would you want to see:

 - nodes expand their radii to cover the full space, and evict data aggressively; or
 - nodes don't cover the full state, but evict less aggressively?

**pipermerriam** 17:58
I tried generating a graph but it was way too noisy to get any real sense.  I think I know what I need to do to modify my graph generation to make it reasonable.  Gonna try that now

**pipermerriam** 18:00
Yeah, there are degenerate cases like this where total data needs exceeds total network capacity and in those situations we would expect significant service degradation

**samwilsn** 18:24
Have you tried `circo` or `twopi`?

https://mikemol.github.io/graphviz/dot/2018/02/27/graphviz-dot-basics-pt-2.html

**pipermerriam** 18:36
Yeah, I'm playing around with those two.  I'm just finding it complicated to get it to render something that is in any way reasonable.  Seems I either end up with something so massive and cluttered that it just looks like a massive tangled mess, or if I eliminate most of the edges and try to just draw the viewpoint from a few sample nodes, the overall topology no longer gets adequately visualized.

**__lithp__** 20:37
<@!364458974906548225> on the call yesterday you talked about potentially making changes to TG/Nethermind to allow them to support bridge nodes. Just spent a little time brainstorming a JSON-RPC interface bridge nodes could use: https://notes.ethereum.org/@lithp/r1NB6M4Gu

Leaving it here if you have any comments / if there's something about how bridge nodes might work that I'm misunderstanding

**__lithp__** 20:39
hmm, just published, should work now

**pipermerriam** 20:39
working now

**pipermerriam** 20:43
Cursory glance looks like it covers needs, worth trying to actually implement those and see how hard/easy/impossible they are.

**__lithp__** 20:44
It seems like `getBlockChanges` and `getItemWitness` are the ones on the critical path, and they should also be the easiest to implement.

**pipermerriam** 20:47
Regarding the gossip conversation above.

I realize that radius-based state network gossip has one fundamental difference from the same design as applied to transaction gossip.  In the transaction network, there are nodes that exist at the full radius who are actively interested in seeing everything....  In the state network, the only reason a node would have to be full radius is if they are a benevolent bridge node.  Also, we should expect nodes in the state network to have roughly 1000x smaller radius than they might have in the transaction network because there is roughly 1000x more data in the state network....

So there's more work to be done to figure out how significantly this will effect gossip because the network might enter a degenerate state if nearly **all** nodes have very small radius values.

**jason.carver** 21:00
<@!296630428754771968> to fit with Berlin's 2930, maybe `getBlockChanges()`  could return `[(addr, [slot, ...]), ...]`. See https://eips.ethereum.org/EIPS/eip-2930#definitions

**jason.carver** 21:01
Not exactly that the two things interact, they are just packaging the same type of data. Identical structure would be nice, rather than having to remember which is which.

**pipermerriam** 21:02
Also, I distilled some of the high level "network needs" into this document earlier today: https://notes.ethereum.org/Fhh0MKOCRgyDdNcw6a9h6w

**__lithp__** 21:03
Nice catch, unifying formats makes sense to me 👍

**pipermerriam** 21:22
<@!689161464829050960> I just realized a the POKE approach has a problem.  In my model of the network, nodes receive proofs from gossip, validate them against a state root, pluck out the nodes they care about, and discard the rest of the proof.

So nodes can't naively give other nodes their data because they won't have an inclusion proof to provide alongside the data...

In the POKE scenario, it is probably reasonable to assume the client is actually building a proof since they will be walking down into the trie from the state root, meaning that by the time they request a specific piece of state data, they should have accumulated a full proof in their walk.  So a node looking up data, that wants to POKE it back along the search path could be expected to have accumulated a proof for it **BUT** we also know that proofs beyond the 2nd layer of the trie will exceed the UDP packet size since each full node in the trie is 16*32 bytes-> 512 bytes.  So the POKE approach only works if we allow the transmission of the proof to span multiple packets... which is an ugly griefing vectors that aren't trivial to mitigate.... 🙁

**samwilsn** 21:25
Is the griefing attack sending a proof that is invalid only at the last possible point?

**pipermerriam** 21:27
say it takes 10 packets, only 9 show up,  it's a non-attributable fault....  or the 10th packet shows up and only then can you discover that the data was invalid...

**samwilsn** 21:28
And that's a problem because POKE connections would be short-lived, unlike gossip connections?

**pipermerriam** 21:28
or they take advantage of an implementation that allows for 10s timeouts for each packet, sends them all 9.5 seconds apart, and does this from 200x malicious nodes under their control, creating a massive number of concurrent processes all waiting on data.... and crashes then node...?

**pipermerriam** 21:28
Yeah, POKE would have to go over the DHT via UDP packets

**samwilsn** 21:39
I guess I'm trying to wrap my head around why this isn't a problem for the gossip network, but is for pokes.

The key differences are (and correct me if I'm wrong):

 - POKE would either be a blast of UDP or a short-lived TCP connection, while the gossip network would be long lived connections
 - gossip has a bounded set of peers, where poke needs to accept connections from potentially anyone

**samwilsn** 21:40
I would say that a trickling peer is a problem for gossip much more than it is for POKE

**samwilsn** 21:41
You can set an overall timeout for POKE (i.e. the entire proof has to arrive within 30s) but you can't do the same for gossip.

**samwilsn** 21:42
You can drop incoming POKE requests (the same as gossip peers) if you have too many POKE requests active.


### 2021-02-25

**pipermerriam** 00:13
I think we need better numbers on expected proof sizes to be able to evaluate the POKE scenario so that we can know:

- actual range of proof sizes
- can they be divided up so that each message can be verified as they come in (assuming messages are in correct order)
- how man UDP packets do we expect to need

**samwilsn** 04:06
Is making a decision on UDP vs. TCP POKEs actually necessary to make a choice between POKE vs. gossip?

**samwilsn** 04:07
I kinda feel like we can use TCP pokes if the proofs are too big for UDP, and use UDP otherwise.

**sky.cactus** 04:12
I think we are nearly guaranteed that proofs will be too big for UDP?

**samwilsn** 04:45
Sure, so we poke over TCP

**pipermerriam** 14:28
Can you expand on this?  Would we have a new libp2p sub-protocol that's just for POKE?  Node-A wants to POKE Node-B.  Node-A initiates a handshake with Node-B, and once established, sends the POKE payload and then disconnects?

**pipermerriam** 14:33
Also, worth looking at how bittorrent uses TCP and the UTP protocol as well which establishes streams over UDP.

- https://www.bittorrent.org/beps/bep_0029.html
- https://www.bittorrent.org/beps/bep_0003.html

**pipermerriam** 14:46
I linked this stuff before having really read and ingested it.  We can't actually use either of these protocols.  They don't have any encryption, but we might be able to learn from uTP or Quic, both of which IIUC establish streams on top of UDP packets.  I guess doing it over UDP is just as griefable as doing it over TCP.  You could absolutely send 99% of the data stream over TCP and then close the connection which I think would be even more costly since it requires the receiver to open a whole new TCP connection and perform a handshake....

**samwilsn** 15:08
I don't know that much about libp2p specifically. I'd have to look into it. That is general idea I'm trying to suggest though.

**samwilsn** 15:12
Is making the receiver open a new TCP connection that bad?

**samwilsn** 15:21
In any case, I don't think there's much point discussing the transport layer for POKEs until we decide that they distribute cold state to the network they way we want.

**pipermerriam** 15:47
I think POKE does what we want.  We need three mechanisms and I think POKE handles one of them.

1. New state makes it's way into the network via benevolent bridge nodes that push it into the network over a libp2p based gossip network (TBD on how that network topology is constructed, but likely something in the direction of the radius approach that has already been discussed)
2. Missing/Lost cold state is patched up by benevolent bridge nodes.  This mechanism might be the exact same as how new state makes its way in over gossip.  The exact manner in which lost state is detected is TBD.
3. A mechanism to allow nodes that join the network to acquire existing state held by other nodes that falls within their radius.
    - POKE does this, but only for state that is actively being requested.
    - It would be *nice* but maybe not 100% necessary for there to be a more generic "discovery" mechanism.

**pipermerriam** 16:11
The purist in me is really grossed out by the complexity of doing multi-packed UDP, but I think it's better to prioritize forward movement towards a working network and improve the transport options for POKE messages later once the whole system is working.

**samwilsn** 17:49
I think 2 & 3 are actually the same thing, or at least could be implemented in the same way.

How does a benevolent bridge node know if state is lost? They don't, not really.

So either benevolent nodes:

 - Just _exist_ , are discoverable, and provide the state when requested, and POKEs spread that state around; or
 - Publish that cold state back into the network over time (gossip, or unsolicited POKEs?)

**samwilsn** 17:50
I just like that POKEs are never rebroadcast, so we don't need to worry about amplification attacks.

**pipermerriam** 18:19
Probably worth a bit of exploration into the problem space of where the proofs come from for POKE.  It would be really nice if it was easy for nodes to more easily spread the data they are storing to their neighboring nodes.

This does map relatively cleanly onto the mental model I've got for gossip which is a 3-message combo of advertise/request/response.  A node on the network who's well connected to their peers *could* actively push the data they are storing out towards their closest peers but doing so will require acquisition of an inclusion proof against recent state.

I can imagine a network where nodes continually scan through their locally stored data, building updated proofs by fetching the necessary nodes from the network.  Along the way they POKE things back along the search paths since they'll be doing regular lookups and will have acquired the necessary proof along the way.  Then they advertise those proofs out through the gossip network towards their most proximate nodes (who might pass the data onward if they deem it of interest).

**pipermerriam** 18:24
There's also something interesting about proofs going on here.  A *proof* is any collection of nodes that can be assembled into a valid merkle proof.  Each proof will contain some set of nodes `n1, n2, n3, ..., N`, but in theory, only one of those nodes is what is being "proven".  `N` is the node being proven.  `n1, n2, n3, ...` are the supporting nodes that prove it against the state root.  All of the supporting nodes are also "proven" so a proof for `N` is just as valid for proving any of `n1/n2/etc` so it's reasonable to assume proofs in the gossip network  might have some optimal size or construction that makes them maximally useful to the most nodes in the network (thus improving the efficiency of gossip in general).  Maybe there's an optimal proof size that balances bandwidth usage with packaging up as many nodes as possible to be shipped around the network.

**jason.carver** 20:59
Peers that request data still only need the node hash, right? Only the put & delete requests need the trie path?

**pipermerriam** 21:00
No, requests would need to know path since we need to define `content_id = hash(path + node_hash)` so that different nodes with the same hash map to different locations in the network (in order to remove de-duplication)

**pipermerriam** 21:02
anyone doing a GET should have the path.  Anyone doing a PUT/DELETE will be providing a proof alongside the payload (which means the path will be known)

**samwilsn** 21:02
Can't you define `content_id` to be `node_hash` or `hash(path + node_hash)`?

**samwilsn** 21:02
Hm, no, I guess you can't

**pipermerriam** 21:04
Yeah, everything needs to have it's own "unique" `content_id`, allowing lookups using either probably screws with garbage collection and with properly replicating nodes that have the same hash

**pipermerriam** 21:05
If people started just looking things up with `node_hash` then the `(path, node_hash)` items wouldn't get replicated.

**jason.carver** 21:05
Ah, bummer. So that means that you can't use the current `wit/0` to collect all the state for a block, at least without some accounting step in between, and some less parallelism near the root

**pipermerriam** 21:06
I think <@!296630428754771968> work on leveraging turbo-geth to do this is our most promising route.  In theory we could use `wit/0` but you'd need to re-assemble the data into a proof and then derive the paths.

**pipermerriam** 21:07
Our hacky bridge infra probably looks something like TG as data provider, and something new on libp2p to implement gossip and push data into the gossip network that slurps the data out of TG

**pipermerriam** 21:07
Talked with <@!514629735339261993> yesterday about prototyping the libp2p part for us

**jason.carver** 21:08
Right, I'm not talking about building the bridge. I'm saying if you have a particular recent block that you want to execute for some reason, can you use the meta-witness to pre-download all the state?

**jason.carver** 21:08
I'm not really arguing for being able to do hash-only lookups right now

**pipermerriam** 21:08
I think you can still use `wit/0`.  You'd request the state root node, which is at the null path.

**jason.carver** 21:08
Until/unless I come up with a common/valuable use case for executing full blocks (that aren't just for client devs :))

**pipermerriam** 21:08
And then from there, you can build the path elements as you go.

**pipermerriam** 21:09
oh, right, you lose some amount of the paralellism (you just said this)

**jason.carver** 21:09
I was just daydreaming about using the state network to easily test some recent yolo network blocks as I tinker on py-evm

**pipermerriam** 21:09
Still probably a high degree of concurrency that could be thrown at it, just bottlenecked on the first layer or two of the trie

**jason.carver** 21:12
Besides, I think `wit` for v>0 will switch to addresses & slots, and be more compatible with the path approach. (Though we still need to do similar/reverse accounting for actually discovering the node hashes, then)

**pipermerriam** 21:13
We should look at focusing on what our first "deliverable" might be.  I'm only a day or two worth of work away from being able to spin up DDHT nodes with a very primitive implementation of the DHT, something that can store and serve data as a naive key/value store.  Seems like that could be worked on concurrently with the libp2p gossip implementation for data ingress...  Ideally we move away from DDHT towards something like `trin`  but it could be a starting point to bootstrap a simple testnetwork.

**pipermerriam** 21:14
adding an *ugly/minimal/dirty* version of POKE to the DHT would be relatively easy, but only worth doing if there's something actively requesting data from the network.

**jason.carver** 21:15
I think very simple is the first: supporting `eth_getBalance`, (plus nonce, and other things that are trivial once you have the account leaf node)

**pipermerriam** 21:16
might be nice if we were able to structure the network so that it was healthy even if 80% of the DHT nodes weren't part of the gossip network.  Allow data to flow into the network through a subset of the nodes and then  something like POKE + <other-mechanism-for-cold-state> to allow existing data to spread out to new nodes as they join the network.

**pipermerriam** 21:17
That would allow trin to skip the libp2p overhead and more loosely couple the two networks.

**pipermerriam** 21:21
So supporrting `eth_getBalance`, we can ignore gossip, maybe use our own testnet to reduce total state size, or look at using gorlie or something if the state sizes are small enough...  spin up however many nodes we need for a redundancy factor of something like ~5-10x.... push all the data into the network....  

And then start playing with it?  Measure latency?  Gain some understanding on how quickly you can bootstrap into the network?

**jason.carver** 21:22
> That would allow trin to skip the libp2p overhead and more loosely couple the two networks.
Ah, interesting

**pipermerriam** 21:23
I don't have a clean solution though for how cold state can be actively/passively replicated.  The approach of having nodes build up a proof for their *cold* state and then POKE it to nodes may not scale well enough or may prove to be too much work to put on the individual nodes.... or it might be just the right mechanism

**jason.carver** 21:25
> And then start playing with it?  Measure latency?  Gain some understanding on how quickly you can bootstrap into the network?
Yeah, I think it will have to be a bit of raw exploration. What's hard, what's slow? The number of requests needed in practice to collect a trie node, though with a different state size and network topology, those things can change dramatically, so I'm not sure how much empirical data helps us there.

**pipermerriam** 21:26
Yeah, a 100 node network will result in most nodes having about 50% of the full network in their routing table.

**pipermerriam** 21:27
That number needs to get pushed up into the 500-1000 range before I think you start seeing more realistic round trip times.  We *could* reduce the bucket size for the routing table down from 16 to something like 8 which improves the situation a bit...

**__lithp__** 23:58
Ahh, this is interesting! It sounds pretty useful to back py-evm with JSON-RPC calls, I think the RPCs I'm working on now would be enough to do it, thought they'd be slightly inefficient


### 2021-02-26

**pipermerriam** 17:44
Between now and our next call on Tuesday I'm going to work on fully writing down the "current plan" as it exists in my head.  As a group, I want to focus on exploring the right way forward towards starting the actual build-out of the network.  I think we're at the stage where early implementations can get started and there are probably a few concurrent starting points (libp2p gossip, discv5 DHT overlay network, bridge infrastructure) and it would be good to get an idea of who has interest in focusing on these individual parts.


### 2021-03-01

**pipermerriam** 17:27
Working on writing up that spec document.  I expect to have something to share in the next few hours.

**pipermerriam** 17:38
Had some ideas on how we might use BEP29 + DiscV5 to do generic data streams for data that exceeds the UDP packet size.  Posted in <#682024484689149955> because it looks well suited to be a generic sub-protocol that could be used by multiple other sub-protocols.

**samwilsn** 17:39
Does BEP29 provide reliability/etc?

**pipermerriam** 17:39
As in, handling for lost packets?

**samwilsn** 17:39
Yep

**pipermerriam** 17:40
Yes, there is an Ack mechanism that facilitates re-sending lost packets

**pipermerriam** 17:41
still griefable, but on par with TCP since it has that mechanism.

**pipermerriam** 18:04
I *think* that such a protocol *could* also be used for gossip.  worth exploring the idea since eliminating libp2p from the stack would be a nice simplification.

**pipermerriam** 18:58
Ok.  I've just opened https://github.com/ethereum/stateless-ethereum-specs/pull/54 which contains a really rough draft that I'll likely keep futzing with for the rest of today.  Feel free to leave comments on the diff.


### 2021-03-02

**pipermerriam** 16:01
Weekly network research call in 1 hour

**sky.cactus** 16:16
What would be an appropriate name for this call so I have something reasonable in my calendar?  Ethereum Network Research?

**sky.cactus** 16:16
Not that I can likely make it, because its so late for me...

**pipermerriam** 16:29
Micah, if you want I'll send you the calendar invite (lemme know what email to use in a PM).  It's called "Weekly Network Research" in the calendar invite.

**sky.cactus** 16:30
No need for an invite, I added it manually.  🙂

**sky.cactus** 16:30
Plus, I'm not sure if my email client is compatible with email invites.

**pipermerriam** 16:57
call in 3 minutes: https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09

**pipermerriam** 18:00
Rough numbers for us to expect once we have 64 shards:

```

    1.398.101 bytes/second on-chain (shards)
    4.7 GB storage / 80 days / validator
    123.7 GB storage / 80 days / node
    36864000 shard blocks / 80 days
    9.4 TB / 80 days in unique data (unextended)
```

**pipermerriam** 18:01
1 million nodes, each offering 100mb of storage.... > 95 TB -> replication factor of 10 -> 9.5 TB of available storage

**pipermerriam** 18:02
So it takes us a million nodes to make an Eth1 archive node....  or to house a rolling window of the last 80 days of block data ....   this still doesn't touch the state numbers for shards....

**samwilsn** 18:04
Oof

**samwilsn** 18:05
Wait, that's 9.4 TB, every 80 days, just for the blocks?

**djrtwo** 18:07
(1) shards don't have state, they are data avaialbility machines
(2) incentive mechanisms only provide guarantees that shard blocks are available to network on that 80 day range
(3) responsibilities to store that data by consensus participants (validators) is sharded. In current designs, a single validator would only store 1/2048 of that 80 day shard history (4.5GB)

**djrtwo** 18:09
[just providing info. I don't have the full context of the discussion]

**samwilsn** 18:11
Much appreciated! Context is that we need to shard that 9.4 TB over a much larger number of much smaller devices.

**djrtwo** 18:15
right, I see now. minimum pro-bono storage (100MB),  "replication factor", and base data

**pipermerriam** 19:07
<@!301186049323958275> I don't actually see this as bad.  If this roadmap for ultra-light client infrastructure yields the expected result, 1-million nodes should be a reasonable mark to hit.  Also, it may be reasonable for nodes to offer >100MB which could greatly expand how much storage the network has....  Basically, the numbers aren't that far off from "we could reasonably support the data requirements with the expected size of the network"

**pipermerriam** 21:10
<@!491624610215886849> and <@!425615769280315392> sounds like you two should talk with each other about Rust+DiscV5

**pipermerriam** 21:23
Just got off a 1:1 call with <@!514629735339261993> .  We talked a bit more about the idea of using an implementation of the uTP protocol over DiscV5 instead of libp2p.  I'm not sold that this is the right path forward, but I think it's worth investigating because there's something really nice about being able to do everything over DiscV5.  Especially when we get to chain history where the data we're transferring will regularly exceed the UDP packet size.  It seems like we should be able to implement an equivalent gossip network using this approach without needing libp2p at all.

**pipermerriam** 21:24
The experiment to validate this would likely be for someone to actually implement this on DiscV5 and measure throughput rates.

**pipermerriam** 21:24
Also, the inherent congestion control seems like a really nice feature since we're talking about these clients being lightweight and unobtrusive as always on processes.


### 2021-03-03

**pipermerriam** 01:39
For the uTP protocol, I think the thing we need to try and measure or calculate is: 1) bandwidth overhead  and 2) overall throughput.  Ideally we could compare these to libp2p as our baseline.

**sky.cactus** 05:13
1M is a pretty big/optimistic number I feel like, but perhaps I'm just a pessimist.

**nishant0** 08:32
Is there a canonical source that references the latest information/research on historical state retrieval ?

**pipermerriam** 14:33
<@!476250636548308992> can you define "historical state retrieval" a bit more, not clear what you mean.  (Here is a glossary of terminology if it helps: https://github.com/ethereum/stateless-ethereum-specs/wiki/Glossary)

**nishant0** 14:39
Ah in terms of the glossary it would be Chain History

**nishant0** 14:43
Ah k thanks, I think that repo was what i was looking for


### 2021-03-09

**pipermerriam** 00:55
I have a POC implementation of uTP over DiscV5 in our python implementation.  Doesn't implement any of the congestion control, but it manages the streams of packets with all the ack-ing and lost-packet re-transmission stuff.  Up next is for me to setup the benchmark to do real measurement of the data transfer rates.  In our call tomorrow I'd like to discuss uTP vs libp2p and try to narrow in on selection criteria.

**pipermerriam** 00:56
Weekly "Network Research" call in 16 hours.

**pipermerriam** 16:59
call: https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09

**pipermerriam** 17:00
call notes: https://notes.ethereum.org/kva0bUSARI-I2VLx4eb6mw

**pipermerriam** 20:27
I took a small dive into gossipsub (https://github.com/libp2p/specs/tree/master/pubsub/gossipsub).  From what I'm seeing there doesn't appear to be any clean way to use that for our needs.  It is fundamentally "topic" based and  don't see any obvious way to map what we're trying to do onto a topic system.  There could be an alternate design, but it feels like there's enough information at this stage to choose uTP as the simple starting point and we can migrate to libp2p later if uTP proves insufficient.


### 2021-03-16

**pipermerriam** 16:00
sorry no advance notice, network research call happening now: https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09

**sky.cactus** 16:35
Not in 30 minutes?

**samwilsn** 16:36
Daylight savings time

**sky.cactus** 16:36
*grumble* I'm not a fan of feeding the US's ridiculuous clock system.  😛

**sky.cactus** 16:36
Though, it does put the meeting at a better time for me personally.

**samwilsn** 16:37
US _and Canada_

**samwilsn** 16:37
_grumbles in Canadian._

**sky.cactus** 16:37
Canada is just a US vassal, I feel it is implicitly included in any grumbling about the US.  😛

**sky.cactus** 16:37
Is the meeting over already?

**samwilsn** 16:38
Really twisting the knife there x.x

**samwilsn** 16:38
Yeah, mostly quick updates

**sky.cactus** 16:38
I shall sleep instead then.

**samwilsn** 16:38
😄

**pipermerriam** 16:53
😬


### 2021-03-17

**pipermerriam** 17:23
I've done some more thinking on the tx-gossip vs state-gossip and have realized that they are effectively two different problems and thus they definitely don't seem to share the same solution space.

For tx gossip, the goal is to ensure that all transactions make their way into the "center" of the network where the full radius nodes live (miners, front runners).  It is happenstance that the transactions will also flow out towards the edges of the network, but the function of the network is to get transactions from their sender into the visibility of the miners.

For state gossip, these goals are reversed.  You have nodes that are producing the proofs, and the goal is to distribute the pieces of the proof outwards to the edges of the network (the network is only edge nodes, we assume there are no nodes at the "center" because radius values above a certain value don't make any sense).

This realization that they were definitely not the same problem (and somewhat fundamentally different problems) is leading me towards some different design ideas.

**ryanleeschneider** 17:45
I think your analysis is spot on, I feel like at some point the needs to the two gossips will diverge enough that using totally separate protocols/networks for tx and state will make sense.  In fact I feel like _if_ there's a strong reason we don't want that divergence to happen we need to bake it into the protocol itself.  Currently you can join devp2p and only participate in gossip of txs or blocks without any real penalties for ignoring the other.

**pipermerriam** 18:58
Intent currently is for them to be independent gossip protocols.

**pipermerriam** 19:01
<@!388751025789468672> 
> Currently you can join devp2p and only participate in gossip of txs or blocks without any real penalties for ignoring the other.
The only reason that you can do this currently is that it isn't being done broadly (that I'm aware of).

If a large enough percentage of the DevP2P `ETH` protocol participants did this then we would see various forms of service degredation with both gossip and sync protocols.  It's an unexploited "weakness" of the current network and all it would take is an irresponsible client development team building out useful functionality backed by this behavior.

**levi.korg** 19:09
This resonates with me. In our last conversation, I was idly wondering if some form multicast wasn’t more appropriate for radiating state gossip outward. I didn’t get far enough into that thought to propose a concrete implementation strategy though.

**levi.korg** 19:15
I added this to my reading list, but haven’t been able to review it properly, so I am not sure it’s directly relevant yet. https://www.cc.gatech.edu/projects/disl/GeoGrid/files/reliable-peer-to-peer.pdf

**pipermerriam** 21:45
After talking this through (thanks grant) I think we proceed as if this isn't going to be a problem.

1. Data ingress proofs will **only** contain data that was updated or added (reads that don't update can be excluded because that data *should* have already been pushed into the network at whatever block it was previously update/created)
2. Current blocks touch single-digit "thousands" of nodes, 1k-3k. 
3. We can expect to have a "few" proof producers who are benevolently pushing new state data into the network.  Those producers can be expected to be randomly distributed around the network.
4. We expect a new proof every 15 seconds (block time) so blocks need to be gossiped within that time frame.

So the rough sketch of what I think we need to try out before designing anything more complicated is:

A: Proof producers create their proof, and then decompose it into the individual nodes, sorting the nodes by proximity to their own node id.
B: For each node, they construct the minimal proof, find the node(s) who should be interested in it, and gossip it into their region of the network.  Once the proof has arrived into the region of the network where it belongs, we can use *normal* gossip rules to spread it among the neighboring peers that may also want it.

The resulting dynamic is that with *enough* producers all of the new data will be concurrently pushed to the appropriate region of the network.  As proof producers get deeper into the nodes that are far away from them they should start encountering decreased interest in the data they are sending.  They can either worth their way through all of the data which might take a while, or they might use a heuristic to detect that all of the *rest* of the data has probably already been disseminated and that they can move onto the next block.

It's simple and doesn't add complex behavior or obvious amplification vectors that other approaches I've looked at seem to suffer from.

**pipermerriam** 21:46
This deserves a more thorough write up, specifically to go over the various dead-end solutions I've been pondering that I think do not work, as well as better lay out the problem statement now that I understand it better.


### 2021-03-18

**pipermerriam** 18:59
it's a rough forum post: https://ethresear.ch/t/scalable-gossip-for-state-network/8958

I wasn't inclined to put too much polish on it at this stage because it's a really rough idea.  happy to answer questions.  this approach feels promising.

**pipermerriam** 19:10
I'm most excited about the piece at the end.  Providers push the proofs for the leaf data to the nodes that care about them.  Each of those nodes then peels the leaf data off and splits the proof into proofs for the layer of intermediate trie data that sits above the leaves.  They then seek out the nodes that are interested in that data and push the proofs to them.  Those nodes repeat this process until the only thing left is the root node (the state root).

- This reduces the load placed on proof providers, only requiring them to push leaf proofs.
- It spreads the responsibility for pushing the intermediate trie data out broadly across the network, and to parties that should have an intrinsic interest in making sure that data becomes available.
- It has a natural "redundancy" mechanism built in as you move up the trie towards the state root, effectively ensuring that the most accessed data (the intermediate stuff closest to the root) is the mostly thoroughly distributed.

And biggest of all, the network stays incredibly simple.  No relaying or routing of messages.  No complex topology to enforce.  DOS/Amplification mitigation looks unchanged and simple.

**pipermerriam** 19:11
This is all built on the presumption of uTP as a streaming transport layer on top of DiscV5 which allows any node to establish a stream with any other node very cheaply.

**levi.korg** 19:23
This is really fascinating—if I am reading it all correctly. I like the elegance of proving what you care about and distributing the work fairly

**pipermerriam** 19:26
There's also a "thundering herd" problem that probably needs to be solved.  In theory, the node responsible for the state root is going to get a *lot* of nodes pushing that data towards them.  Assuming we have a replication factor of 10x and are still on the hexary trie, with up to 16 nodes at a given level of the trie, that means we could have something like 160 different nodes trying to push the parent proofs, and I think this applies to every level of the trie, not just the state root.  The redundancy is good, but we might need to find a way "reduce/limit" this.

**ryanleeschneider** 20:13
This got me thinking: is there some way the provider can embed a "coinbase" in their proof, which would then get some sort of reward for new txs submitted using that proof?  nodes with full state could produce their own proofs and thus not need to pay this reward.  And I suppose since proofs are layered the reward could be shared between the creators of the leaf, intermediate and root proofs.

**pipermerriam** 20:14
We are staying away from any form of incentives right now.  It's complex, and provides perverse incentives for people to "game" the system to maximize how much value they extract from the system.

**ryanleeschneider** 20:14
makes sense, thanks

**ryanleeschneider** 20:15
> Given that we know individual nodes are expected to only care about 0.002% of the data
Can you explain where this number comes from?

**pipermerriam** 20:17
Looking forward beyond the hexary trie, protocol research is pointing heavily towards a unified Verkle trie.  This means that we'll no longer have the problem of dealing with imbalanced contract storage, and that proof overhead is going to be tiny.

Under this model, I think we will need to evolve the network away from `GetNodeData` style storage, and towards people storing contiguous chunks of the trie (the parts closest to their node_id).  New data entering the network would be in a format that would allow people to update their data in-place (and maybe retain reverse diffs for recent state roots).  Overall storage requirements in this type of network drop significantly, but it comes at the cost of nodes having to shoulder the load of updating their proofs in-place (or distributing entirely new proofs at each block).

**pipermerriam** 20:21
Yes, ~200GB of trie data, 10x replication, 100mb of storage on average provided by each network participant -> 20,000 nodes needed to store all of the state data.  The total number of nodes and replication factor don't actually matter but they are good contextual information.  100MB / 200GB -> `0.0004` > 0.04%  

i'm not sure where `0.002%` came from (i was whiteboarding yesterday...) but it's in roughly the same magnitude as `0.04` and the conclusion still holds that the nodes in the network  will only care about a very small percentage of the data.


### 2021-03-22

**pipermerriam** 19:10
Something new for us to think about is how we support more than just "mainnet".  Alternate chains we might want to host are just things like goerli/ropsten.

The content addressing system likely needs to take this into account.  Currently I'm looking at something like `(content_type, path, node_hash)` where `path` might be different for account trie vs contract storage tries.  seems like we need another level of namespacing using something like `chain_id`


### 2021-03-23

**pipermerriam** 15:07
Network Research Call in 53 minutes

**pipermerriam** 15:58
https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09

**pipermerriam** 17:08
<@!425615769280315392> that piece about being able to do probabilistic linkage between an IP address and state access (and to a lesser extent transaction origin) does seem more problematic now that I'm looking closer at it.  It would be nice if we could figure out a way to prevent this.  Data poisoning, relaying, plausible deniablity, something

**jason.carver** 17:16
First thought is randomly relaying 1/2 or 1/4 of all inbound requests. Then a smart spy would watch the full proof path and check if you're requesting a single node (probably a relay) or the full path (probably a "true" request).

**jason.carver** 17:18
There are potentially incentive-based versions (pay for privacy), but let's keep that off the table until we exhaust all other options


### 2021-03-24

**pipermerriam** 17:31
I just realized that retrieval of contract bytecode is going to exceed the UDP packet size and will have to be sent over uTP in most cases meaning that the CONTENT message of the FINDCONTENT/CONTENT pair can be any of 1) the content 2) ENR records that are closer 3) a uTP `connection_id` for the stream through which the content will be sent.

**pipermerriam** 19:45
I just finished what may be the most complete high level write-up of the plans for the state network: https://ethresear.ch/t/state-network-dht-development-update-2/9005

**sky.cactus** 20:02
Even with code merklization?

**pipermerriam** 20:03
In theory with merkle/verkle retrieval could then be done piecemeal, but we're designing against the current protocol so currently not something we can take advantage of.


### 2021-03-29

**pipermerriam** 17:08
Thinking a bit about how we can allow new nodes joining the network to quickly learn about data that is of interest to them:

1. Alice comes online, her node has storage capacity that she wishes to fill.
2. Alice is aware of "Bob" who is "close enough" to her that she expects bob to have data that she is interested in.
3. Either via normal messages or uTP, alice asks bob to send her the `content_key` values that he knows about.
4. Alice uses the `path` information to construct her own inclusion proof by fetching all of the necessary nodes from the network that she needs to prove the content is part of a recent state root, after which she stores the content.
5. Alice gossips the proof she has just constructed to her neighboring peers in case they are interested in it as well.

This process only introduces a single new message to the system, which is the ability to learn about content keys that another node has.  This message could have a `cursor` which allows them to resume from where they last left off.  

The burden of "proving" the data falls on Alice which leaves this open to a form of griefing.  Need to explore the significance of this and how it might be mitigated.

**pipermerriam** 17:11
We should also explore whether we actually "care" about this.  The POKE mechanism that we've talked about before doesn't require any additions to the protocol, and should actively spread content that people are actually interested in.  This still leaves the "cold" stuff as having no mechanism for replicating, but this may not be a significant problem.

**jason.carver** 17:17
Yeah, throw in a state-sweeping daemon node that fills in the cold data, and I think we can table this as not a critical issue.

**pipermerriam** 17:18
Does anyone have suggestions on the format of proofs?  I'm not aware of anything that's already well established.

**pipermerriam** 17:22
The simplest "structured" format I'm aware of is:

1. sort all the nodes by trie path (preorder)
2. encode things as a stream of `[[path_0, node_0], [path_1, node_1]]`

This can be made more efficient by de-duplicating the "path" components since each successive path will often contain a common prefix with the previous path.

**pipermerriam** 17:51
hrm, maybe not the simplest, simplest might be just nesting the nodes so that they are "structured" like the trie.

**jason.carver** 17:52
Yeah, simplest to me would be to just send the trie nodes

**pipermerriam** 17:52
or just transmitting the nodes, and having the party on the other side re-assemble them into a trie.

**pipermerriam** 17:53
I will probably leave that one to be figured out in the trenches, since the way we actually work with proofs will probably inform what the preferred format will be.

**levi.korg** 19:27
IIRC, we established that uTP enables POKE / that POKE messages are too large for a single UDP packet, but I don’t recall how big we expect these messages to be. A specific answer is probably wrapped up in the encoding question you raised above, but I am wondering if you have a rough idea of what we’re expecting here. Are we talking “measured in 100s of KB” or something larger?

**levi.korg** 19:29
Or maybe more concisely: how big is a raw proof? 🙂

**pipermerriam** 19:32
<20kb is my gut.  Currenty hexary trie is "full" down to layer 4/5-ish in the account trie.  That means that for a single leaf proof, we've got ~5 layers of 512kb (16 x 32-byte hashes) which is a baseline of 2560 bytes, and then a bunch of scattered hashes as things get more and more sparse until we hit the leaf.  So maybe ~5kb for a single account proof, and same rough order of magnitude for worst-case contract storage leaf proofs.

**pipermerriam** 19:34
I think POKE is a concept, not a message or protocol thing.

1. alice wants the data at path X
2. alice gathers trie data, walking down the trie until she gets to X
3. everything she just gathered constitutes a "proof" for X
4. if she keeps track of all the nodes that she asked for data, who's radius should contain the data, and who did not have the data, she can then use that proof and the gossip system to distribute it to those nodes.

**samwilsn** 21:17
I believe `POKE` is referred to as `STORE` in the original kademlia paper


### 2021-03-30

**pipermerriam** 15:55
network research call in 5 minutes (sorry for minimal advance notice)

**pipermerriam** 15:59
https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09

**lightclient** 16:06
<@!364458974906548225> do you want a reoccurring calendar event on the protocol meetings calendar?

**pipermerriam** 16:40
<@!543900561460822016> eventually, but the meeting currently conflicts with another one I want to start attending so gonna move it around first before sticking it on there

**pipermerriam** 22:38
Looking at the merge plans, we will probably need to be prepared to do the "upgrade" work for switching from Eth1 POW header chain to post-merge POS header chain.  

- https://hackmd.io/@n0ble/ethereum_consensus_upgrade_mainnet_perspective
- https://github.com/ethereum/eth2.0-specs/blob/a465f21deb5df945ff629b87d3b1de229cbceb3f/specs/altair/sync-protocol.md


### 2021-03-31

**m.kalinin** 07:47
It would probably make sense to create a proof for each application block that links its hash with the corresponding item of `state.historical_roots` list. To verify these proofs one will need to download beacon state, the other way would be linking proofs to the most recent state root, then the light client sync may be sufficient to verify them. Though, it would require proofs to be constantly updated by some party. Historical roots list is appended each `8192` slots and the most recent blocks may be retrieved by light client sync.


### 2021-04-06

**pipermerriam** 14:59
I'm going to have to cancel today's network research call.  I've got conflicts, look forward to speacking with everyone next week.

**pipermerriam** 14:59
(it can of course happen without me, someone will have to create the zoom call)


### 2021-04-07

**.vbuterin** 19:05
<@!364458974906548225> this is amazing work!

**.vbuterin** 19:05
https://snakecharmers.ethereum.org/beam-sync-in-80-seconds-using-meta-witnesses/

**.vbuterin** 19:06
Hmm any reason why it's just node hashes for now? Why not a list of addresses and storage keys?

**jason.carver** 19:06
Just ease of implementation to get something out the door

**.vbuterin** 19:07
got it

**jason.carver** 19:08
There's one awkward piece for using addresses & storage keys: there are sometimes intermediate nodes used that aren't obviously tied to any particular key (during trie refactoring when calculating the new state root)

**.vbuterin** 19:08
right, so you would need to actually have a "fetch me a branch" protocol

**.vbuterin** 19:08
Doesn't that exist already for light clients?

**jason.carver** 19:09
Yeah, quite a bit of this is motivated by the difficulty of finding light servers

**.vbuterin** 19:09
aha I see

**pipermerriam** 19:28
<@!273808422753796097> amazing work credit goes to <@!425615769280315392> & <@!482518216019542016> , they did the heavy lifting.  I'm just a talking bobble head that people seem to listen to sometimes.


### 2021-04-08

**trent_vanepps** 16:41
you should know that some bobble heads are collectibles worth millions!! 😛

**trent_vanepps** 16:50
TIL that Solana has state rent

**trent_vanepps** 16:50
https://docs.solana.com/developing/programming-model/accounts#rent

**ssh4098** 18:29
NEAR has something similar as well (see https://github.com/near/NEPs/issues/40 for discussion and https://github.com/near/NEPs/tree/master/specs/Economics#state-stake for current model)

**.vbuterin** 19:50
Staking for storage is actually very economically misaligned

**.vbuterin** 19:50
Because it means that anyone with a lot of tokens can just come and grab a bunch of state for free

**.vbuterin** 19:51
And there is a lot of uncertainty over how much state gets used; in the worst case it could be a huge amount

**.vbuterin** 19:54
hmm I read both of those above docs just now

**.vbuterin** 19:55
I'm still convinced that the long-epoch expiry model (ie. what I proposed) is better than rent

**.vbuterin** 19:55
It "fails safely"


### 2021-04-09

**sky.cactus** 04:29
I think an actual state rent (where you *pay* to keep storage live) is ideal from an economic standpoint.  For pricing I do like harberger tax, though that could become complicated from an implementation standpoint.

**sky.cactus** 04:29
Also, *switching* to a state rent model for an already operational chain is hard.

**sky.cactus** 04:30
I tend to agree that just *staking* to retain state is not economically aligned.


### 2021-04-13

**pipermerriam** 15:47
Call in 15 minutes

**pipermerriam** 15:57
https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09


### 2021-04-19

**trent_vanepps** 22:24
<@!364458974906548225> do you have any links to docs outlining how necessary statelessness is for sharding?

**trent_vanepps** 22:25
i have always understood it to be a prerequisite bc of validator shuffling

**pipermerriam** 22:25
I think dankrad has a clean writeup on it, just a sec, looking for it

**pipermerriam** 22:25
https://dankradfeist.de/ethereum/2021/02/14/why-stateless.html

**pipermerriam** 22:25
tell me if that is/is-not what you're looking for

**trent_vanepps** 22:26
ah i think i've read this! haha looks like I need to reread 😅

**trent_vanepps** 22:53
<@!555483069038198827>  Q: why is it "weak statelessness" instead of "full statelessness?" -- and another place as "full (weak) statelessness"


### 2021-04-20

**pipermerriam** 14:41
Call in 1 hour 20 minutes.  Considering this the "implementers kick-off call".

**pipermerriam** 15:58
call in 3 minutes: https://us02web.zoom.us/j/82318873396?pwd=K0hoeFhkRk9OWHFJeXl5S1RnanBoQT09

**dankrad.eth** 16:05
<@!420951281910284289> Full is opposed to partial -- i.e. it means there is not just a reduction of active state (partial stateless does that), but providing witnesses for everything

**dankrad.eth** 16:06
it is not opposed to weak -- weak statelessness means that validating the chain is possible without any state access, but proposing needs the state

**dankrad.eth** 16:13
Weak statelessness has the advantage that it gives us much more freedom in witness construction. Having to construction block witnesses from transaction witnesses excludes some of the most efficient witness accumulation schemes

**dankrad.eth** 16:14
it also means having to think about things like DSA, which are simply not a problem with weak statelessness

**pipermerriam** 16:28
https://github.com/ethereum/stateless-ethereum-specs/pull/54

**pipermerriam** 16:32
Please fill out this doodle.  Call is being rescheduled, chime in with what works for you: https://doodle.com/poll/zg3wkciag7tcxdgh?utm_source=poll&utm_medium=link

**timbeiko** 18:05
<@!364458974906548225> when there is a time set, can you LMK and I'll add it to the calendar we have with all the protocol calls?


### 2021-04-21

**nick.ghita** 15:53
<@553610810652622860> The bridge node api spec <@!296630428754771968> wrote up has been merged into the stateless ethereum spec. Just letting you know since it was mentioned in yesterday's sync, here's a link: https://github.com/ethereum/stateless-ethereum-specs/blob/master/portal-bridge-nodes.md

**zahary.** 15:55
Thanks <@!439193900096290816>, I'll look over it together with our eth1 team

**pipermerriam** 16:04
@tim new time set and invite sent to you.  If anyone didn't receive a calendar invite who wants one please DM me with the email address you'd like me to send it to

**pipermerriam** 17:04
I think we have one open question about the use of DiscV5 (and underlying UDP).  What does NAT hole punching look like.  What restrictions are we going to be stuck with by default?  Is it going to be possible for two nodes that are both behind a NAT to establish a connection? 

Stumbled across this a while back: https://samy.pl/pwnat/

**sky.cactus** 20:37
What time was chosen?

**pipermerriam** 20:38
https://www.worldtimebuddy.com/mst-to-utc-converter?qm=1&lid=7,100,5128581&h=7&date=2021-4-21&sln=9-9.5&hf=1 which should be 0900-0930 US mountain time


### 2021-04-22

**sky.cactus** 06:15
Hmm, says first one was yesterday?

**pipermerriam** 13:46
First one at this new time will be next week


### 2021-04-26

**Deleted User** 20:24
Hi! Nice to meet you all, my name is Francesco and I'm a software engineer from Italy. I was looking for an interesting project to work on, and <@!364458974906548225> was kind enough to reach out and invite me here. My background is mostly in a different field (NLP/NLU for voice assistants), but I'm here to learn as much as I can. For now, you can think of me as someone who tags along trying to absorb knowledge about the protocol and the current state of stateless while figuring out how to contribute best. Thanks, and happy to be here 🙂


### 2021-04-27

**pipermerriam** 15:01
implementers call now: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**sky.cactus** 15:18
Is there another call around the same time tomorrow, or do I have the date wrong on that and that call is today?

**jason.carver** 15:19
Hm, nothing on my calendar for tomorrow

**jason.carver** 15:20
> I have been trying to tweak the discv5 code to make the talkreq api easier to work with. So far, I haven't been able to think of a good solution
> I'm hacking some code here https://github.com/pawanjay176/trin/tree/discv5 and https://github.com/pawanjay176/discv5/tree/trin
<@!689161464829050960> <@456226577798135808> this is the discv5 hack project I mentioned on the call

**pipermerriam** 15:21
Quick call notes:

- existing discv5 rust implementation needs a little work to better support TALKREQ/RESP API  (Sam and maybe ftruzzi are going to look into that)
- status has candidates in the pipe and are having forward progress with getting their position filled
- expecting it to take a few weeks here to really get moving and get these new implementations off the ground.

**jason.carver** 15:21
> the issue is that the way discv5 rust handles talkreq messages is a bit limiting. Currently, it uses a pure function callback we can define which takes  (request, protocol)  bytes and returns the response. This doesn't work for our usecase where we need access to the discv5 dht to respond to FindNode requests (so it can't be a pure function). Also I think there hasn't been much thought put into the talkreq api (atleast in rust) because nobody uses it yet

**pipermerriam** 15:21
<@!119818938845495298> can you drop a link to the macos work that you've done to make a little menu bar "thingy" for Trin to live in?

**pipermerriam** 15:22
There's a workable implementation in the DDHT (python) codebase that you might be able to take queues from on how it can/could be shaped

**jason.carver** 15:22
(all background quotes by <@!491624610215886849> )

**jason.carver** 15:23
Could you maybe link a bit deeper to a particular class as a starting point?

**pipermerriam** 15:26
https://github.com/ethereum/ddht/blob/1d3b554af8ff93f5cd24b9251712384ff53cd330/ddht/v5_1/network.py#L486-L503

and where it's used:

https://github.com/ethereum/ddht/blob/1d3b554af8ff93f5cd24b9251712384ff53cd330/ddht/v5_1/alexandria/client.py#L134-L191

**wolovim** 15:27
nothing shareable for macOS yet, just been learning the ropes. its priority #3 or 4 these days, but that can change as needed.

**nick.ghita** 15:28
<@!364458974906548225> fyi i've also been logging notes here - https://notes.ethereum.org/kva0bUSARI-I2VLx4eb6mw


### 2021-04-28

**pipermerriam** 17:07
Going to start calling the collection of these peer-to-peer networks the "portal network" unless anyone has a better idea

**trent_vanepps** 17:45
more color on Solana's rent model

https://twitter.com/joemccann/status/1386897917689044992?s=20

**trent_vanepps** 17:46
not sure if apps or users pay the rent

**trent_vanepps** 17:47
they also have epochs

**pipermerriam** 19:53
just a starting off point but I wrote a few things down trying to capture what we're doing at a high level: https://github.com/ethereum/stateless-ethereum-specs/pull/57/files

I'll probably let that sit for a day or two before merging after which expanding out some of those TODO elements will take focus.

**pipermerriam** 21:21
(feedback welcome)


### 2021-05-03

**jason.carver** 22:46
<@!364458974906548225> portal network call at 8am tomorrow?

**pipermerriam** 22:47
Yes (looks like I didn't make it repeat, fixing calendar invite now)

**pipermerriam** 22:48
Call is in 16 hours if I did my second grade math correct


### 2021-05-04

**pipermerriam** 15:35
A task that I think would be valuable for someone other than me to take on:  

Fill in one of the sections under "Network Functionality": https://github.com/ethereum/stateless-ethereum-specs/blob/master/portal-network.md#network-functionality

Goal would be to write down at a high level all of the things one or more of the individual networks needs to do.  Most of this has already been written down in the 3-part light client blog posts here (https://snakecharmers.ethereum.org/the-winding-road-to-functional-light-clients/) or in the glossary here (https://github.com/ethereum/stateless-ethereum-specs/wiki/Glossary)

I'm happy to do this work, but I think if any of you want to test/improve your understanding of what we're doing this would be a good way to do that.  Simply opening a PR to that document and then we can collaborate on it there (with me reviewing it and giving suggestions on any missing pieces or whatever)

**Deleted User** 15:42
I can take one or more

**pipermerriam** 15:43
Great, I'll keep an eye out for a PR, feel free to ask questions here too (or in <#688086042959806497> or <#806927594092101642> )

**nick.ghita** 15:44
<@456226577798135808> i can also help out - do you have any pref on which sections you'd like?

**Deleted User** 15:52
maybe state and tx gossip? I've read some material already

**nick.ghita** 16:02
<@456226577798135808> sounds good, i'll take the other two


### 2021-05-05

**pipermerriam** 15:26
<@!449019668296892420> I believe that this document now links to at least all of the most up-to-date documents and whatnot that relate to portal client development: https://github.com/ethereum/stateless-ethereum-specs/blob/master/portal-network.md

**samwilsn** 19:08
Here's my stab at it so far:

https://github.com/quilt/discv5/blob/trin-quilt/src/service.rs
https://github.com/quilt/trin/blob/discv5-quilt/src/alexandria/protocol.rs

Not really a whole lot going on yet though ^^;;

**jason.carver** 22:25
Before we get too far down this path, this needs a painful rebase (for example, both Pawan and Nick independently created different `clap` configs). I'll get started on it...

**protolambda** 23:15
About talk-req/resp usage: can we chat about it some time? Eventually I'd like to use this same discv5 extension functionality to implement data-availability-sampling for eth2. No need for uTP I think, as samples are rather small and fit in individual packets, but I'm curious about your experience with this talk-req/resp thing in discv5 so far. I don't believe the Go implementation has this same functionality yet, so I may start implementing that (in a few weeks from now).

**jason.carver** 23:24
Ah, nevermind, wasn't too bad because Pawan removed the main conflicts in later commits, so squashing before rebasing cleared it up. <@!689161464829050960> should be as easy as something like https://github.com/carver/trin/commits/discv5-quilt-rebase (that's based on a CLI cleanup that hasn't hit master yet)

**jason.carver** 23:25
Yeah, would be happy to. I haven't used it enough to have opinions on the ergonomics of the API yet, but I'm sure I will soon. 🙂


### 2021-05-06

**vorot93** 07:38
ugh threadpool + reqwest blocking

**pipermerriam** 23:22
<@456226577798135808> https://github.com/ethereum/stateless-ethereum-specs/pull/58 is right inline with my intentions, I'll get you a proper review in the coming day or two.


### 2021-05-07

**Deleted User** 08:54
great! thanks


### 2021-05-10

**samwilsn** 15:32
Looks good, I've reset my branch to match.

What's next with this stuff?

**jason.carver** 15:35
Next is to show a connection between `ddht` and `trin`, even just at the base discv5 layer, and then after that works, to show the session bonding on the overlay network layer. Skipping actual discovery is fine for these steps, by just configuring the ddht peer as a bootnode.


### 2021-05-11

**jason.carver** 22:42
So `trin` is adding a bootnode and launching the discv5 library, but ddht isn't reporting any attempted contact. I guess the next step is spelunking through discv5 to understand why it's not pinging the bootnode.


### 2021-05-12

**pipermerriam** 14:47
Can you connect in the other direction?

**jason.carver** 17:04
At least the ping is received, yes. Then `trin` sends a `whoareyou` and `ddht` drops it with:
```
ddht.Session  Session[b897..812d<-|-UNKNOWN@127.0.0.1:4242]: Discarding non MessagePacket: InboundEnvelope(packet=Packet[WhoAreYouPacket](iv=b'E\x0c\xd4\x90\xe7\xca\xc6\xa2\xfa8\xcaf\x1d\xd8\xe6V', header=Header(protocol_id=b'discv5', version=b'\x00\x01', flag=1, aes_gcm_nonce=b'\x00\x00\x00\x0b\x84\xd4$>o\x92\xb3\x96', auth_data_size=24), auth_data=WhoAreYouPacket(id_nonce=b'\x07\xe6`\xf1\x18~\x93{\xdb3c\xb5R\xdbv>', enr_sequence_number=0), message_cipher_text=b'', dest_node_id=b'\xb8\x97\n\xe0\xdf\xc3\xadx\xd4d\xa8\x98\x97\xe2%\xd9ZcG-\x951\x95?\xfc\x1eO\x9dD\x9e\x81-'), sender=127.0.0.1:4242)
ddht.Dispatcher  discarding unhandled inbound envelope InboundEnvelope(packet=Packet[WhoAreYouPacket](iv=b'E\x0c\xd4\x90\xe7\xca\xc6\xa2\xfa8\xcaf\x1d\xd8\xe6V', header=Header(protocol_id=b'discv5', version=b'\x00\x01', flag=1, aes_gcm_nonce=b'\x00\x00\x00\x0b\x84\xd4$>o\x92\xb3\x96', auth_data_size=24), auth_data=WhoAreYouPacket(id_nonce=b'\x07\xe6`\xf1\x18~\x93{\xdb3c\xb5R\xdbv>', enr_sequence_number=0), message_cipher_text=b'', dest_node_id=b'\xb8\x97\n\xe0\xdf\xc3\xadx\xd4d\xa8\x98\x97\xe2%\xd9ZcG-\x951\x95?\xfc\x1eO\x9dD\x9e\x81-'), sender=127.0.0.1:4242)
```
which leaves `trin` repeating:
```
[2021-05-12T17:04:30Z DEBUG discv5::service] NodeId unknown, requesting ENR. Node: 0xb897..812d, addr: 127.0.0.1:44477 
[2021-05-12T17:04:30Z DEBUG discv5::handler] Sending WHOAREYOU to Node: 0xb897..812d, addr: 127.0.0.1:44477 
```

**jason.carver** 17:06
<@!364458974906548225>

**pipermerriam** 17:06
Wanna jump on a call?

**jason.carver** 17:07
https://us02web.zoom.us/j/84180161131?pwd=ekdSVVVoSU8rNWpVZXNYNWRVc0JNdz09


### 2021-05-13

**pipermerriam** 20:35
Just stumbled across this repository: https://github.com/InsideTheSim/ethmerge.com-content

There's some sort of build process that turns that into this: https://ethmerge.com/

**pipermerriam** 20:37
Specifically, I like the way the FAQ stuff is organized there.  Easy for people to come and tweak language and improve explanations.  Those of you who are part of one of the portal client development teams, it may be worth starting an "implementers" guide sometime soon as you figure things out....  Similarly, there is probably room for a general FAQ about the portal network and any of the topics contained within.

**pipermerriam** 20:38
(And kudos to <@456226577798135808> and <@!439193900096290816> for getting the content written up for the high level network requirements

**vorot93** 20:51
<@364458974906548225> what are the exact problems that prevent state network from seeding flat state?

**pipermerriam** 22:12
Loosely stated requirements of the network are that the state data is A) a node can determine *where* in the network they need to look for a piece of state and B) that each node can decide how much state they need to store.

This requires some scheme under which the state data is "spread" across all the nodes in the network in a balanced manner.  If we ignore contract storage (which is the problem data I'll explain in a moment), then the account trie is naturally balanced.  We could then spread out the "flat" state data across all the nodes in the network.  Each node would be ultimately responsible for the trie data that is *closest* to them using some sort of simple distance metric based on the trie path where the data is in the trie.  Each node would store a contiguous section of the trie (leaf data and the proof for those leaves) and probably some state diffs so that they could serve data across multiple recent state roots.  Nodes that want to store a very small amount of data would only store a few leaves.  Nodes that wish to store a **lot** of data would store a wider swath of the trie.

This all works great for the account trie.  But once you add in the contract storage tries, things go sideways.  I don't know that this problem is unsolveable, but I haven't found a way to solve it after a lot of searching.  I'm not aware of any scheme for spreading the data out in the network that allows for the data to be evenly spread out across all of the nodes while also preserving the requirement (A) that someone searching for the data can figure out which nodes in the network are supposed to have it.  The trie stops being balanced when you add on the contract storage under the current storage layout.

**pipermerriam** 22:12
Happy to clarify any part of this.

**sky.cactus** 22:31
Isn't there a proposal to get rid of the nested structure for contract storage and turn Ethereum state into a simple key-value store?

**.vbuterin** 22:31
yes

**.vbuterin** 22:31
Well, the structure that I am proposing is a structure that can be interpreted in two different ways

**.vbuterin** 22:31
One interpretation is it's a trie-of-commitments (so the second layer is just a single commitment, not a trie)

**.vbuterin** 22:32
The other interpretation is that it's a key/value trie, but where extension nodes go up to 31 bytes and the 32nd byte is always a branch node

**sky.cactus** 22:33
I think <@364458974906548225> has indicated previously that they are trying to design the state network around current Ethereum, rather than potential future Ethereum.  I wonder if this is a big enough issue to alter that course?

**jason.carver** 22:47
This is about Verkle tries? It seems unlikely that any state refactor would hit mainnet before mid-late 2022. I'd like to see the state network launched before that, so I'm not convinced it's worth redirecting the current effort.

**.vbuterin** 22:50
yeah you're not going to fix state unevenness before verkle trees imo

**.vbuterin** 22:51
So if there's a way to launch something that doesn't depend on state being uniform but has weaker functionality at the beginning, I could see that being a decent path


### 2021-05-14

**pipermerriam** 01:13
Yes, this is fixed in the storage layout that is currently being proposed for verkle tries.

**vorot93** 02:08
Pardon my ignorance, but by *flat* I meant address being key, and encoded account representation as value. No trie.

**pipermerriam** 02:28
Data retrieved from the network has to be "provable" meaning it needs an accompanying proof that anchors it to a known state root.

**pipermerriam** 15:53
<@329594653097721856> everything cleared up or am I misunderstanding your question?

**vorot93** 15:57
for now yes, thank you!

**vorot93** 15:58
one more thing though:

I know it's better to build iteratively, but have you thought about incentivization?

**vorot93** 15:59
(although it's not strictly related to DHT iself - more about billing integration - e.g. whitelisting node ids / ENRs)

**pipermerriam** 16:03
Yes, and explicitly chose against it. LES is already going in the direction of incentives. I'm of the opinion that they A: aren't required and B: can end up introducing perverse incentives

**vorot93** 16:06
so we expect people to share state out of pure altruism?...

**pipermerriam** 16:08
Correct

**sky.cactus** 16:11
Altruism and laziness.  😄

**sky.cactus** 16:12
It turns out, most people run whatever software you write as-is, so if you write something that shares, people will share.

**pipermerriam** 16:13
Never underestimate the power of laziness and software defaults


### 2021-05-18

**pipermerriam** 04:30
State network implementers call in 10 hours 30 minutes (if I got my time math right...)

**pipermerriam** 15:05
Call now: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**lukaszrozmej** 15:30
<@!439193900096290816> feel free to contact me on any internal Nethermind knowledge, we are very extensible but its hard to know what to do as its complicated and not well documented. Also if something crucial turns out not extensible I can always make it extensible. Also would like to hear what exactly you are doing.

**jason.carver** 21:44
> The recipient must respond with a TALKRESP message containing the response to the request.
Hm, the discv5 spec seems to disallow dropping the `TALKRESP`. Obviously it can be dropped (because it's UDP), but it would be very reasonable for generic discv5 clients to retry the `TALKREQ` if the response is not received. I took a brief look at uTP, but won't get a chance to deep dive until later. At first glance, it seems we need to send an `ACK` anyway, so maybe that's a natural way to use the `TALKRESP`? Or we could even use the response as a base layer ack, even if it's basically empty, that mostly is ignored by the Portal subprotocol. At least that would allow discv5 implementations to easily understand how to use our subprotocol.


### 2021-05-19

**deme1744** 07:17
Yes, that is what I was pointing out yesterday in the call. That it currently contradicts the discovery v5 spec (clearly as "must" is used there). Also invalidly using the request/response mechanism (well just the request part) for setting up a stream is what confused me in the first place, so spec implementers might not understand this immediately. So on the long term we should have a better packet "stream" packet type for that.

**deme1744** 07:22
Additionally in our implementation we use the (lack of) responses for all request/response types to decide whether (eventually) we want to drop a peer from the routing table. Yes, packets on UDP can/will get dropped, but still, you can use this as information to rate your peers and drop them when too many responses don't arrive (well, rather replace them with other peers).

**deme1744** 07:23
But for now we could get away with just empty responses (as sort of ack), yes. Or just use it without the response (nobody else is using talkreq/talkresp afaik).

**jason.carver** 16:10
Yup! I heard, I was agreeing with you. :) Just adding the specifics from the spec.

**pipermerriam** 16:12
<@!194432762315407360> any chance you want to weigh in on this.  Could we simply modify the spec to relax the "must" to a "should" or even "may" or "optionally"...

**.fjl** 16:14
Not sure where you're at in here

**.fjl** 16:15
Can you give some additional context what you are discussing?

**.fjl** 16:16
Basically, TALKREQ is for requests which have a single, small response

**.fjl** 16:17
When you get the answer, and it is empty, you know the other side doesn't support the request

**.fjl** 16:17
TALKREQ is not ideal for things where you want multiple responses, or no response

**jason.carver** 16:17
Yeah, we'd ideally like a TALK message that has no response

**samwilsn** 16:18
Why?

**.fjl** 16:18
Getting a response is always good, even if it's empty, because it's a confirmation that the other side got the request

**samwilsn** 16:18
At worst you could probably cram part of a TLS handshake in there 😉

**.fjl** 16:19
When you don't get any response, you can assume the other side didn't get the request

**.fjl** 16:20
I've said it before, if we want to transfer larger amount of data using the discovery connection, we should use TALKREQ to bootstrap a transfer protocol like uTP

**.fjl** 16:21
i.e. use TALKREQ to say: I want to transfer item X now, with this 'transfer id' or whatever

**.fjl** 16:21
Then do the actual transfer using another protocol on the same port

**samwilsn** 16:21
Something like an HTTP connection upgrade?

**.fjl** 16:21
Yes

**.fjl** 16:21
That's what TALKREQ is for, really

**samwilsn** 16:22
So the TALKRESP would contain the first bytes of whatever the "transfer protocol" would want to send?

**.fjl** 16:23
I guess in this case it would contain the acknowledgement of the transfer

**samwilsn** 16:23
Would you send it at the start or end of the transfer?

**samwilsn** 16:23
I would assume the start, because timeouts.

**samwilsn** 16:24
(I'm also in this discussion three-quarters blind, so feel free to completely ignore me)

**.fjl** 16:24
If you are talking about the TALKRESP, then it should be sent before the data transfer starts

**.fjl** 16:25
If a transfer id of some kind is negotiated, it's really simple to multiplex the transfers on the port, just prefix all data traffic with the id. You can also negotiate symmetric encryption keys using the same TALKREQ/TALKRESP exchange.

**.fjl** 16:26
Since the discv5 session is already encrypted, it's OK to literally just say 'this is the AES key I will use'

**pipermerriam** 16:27
Since we already have a negotiated encrypted channel between the two nodes that want to stream data, what is your motivation for not just using DiscV5 packets for a uTP-like stream?

**pipermerriam** 16:28
right now, we can do that without modifying the base DiscV5 protocol with both sides just sending a stream of TALKREQ messages at each other, and using the `payload` part the same way that uTP uses the full UDP packet.  None of this has  any need for TALKRESP.

**.fjl** 16:29
I get it, but it's kind of inefficient this way

**pipermerriam** 16:29
what is the inefficiency?

**.fjl** 16:30
Basically, the discv5 wire protocol is specifically optimized for talking to many different nodes, where you only send a couple packets to each distinct one

**.fjl** 16:31
If you want to transfer some kind of large data item, it will require many packets, and you'll pay with a lot of overhead

**.fjl** 16:31
It's much simpler to just send the data with a known prefix

**pipermerriam** 16:31
The overhead being...?  the packet headers themselves?  the encryption?

**.fjl** 16:32
I'm talking about the packet header, yeah

**pipermerriam** 16:32
If I'm understanding this correctly, doesn't this strip out some of the nice parts of discv5 (encryption and resistance to packet inspection/filtering)?

**.fjl** 16:33
You can encrypt the transfer of course, and you can also negotiate keys over the encrypted discv5 session

**pipermerriam** 16:33
(I recognize that you could still add encryption back into the mix... but since we already have the keys in discv5 sessions... there seems to be a nice convenience factor here)

**.fjl** 16:34
We are really talking about the same thing here, it's just a matter of perspective.

**jason.carver** 16:36
Is this right: the traffic multiplexer concept would require a server sitting "in front" of the discv5 one, dispatching to either discovery or a utp session.

**jason.carver** 16:37
Versus having a TALK message means being able to use a standard discv5 implementation, to wrap around our subprotocol

**jason.carver** 16:38
I suspect a lot of discv5 libraries are not ergonomically optimized for that dispatch use case right now, ie~ they are designed to bind to the port themselves, rather than to be handed a stream of packets from some upstream server

**pipermerriam** 16:38
how strongly do you feel about pushing something like uTP out of DiscV5?  Are you a strong 👎 ?  Are you willing to consider inclusion of a uTP style protocol into the DiscV5 spec?

We still intend to implement uTP over TALK for what we are building, but we'd like to contribute it down into the core protocol at some point.

**pipermerriam** 16:40
I think where we differ in opinion here is: "convenience/ergonomics of having it be part of DiscV5 vs overhead/sub-optimal use of discv5 packets".  For me the convenience/ergonomics wins, but I do see that using DiscV5 packets will incur an overhead penalty to the efficiency of the data transfer.

**samwilsn** 16:50
I'm not really seeing how you could differentiate packets on the same UDP port without either putting something in front of the discv5 protocol, or trying to parse every packet as discv5 and if that fails, falling back to another protocol.

**pipermerriam** 16:51
Looked over the spec a minute ago and the best route seems to be a new message type (`flag=4`)

**samwilsn** 16:51
If you use the talkreq/talkresp to send the `ST_SYN` and `ST_STATE` messages, then maybe used a different port for the uTP...

**pipermerriam** 16:52
or a new `protocol-id` but that value seems intrinsicly bound to the structure of the packet header, so I don't see how you could get around changing/omitting any of the rest of the header fields.

**samwilsn** 16:52
That would still require the whole AES encrypted header, no?

**pipermerriam** 16:53
yes, I believe so

**pipermerriam** 16:54
Either way, we aren't actually blocked in any way on this and can proceed using TALKREQ, it'd just be nice to have the base protocol support streams at some point but we can iterate towards that

**samwilsn** 16:54
At least having a way to "upgrade" a discv5 "connection" to a different protocol

**samwilsn** 17:01
I think the main issue is that there isn't a "connection" like HTTP+TCP, where the upgrade is requested through HTTP, but the connection is maintained with TCP.

**samwilsn** 17:02
discv5 would need some sort of connection identifier? Unless it has one.

**.fjl** 17:03
Yes, this is what I mean. In fact we already use it like that to multiplex discv4 and discv5 in geth

**.fjl** 18:07
Regarding this, I'm not strongly yes or no on this. My main motivation is avoiding lock-in. The discovery is the discovery. If apps using discovery require additional protocol to do their thing, they should be able to do it, preferably on the same UDP port.

**.fjl** 18:09
Since we cannot anticipate the needs of all future apps, I added the minimum necessary support for negotiating app-specific extensions, in the form of TALKREQ. It was also an explicit design goal to allow multiplexing discv5 and any other protocol, which is why the protocol includes an identifier and version in every packet. This is explained in the rationale.

**.fjl** 18:11
I really really want to have some kind of data transfer protocol that is friends with discv5, just think it doesn't need to be integrated in the discovery itself.

**samwilsn** 18:11
So the correct approach would be to set a different identifier/version once the TALKREQ/TALKRESP exchange is complete?

**.fjl** 18:12
There is really no correct approach, since you can literally multiplex it with any other other protocol, even with ones that aren't designed for it.

**.fjl** 18:12
But obviously it would be nice to make something that integrates in a nice and performant way.

**samwilsn** 18:13
So just send the raw uTP packets to the same port, try to parse them as discv5, and if they don't parse correctly, try a different protocol?

**.fjl** 18:13
That would be one possibility, but I think we can do better.

**.fjl** 18:15
BTW, which spec are you guys looking at for uTP?

**samwilsn** 18:15
I hear the RFC is pretty out of date

**.fjl** 18:17
BTW, sorry, but I need to drop off for today.

**samwilsn** 18:17
No worries! Thanks for the input ❤️

**.fjl** 18:18
Let me know if you find the official-ish uTP spec, or just any spec really.

**.fjl** 18:18
I'll create a write-up for this stuff over on the devp2p repo, but not today

**samwilsn** 18:24
Not sure how helpful it'll be, but transmission uses https://github.com/transmission/libutp/tree/fda9f4b3db97ccb243fcbed2ce280eb4135d705b exactly as its uTP implementation.


### 2021-05-20

**jason.carver** 01:17
I just wrote up a tiny guide for launching `trin` and `ddht` to talk to each other. Obviously it's rough around the edges, but the base discv5 layer correctly generates a session now.
https://gist.github.com/carver/f3c26d9adb28ea2b4e5d5bbe42b4f4b7

**deme1744** 06:54
This is the uTP spec I've been looking at: https://www.bittorrent.org/beps/bep_0029.html

**deme1744** 07:28
Regarding the discussion about over which base protocol to run this uTP (or any other stream based protocol that we decide to use): I was initially also thinking of, at least for now, having this separated from the discv5 spec. Just wasn't to sure about this as it would require that muxing capability as already mentioned above, and that would probably require a bit more changes to the implementations (In the Nim one for sure, some architectural changes are needed to properly split that off. Although one can of course just add that within the discv5 layer for now). And we would have to think about how to distinguish the two protocols without trying to decrypt too much. Hence why I asked about the original discussion regarding adding a sort of stream packet to discv5.

Anyhow, for now it could be separated, and not included in the spec. But we might end up doing something similar though. E.g. some parts would perhaps be reused. Like the header encryption, in case for example you would want to hide away the session id that else you would put in front of the payload to be able to distinguish packets without decrypting them. I think that the obfuscation properties would be nice to have.

In the end, both solutions can/will be similar, it is mostly a matter of wanting it in the discv5 spec or not (and part of discv5 code or not). The other option of sending the stream over the talkreq message feels a bit too much like a hack though, but it would do for now.

**deme1744** 07:37
Note regarding efficiency. uTP can throttle down packet size to 150 bytes in case of congestion (see spec linked above).


### 2021-05-21

**samwilsn** 17:37
Is `pip install 'idna<3'` in the ddht virtualenv going to cause any problems? I had 3.1 installed by default somehow.

**samwilsn** 17:40
<@!425615769280315392> should probably note the branch in the `launch-trin.sh` script too.

**jason.carver** 21:49
Did you try it with 3.1? I imagine it was just a "we don't know what will be backwards-incompatible at the next major version" restriction, rather than a "something is definitely wrong at >=3" restriction.

**samwilsn** 21:50
It just died complaining about the version. Seemed to work fine with 2.10 though.

**jason.carver** 21:51
`trin` works on master for me, does it not for you?

**samwilsn** 21:51
Wasn't anywhere to apply the bootnode patch

**samwilsn** 21:51
I could have an old master though 🤔

**jason.carver** 21:51
Ah yeah, there are a number of recent merges into master

**samwilsn** 21:51
kk

**jason.carver** 21:52
In fact if you refresh the launch script gist, you'll see that the patch is no longer necessary

**jason.carver** 21:52
because you can set the bootnodes at the command line

**samwilsn** 21:52
Fancy!


### 2021-05-25

**pipermerriam** 14:58
Implementers call in 3 minutes (I'm so bad at giving fair warning): https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09


### 2021-05-28

**pipermerriam** 14:38
I propose merging <#796057759858425866> <#688086042959806497> <#806927594092101642> into a single channel #portal-network by renaming <#796057759858425866>.  Speak up if you object.  i'll do this sometime next week if there are no strong objections.

**samwilsn** 14:38
Dear god, please.

**protolambda** 14:39
Don't delete the channels, but move them to the graveyard category for archival purposes


### 2021-06-01

**jason.carver** 15:04
https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09 nowish

**jason.carver** 15:04
<@!364458974906548225> ?

**samwilsn** 15:20
```
   DEBUG  2021-06-01 11:19:25,995       ddht.Alexandria  Bonded on Portal Network with 028bf207c2ba7d
5b1478b93e9c9ecb13e0f377310d5934ad355f6a76f5da111c successfully
```

That's what I should be looking for on the ddht side?

**jason.carver** 15:20
Yes, that looks right to me!

**samwilsn** 15:22
Neat

**jason.carver** 15:31
<@!510413979080720385> the `discv5` patch update that Sam posted is merged into `trin` master, so it should build again

**samwilsn** 15:31
Unless something else has changed again 😛

**samwilsn** 15:32
I should've pinned the version temporarily...

**samwilsn** 15:32
I need to organize my workflow better... Where can I find the definition of message 73 in a spec?

**jason.carver** 15:36
Hm, where are you seeing 73?

**pipermerriam** 15:38
well I swear I sent a message this morning saying I was missing today's call due to still recovering from being sick over the weekend.  But I'm not seeing it...

**pipermerriam** 15:38
nothing major, just still kind of wiped out, sorry for miscommunication.

**jason.carver** 15:38
Yeah, deme saw it somewhere, so I believe you X)

**jason.carver** 15:39
np, we figured it out fast enough, hope you feel better soon!

**deme1744** 15:41
Yeah, the message is real: https://discord.com/channels/595666850260713488/806927594092101642/849293926212567090 🙂

**deme1744** 15:41
Yes, great, I got it running and can see the logs now. Thanks

**samwilsn** 15:46
```
   DEBUG  2021-06-01 11:45:39,197  ddht.AlexandriaClient  TALKRESP failed to parse: InboundMessage(message=TalkResponseMessage(request_id=b'\xc2\xc5\xd3\xf2', payload=b'Invalid request: Failed to decode ssz:
 InvalidByteLength { len: 2, expected: 8 }'), sender_endpoint=Endpoint(ip_address=b'\x7f\x00\x00\x01', port=9000), sender_node_id=b';\x1f\t6\x9et\x1dm\xcd\xc7\xa9$\x07r\x0e\xd9*\r*a\x08\x1b\xaefE2\x9a\xc8B\xaeU\x8b', explicit_request_id=None)
Traceback (most recent call last):
  File "/home/sam/Code/statelessness/ddht/ddht/v5_1/alexandria/messages.py", line 184, in decode_message
    message_class = MESSAGE_REGISTRY[message_id]
KeyError: 73
```

**jason.carver** 15:54
I read this as there being an inbound (to ddht) message with an invalid message id, since the only valid ones are in `[0, 8)`

**jason.carver** 15:54
<@!689161464829050960>

**samwilsn** 15:55
Where are those defined? I promise I'll star the repository this time ^^;;

**samwilsn** 15:55
But yeah, I think you're right

**jason.carver** 15:55
https://github.com/ethereum/stateless-ethereum-specs/blob/master/state-network.md#wire-protocol

**samwilsn** 15:55
Oh.

**samwilsn** 15:55
They're in the state network spec, and not the portal network?

**samwilsn** 15:56
I'll dig into why trin is sending invalid messages.

**jason.carver** 15:56
Yeah, it's linked from here: https://github.com/ethereum/stateless-ethereum-specs/blob/master/portal-network.md#network-specifications

**samwilsn** 15:56
Aight, thanks.

**deme1744** 15:57
<@425615769280315392> Just tried some test talkreq with portal ping message
```
Jun 01 17:54:12.007 DEBUG discv5::service: NodeId unknown, requesting ENR. Node: 0xb3f4..df85, addr: 127.0.0.1:9009
Jun 01 17:54:12.007 DEBUG discv5::handler: Sending WHOAREYOU to Node: 0xb3f4..df85, addr: 127.0.0.1:9009
Jun 01 17:54:12.019  WARN discv5::handler: Session has invalid ENR. Enr socket: Some(192.168.1.34:9009), Node: 0xb3f4..df85, addr: 127.0.0.1:9009
```
This is probably the issue you were talking about, regarding checking the src address versus the one in the ENR, which is different here as I bound on 0.0.0.0

**deme1744** 15:59
When specifically binding to my local network address, I get:
```
Jun 01 17:58:36.055 DEBUG discv5::service: NodeId unknown, requesting ENR. Node: 0xe820..640a, addr: 192.168.1.34:9009
Jun 01 17:58:36.055 DEBUG discv5::handler: Sending WHOAREYOU to Node: 0xe820..640a, addr: 192.168.1.34:9009
Jun 01 17:58:36.074 DEBUG discv5::service: Session established with Node: 0xe820..640a, direction: Incoming
Jun 01 17:58:36.074 DEBUG discv5::service: New connected node added to routing table: 0xe820..640a
```
Which looks better.
No talkresp message gets returned yet however, but that is to be expected I guess.

**samwilsn** 16:00
You can try with https://github.com/quilt/trin/tree/quilt-process-requests

**jason.carver** 16:01
Yeah, this is probably the easiest workaround until my discv5 patch makes it into `trin-quilt` (which I haven't submitted yet)


### 2021-06-02

**samwilsn** 03:01
ddht is crashing on a `Nodes` with `total == 0`

**samwilsn** 03:02
The spec doesn't seem to prohibit that, although I _think_ nodes should always at least return themselves in `Nodes` (as opposed to an empty response)?

**samwilsn** 03:11
I've probably gotten a bit off topic with https://github.com/carver/trin/pull/30 but compatibility with ddht is improved 😛

**samwilsn** 03:15
<@!425615769280315392> I think the handshake is taken care of by `discv5`, but I wanted to double-check before closing #19

**deme1744** 07:41
Just tried your branch, it works for ping:
```
Jun 02 09:39:20.496 DEBUG trin::portalnet::protocol: Got overlay ping request Ping(Ping { enr_seq: 1, data_radius: 115792089237316195423570985008687907853269984665640564039457584007913129639935 })    
Jun 02 09:39:20.496 DEBUG discv5::service: Sending TALK response to Node: 0x77e1..d444, addr: 192.168.1.34:9009
```
and on our side
```
TRC 2021-06-02 09:39:20.497+02:00 Received message packet                    topics="discv5" tid=353091 file=protocol.nim:387 srcId=c8*9cc078 address=127.0.0.1:9000 kind=talkresp
(enrSeq: 1, dataRadius: ffffffffffffffff)
```

**deme1744** 07:54
hmm, in the `Nodes` message on discv5 layer `total` means the amount of actual response messages to return, not the amount of ENRs. So I think that should be at minimum 1 (as an empty response is still 1 response). I think the Nim implementation might actually also return 0 here, have to double check.
Anyhow, I see there is some discrepancy about this for the `Nodes` message in the Portal spec.

**deme1744** 07:56
However, I don't think that a peer should always at least return their own ENR. It is fine to send back an empty list, as the requests are done for a specific distance or set of distances.

**deme1744** 07:57
The own ENR should be returned on a request with distance 0.

**deme1744** 12:06
Our protocol implementation is located on our nim-eth repo (still on a branch): https://github.com/status-im/nim-eth/tree/portal-wire/eth/p2p/portal
There are some instructions there on how to use / test. For the actual light client we will probably create a new repo.
Put some quick notes regarding tests I did in a gist for now: https://gist.github.com/kdeme/36795f5deae7d02ce1785e9c7d501e53

**jason.carver** 22:02
What's the discrepancy in the Portal spec?

**samwilsn** 22:02
Portal spec says number of ENRs, discv5 normally says number of messages, IIUC

**jason.carver** 22:03
https://github.com/ethereum/stateless-ethereum-specs/blob/master/state-network.md#nodes-0x04
> The total number of Nodes response messages being sent.

**jason.carver** 22:03
Where are you seeing number of ENRs?

**samwilsn** 22:03
gah, I was looking at a specific commit.


### 2021-06-03

**pipermerriam** 01:38
<@510413979080720385> patched it earlier today

**jason.carver** 22:27
Oof, the optimizer in me is irritated to have to use uint16 instead of uint8 for the findnodes distances, just to support 256. I don't immediately see a better solution than hacking it by removing one of the options (like do we really need a distance of 1-bit away? so we could just skip it and start at 2->256, and shift it to 1->255). A hacky solution probably isn't worth saving a byte on each distance parameter, it's just bugging me.


### 2021-06-08

**pipermerriam** 14:58
implementers call happening now: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09


### 2021-06-09

**samwilsn** 03:08
https://github.com/carver/trin/pull/33

Support for manually specifying external ip address.


### 2021-06-14

**pipermerriam** 17:58
implementers call in 21 hours: https://www.worldtimebuddy.com/?qm=1&lid=5419384,100,2643743,1668341&h=5419384&date=2021-6-14&sln=9-9.5&hf=1


### 2021-06-15

**pipermerriam** 14:59
call now: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**pipermerriam** 15:18
From today's call:

- nethermind plugin at a point where we can start with figuring out how it interacts with `trin` 
- some minor fixes to `trin` to allow explicitly providing external IP address
- status SSZ library extraction is largely done, involved some amount of plumbing work
- i suggested teams look into what pieces of work they might be able to "snipe" CDAP participants with as project ideas.

**pipermerriam** 15:20
Would you guys like to resume taking notes on what gets discussed in the calls?  It was previously happening here: https://notes.ethereum.org/kva0bUSARI-I2VLx4eb6mw?edit  thanks to those that kept it up to date through the end of May.  Would you like to keep the same format?  Or do something like a github issue in the stateless specs repository?  Or something new?

**nick.ghita** 15:23
I've been tracking notes there - but missed the last two syncs. Happy to continue keeping the notes there up to date - but also open to whatever platform/format people prefer


### 2021-06-16

**pipermerriam** 22:56
Also, posting nick's dev update here for trin.  https://snakecharmers.ethereum.org/trin-development-update/


### 2021-06-17

**ogenev** 15:49
hey guys, could anyone point me to the gossip prototype repo in Go? I saw some notes about it in Weekly Network Research Call Notes.


### 2021-06-22

**deme1744** 08:10
I got sick yesterday so I' might not be able to join the implementers call later today, unless I feel better by then.

**pipermerriam** 14:42
implementers call in 20 minutes.

**nick.ghita** 15:19
<@!690224518383534174> It seems like that project is no longer in development afaik

**arnetheduck** 15:21
Say hello to fluffy 🙂 https://our.status.im/nimbus-fluffly/

**lightclient** 15:21
hello fluffy

**pipermerriam** 15:59
Wonderful post.  Thank you for pulling together all those resources into a single cohesive thing.  Very nice to have that as something easy to link to which really does a nice job of explaining all the pieces in one cohesive format.

**pipermerriam** 15:59
Also, FLUFFY!

**arnetheduck** 18:22
I'm just linking  it 😉 all credits go to <@510413979080720385> and <@!668862899569295360>


### 2021-06-23

**mithril1600** 21:15
heyo fluffy 👋


### 2021-06-24

**trent_vanepps** 18:15
added Fluffy to the WIP Discord Guidebook!

https://github.com/tvanepps/EthereumDiscordGuidebook/blob/main/README.md


### 2021-06-26

**pipermerriam** 19:54
I rabbit hole'd on some portal network ideas last night.  Wrote them down here: https://notes.ethereum.org/2DqkbLEZSn6-FdXWy07G2Q  

I'll plan to talk through the things in that document on the next implementer call.  (A: a concept for functionality that could be built on top of the base network functionality that takes advantage of cooperation along lines of mutual interest.  B: an idea for the storage rules for state data that seems theoretically promising as a route to improve data retrieval speeds)


### 2021-06-27

**konrads1315** 10:01
Hey Piper, I do not have access to this document, can you give me one ? 🙂

**pipermerriam** 15:28
try now, I always forget to publish those things


### 2021-06-28

**samwilsn** 03:51
Good way to test if anyone is trying to read it 😉

**konrads1315** 06:33
thanks, everything working now  👍

**austinhx** 18:36
Hi Fluffy team, I am on the Core Developer Apprenticeship program and for my project, I plan to implement the use of uTP instead of UDP in the nim-eth implementation of Discovery v5. I will keep you guys updated on the progress!

**pipermerriam** 18:39
Small correction in your statement which I'm sure you'll get ironed out as you research what needs to be done.  

BEP29 describes uTP which is a streaming transport built on top of UDP packets.

The proposed uTP over discv5 is still over UDP, but instead of uTP -> UDP it is uTP -> DiscV5 -> UPD.  So it's not "instead of UDP", but rather, just an expansion of the toolbox of tools we have to build protocols on top of discv5.


### 2021-06-29

**deme1744** 12:42
Hi <@!436721623014572042> , great to hear that. Feel free to also join our discord if you want to discuss something specific regarding the Nim implementation: https://discord.gg/Na5Ah9JS
If you have questions, feel free to ask early on. I'd also suggest to share a (draft) PR early on so we know the direction you are going.
Aside from that, I'll create an issue in nim-eth Github with a description, so that could also be a place to follow up on the technicalities of the implementation.

**deme1744** 12:47
As Piper mentioned, it is actually about using uTP to stream data from "within" the discv5 protocol. One part here is, obviously, the implementation of the uTP protocol. This can be for the bigger part  stand-alone from discv5 probably. Another part is how to properly integrate this with current discv5 packet and/or message types. There are some different approaches possible here, but I'm not sure if this is supposed to be part of your project?

**pipermerriam** 14:56
implementers call in 5 minutes

**pipermerriam** 14:57
(If anyone wants a standing invite to the call DM me the email address you'd like the invite sent to)

**pipermerriam** 14:59
https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**samwilsn** 15:30
<@!425615769280315392> did you have any thoughts on https://github.com/carver/trin/pull/33 ?

**jason.carver** 15:35
Looks good, merged

**samwilsn** 15:39
Perfect, here's the new discv5: https://github.com/carver/trin/pull/34

**jason.carver** 16:50
Also merged!

**samwilsn** 17:06
We're back to not allowing ENRs that don't match the actual public IP, btw

**samwilsn** 17:07
Apparently if a node isn't certain of its public address, it shouldn't send one.


### 2021-07-01

**pipermerriam** 15:58
I think that there are enough of you (CDAP folks) that it may make sense to look into prototyping one of the pending networks such as chain history (low difficulty), transaction gossip (medium difficulty).  This isn't meant to discourage anyone from working on the state network parts which is what the current teams are focused on righ tnow.

**kolbyml** 16:01
Much like aust9n I am also in CDAP and my project is also implementing the uTP sub-protocol for Discovery v5. I am planning to implement it in rust into the discv5 library Trin is using. Well he is implementing it for the Fluffy client. I think Fluffy and Trin are the two major clients trying to support the portal network therefore the two clients it makes sense to implement this in.


### 2021-07-02

**astarinmymind** 01:47
can you be more specific? what exactly does prototyping eg chain history entail?

**jiekai9348** 03:50
https://github.com/ethereum/stateless-ethereum-specs/blob/master/portal-network.md#chain-history-headers-blocks-and-receipts

**jacobkaufmann** 14:37
Is there an available kanban board or other project tracking resource that I can get read-only access to? I've done my best to collate various issues, posts and dev updates to get a picture of the state of development for various components, but it's incomplete/imperfect. This type of thing would be very helpful in evaluating various apprenticeship project candidates

If above is unavailable, is there a recording from the last weekly call? Thanks

**pipermerriam** 14:44
Call notes can be found here: https://notes.ethereum.org/kva0bUSARI-I2VLx4eb6mw

**pipermerriam** 14:46
There's no project tracking in place.  It'll be up to the Trin/Fluffy teams on whether they want to do something like that.  My expectations is that each team will (and currently is) maintain their own issue tracking, and that the specification for each network will serve as the development target.  That isn't to say that there isn't some additional resources that could help with onboarding new people to the project, but currently the weekly implementers call is our primary coordination point.  Teams are currently only working on the state network parts.

**pipermerriam** 14:48
what information are you looking for?  Can you provide some more context?

**jacobkaufmann** 14:58
There are a lot of various components that make up the portal network, and it would be helpful to have a view into what components are in what stage of development. For example, the double-batched merkle log accumulator, the Alexandria DHT, network bridges, or any one of the various subnetworks (tx, state, history). For each component, where are we in development? Is the spec complete, or is a proof of concept still underway? If under active development, what stage are we at, and what is the progression for the remainder of development?

Like I said, I have been able to map this out to a decent extent for most of the components, but hopefully that gives you some more context. I could also provide an example if above is unclear

**pipermerriam** 15:10
Thanks. This helps me understand better. Likely won't happen til next week but I think the main portal network document can be updated to contain this information pretty easily

**astarinmymind** 16:39
<@!364458974906548225> you use eth2 context/infrastructure a lot, but could you define it more specifically? are you referring to the ability to get cheap consensus nodes?
[attachment: Screen_Shot_2021-07-02_at_9.36.26_AM.png]

**kolbyml** 16:45
Just a quick question uTP would be used on any request if the data being sent surpasses the max packet size of 1280 bytes correct? I see it mentioned on message 8 Request Proofs specifically,  but from the discv-5 doc I am under the impression it would be used for any message which exceeds the limit.
I just want some confirmation if my impression was correct or not.

**pipermerriam** 16:51
I'm referring to the loosely discussed plans for sharding where validators need to jump between shards quickly and perform block validation (via stateless execution) on different shards.  A stateless client that does that is useful for protocol infrastructure since it would allow validators to do that job without having to maintain the state for each shard.  This is what I mean by "infrastructure".

**pipermerriam** 16:52
Roughly speaking yes.  More precisely, or maybe just different words for the same thing... uTP would be used for any data transmission between nodes that either 1: exceeds the UDP packet size or 2: is better modeled as a stream of data (which also likely would exceed the UDP packet size).


### 2021-07-04

**astarinmymind** 17:06
<@!364458974906548225> what are the two accumulator proofs referred to here proving?
[attachment: Screen_Shot_2021-07-04_at_10.05.44_AM.png]


### 2021-07-05

**konrads1315** 06:31
I think those proofs are proving that the received headers are in fact parts of canonical chain. I understand that this scheme look something like that, each full node will need to keep this additional data structure called double batched merkle log accumulator (fancy MMR tree: https://github.com/opentimestamps/opentimestamps-server/blob/master/doc/merkle-mountain-range.md) and update it with each new block.  Then when requested, those full nodes,  will be able to generate proof of inclusion from this data structure.

Similar scheme is described in fly-client paper (https://eprint.iacr.org/2019/226.pdf)

I wonder does this double batched merkle log accumulator solves all problems described in the paper i.e
1. Is it enough in the setting where block have different difficulties ? (researches in this paper needed to adapt MMR with addtional data about difficulties)
2. Do we need some sampling protocol or verification of at least few blocks to be sure that we got header from correct fork ?

If I am missing something obvious or this problems kinda does not affect portal client from some reason please let me know.


### 2021-07-06

**sky.cactus** 14:55
<@364458974906548225> Is there a weekly meeting right now, or did that get cancelled (I haven't been able to make it for a while)?

**pipermerriam** 14:57
Happening in 3 minutes

**pipermerriam** 14:57
Can someone post the link. I'm running a few minutes late.

**sky.cactus** 14:58
It would seem that I need a link.

**samwilsn** 14:58
https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**sky.cactus** 15:03
I was all excited to join for once, but I'm struggling to connect to the meeting.  I will keep trying, but it doesn't look promising.  😬  (it is probably me, not you)

**kipit** 15:16
Hello, I wanted to join this weekly meeting but looks like the link is not working, I end up in a zoom meeting with just myself (?)

**samwilsn** 15:16
We had a very short meeting today! Sorry about that.

**kipit** 15:17
ok no problem, my fault !

 will be there next one 🙂

**astarinmymind** 15:30
thanks! why is there 2 proofs?

**konrads1315** 15:37
from what I was able to find it is the best described in Alexandria network description - https://notes.ethereum.org/oUJE4ZX2Q6eMOgEMiQPkpQ?view#Canonical-Header-Accumulator

**pipermerriam** 16:54
One for each accumulator (master trie and the one for the current epoch)

**mike.ferris** 22:06
<@!364458974906548225> Potentially dumb question on accumulators: Is having the up-to-date accumulators necessary in order to validate the accumulator proofs? Or just to generate the accumulator proofs?

**pipermerriam** 22:09
Yes, and there are a bunch of ux hurdles to get over in order for clients to be able to quickly join the network and reliably have an up-to-date view of the accumulator of they have been offline for some time.


### 2021-07-07

**pipermerriam** 17:23
Anyone who wants an invite to the implementers call DM me with the email address you'd like the invite sent to

**mike.ferris** 19:32
Could you expand on this? I'm not seeing how this isn't a chicken-and-egg situation where you need the correct headers in order to verify that the accumulators you've received are correct, and you need the accumulators to verify that the headers are correct (part of the canonical chain). I might have missed something in my reading.

**pipermerriam** 21:05
I've got a write up incoming for this

**pipermerriam** 22:23
My thoughts on how we side-step the "chicken/egg" problem without having a `Header.accumulator_root` field added to the protocol.  https://notes.ethereum.org/KaMqlqxiQLCWyDoXCUCC4Q

**pipermerriam** 22:25
<@!843971820994822184> ^ lemme know if you have further questions.  I don't promise that document is incredibly well put together so if there's anything confusing speak up.


### 2021-07-08

**mike.ferris** 00:09
<@!364458974906548225> Very clear document, thank you! I have two related questions:
- could the accumulator root eventually be added to the block header? Or is there a reason that would never happen? 
- did the Alexandria POC ever implement any accumulator functionality? It doesn't seem to, based off searching "accumulator" etc in what I think is the most recent version:  https://github.com/ethereum/ddht/tree/master/ddht/v5_1/alexandria

**pipermerriam** 01:41
1: there is nothing keeping it out of the block header other than the overhead of getting it through the eip process and implemented in the clients. We should try to make this happen in the next hard fork but it might be a hard sell.

2: yes, it was implemented. Probably in a branch on my  fork of the ddht/Alexandria python code. I'm on my phone so I can't dig it up right now. I'll try to remember to give it for you.

**mike.ferris** 02:44
great, thanks! I'll remind you on the CDAP call tomorrow. Random question: why do a lot of your commits to the ddht and alexandria repos only have the commit message "d"?

**samwilsn** 02:45
We don't need no stinking commit messages 🤣

**pipermerriam** 04:01
<@!843971820994822184> here's the accumulator: https://github.com/pipermerriam/ddht/blob/0d943f564d6102aabf7d5fd499251b002c7401ee/ddht/tools/exfiltration.py

**pipermerriam** 04:03
so the commit message "d".  is short for "dirty" which is me committing work that doesn't fall into a clean commit.  When I'm in "figure it out" mode, I pile these up, and once I've got things worked out, I rebase them all away into well contained logical commits....  except that alexandria and ddht were proof-of-concepts and I was working "fast and loose" to just hammer out the functionality that I was experimenting with, so that later step of rebasing and cleaning up stopped happening, and even the code review stopped happening....

**mike.ferris** 15:30
Myself, <@!403199329520713728>, <@!556982778684637185>, and <@!690224518383534174> (all CDAP) are planning on working on Trin's chain history network implementation, and likely the transaction gossip implementation afterwards or concurrently (depending on the prior work's momentum). If that steps on anyone's toes, or if you'd like to join us definitely let us know!


### 2021-07-09

**mike.ferris** 15:23
To clarify, we'll keep all discussions about the above in this channel

**mike.ferris** 16:33
Ok so there's a few more CDAP people interested in working on the portal network components. How about we have a first "what the heck are we doing" open zoom next week. Everybody's welcome to join. I think the earlier in the week the better (I'm good for Monday), but here's a doodle poll that includes the whole week: https://doodle.com/poll/9nkmafpbxeaxsfca?utm_source=poll&utm_medium=link

Goal for this zoom is to get a sense for where each of us are at in terms of knowledge/experience/understanding around the portal network/ethereum in general, and get a rough plan for the work/research that needs to be done such that we can divvy it up and work in smaller groups.

<@!403199329520713728> <@!694014391288332358> <@!556982778684637185> <@!472419717970133002> <@!690224518383534174> 
And then it seems like <@!240180844130598912> and <@!436721623014572042> already have their projects scoped, but feel free to join.
Once it's scheduled I'll post the link so that any latecomers to this channel can join.

**jacobkaufmann** 18:35
Any way to make the poll more granular (e.g. by hour)? I have availability windows on each day, but it looks like I can either commit to the entire day or none of it

**mike.ferris** 18:36
my bad, i meant to make it granular by the hour. Let me see if I can fix it.

**mike.ferris** 19:16
Ok let's use this doodle poll instead: https://doodle.com/poll/9nkmafpbxeaxsfca?utm_source=poll&utm_medium=link

**mike.ferris** 19:17
Now that I'm thinking about it, I set the hours to 9-5 EST which might not make a ton of sense for a lot of us.

**mike.ferris** 19:18
⚠️ Thumbs-up this message if I should make a new one that goes outside of 9-5 EST ⚠️

**ogenev** 19:23
probably morning EST 9:00-12:00 is preferable  for Europe timezone

**mike.ferris** 19:24
Ok, what other timezones are we workin with here? It would be helpful to rule some out. I'm assuming we have some western US people, so 11 or 12 EST might be best for them

**acolytec3** 19:31
I'm not part of CDAP (instead on the EthereumJS team) but am interested in participating as life allows with the view of building out a JS/TS portal client (either as part of or alongside the main EthereumJS client).  I've been experimenting with chainsafe's implementation of discv5 and have gotten far enough to get a handshake succeeded with ddht and currently working to see if it'll say hi to fluffy.  I haven't done any deeper coding on it yet as I just jumped into this in the past week but will try to attend whatever time y'all pick as life allows

**acolytec3** 19:31
I'm EST for what it's worth

**pipermerriam** 20:01
oooooh... I'm so excited to have you guys joining the party!

**acolytec3** 20:43
I'd temper your expectations until I make some better progress. I'm standing on the work of others so far 😬 but we'll see how it goes

**pipermerriam** 20:56
I won't be mad.. Just disappointed 🤣


### 2021-07-10

**acolytec3** 01:00
Well, I can't take any credit for the underlying code but I have the chainsafe discv5-cli talking to both Fluffy and ddht so I'd call that progress for being so far behind the rest of the group 🙂

**acolytec3** 01:30
If anyone wants to try recreating it - https://gist.github.com/acolytec3/1e87b27478f1e5aed380e8c37b529cbd


### 2021-07-11

**mike.ferris** 20:53
11 AM EST Monday (tomorrow) seems to be the consensus for the CDAP Portal Network sync call. I'll post a zoom link here at meeting-time, and a summary afterward for anyone who can't make it.


### 2021-07-12

**mike.ferris** 14:58
https://zoom.us/j/93212035137?pwd=bVRMeitSWmp1ZlNOVFBmS2lxRWlqUT09

**jacobkaufmann** 15:39
New link because time limits https://us04web.zoom.us/j/9109194443?pwd=WkFiekc4RG1mVUJFbmtDc1AzbGYrQT09


### 2021-07-13

**pipermerriam** 14:54
Implementers call in 7 minutes. I'm gonna be 5 minutes late. Can someone post the zoom link?

**acolytec3** 14:54
https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**pipermerriam** 15:22
I have the next 30 minutes free of anyone wants to do something quick

**mike.ferris** 15:23
i'm down

**mike.ferris** 15:24
<@!694014391288332358> <@!403199329520713728> <@!690224518383534174> <@!472419717970133002>

**pipermerriam** 15:25
https://us02web.zoom.us/j/84307643951?pwd=cS9XQWRZZGlyY0NyeTd6NTJRRWJFUT09

**newweiv** 21:26
Sorry, I was not able to make the meeting for portal network discussion yesterday. Is there any summary of the meeting? i'm leaning towards doing something with implementing utp subprotocol for discv5, and i've talked briefly with kolby about working together, since he is doing something similar.

**mike.ferris** 21:55
CDAP Portal Network discussion notes: https://hackmd.io/tyccZQ2HSVuRJsz321i-qA

**newweiv** 22:50
are we planning on holding weekly calls or anything like that?


### 2021-07-14

**mike.ferris** 00:07
I think our weekly status call can just be the general Portal Network meeting (Tuesdays at 11am EST), and then we can keep the Monday at 11am meeting for less formal work-together sessions if we want

**acolytec3** 01:52
I know I've mentioned this a couple of times but here's the repo for my typescript implementation of the portal client so far - https://github.com/acolytec3/ultralight

**samwilsn** 02:39
How's the implementation been going so far?

**acolytec3** 09:46
Early days right now. At this point, I've really just proved that the chainsafe discv5 implementation in typescript can talk to the equivalent in Nim and Python. Next step for me is to try and do some work in the lower levels of their code to enable the TALKREQ message type and then start wrapping my mind around the specifics of the current state of our spec. I suspect it'll be slow going for a bit

**samwilsn** 14:04
That's some serious progress!

**acolytec3** 15:36
Well...<@&595681771690000403> already has a basically working discv5 client so I'm really just tinkering around the edges.  Basically took this https://github.com/ChainSafe/discv5-cli and added a really simple json-rpc server to give me something to work with as I'm working on the deeper levels of the portal network specific pieces

**pipermerriam** 17:54
With respect to network design for our discovery v5 sub-protocols....

Currently, we are looking at as many as maybe 6 independent sub-protocols.

- state
- history
- canonical block index
- canonical transaction index
- tx gossip
- new block gossip

Each one of these is easy to model as its own sub-protocol and there are benefits to doing so.  Here are the benefits as I see them:

- the ability to only use the parts you care about....  stateless clients that only care about validating blocks could only be part of new block gossip.....  miners could choose to only participate in tx gossip.... 
- keep differently shaped data stored separately..... 1 billion transactions vs 12 million block bodies... canonical transaction index data is way less important that chain history data so we probably don't want to apply the same eviction rules to them....

But doing 6x new sub-protocols, all with their own PING/PONG/FIND/FOUND message pairs might be a lot of architecture overhead.  Every one has to manage its own routing table and it may be architecturally complex to try and do this in a sane manner.  So the **challenge** is for us to look at how we can make this architecturally less complex.  Is there a way for us to establish a common sub-protocol that contains PING/PONG/FIND/FOUND such that we can build a common "overlay-network" sub-protocol that is used by all 6 of these sub-protocols?

**pipermerriam** 19:06
Here is a document that might be a viable starting point for this: https://notes.ethereum.org/tPzmxQD_S3S3uvtpUSA0-g

It defines a new sub-protocol that I'm calling the `"overlay"` protocol, which would in theory provide an re-usable general purpose protocol for establishing and managing an overlay network for any number of other sub-protocols.

**pipermerriam** 19:07
This same design could in theory be extended to `FINDCONTENT/FOUNDCONTENT` maybe as its own general purpose sub-protocol for content retrieval.

**jacobkaufmann** 20:40
It's not clear to me how another layer, the "overlay" protocol, would remove the need to maintain separate routing tables for each sub-sub-protocol (e.g. history). If the PING/PONG/FIND/FOUND messages specify  `sub_protocol_id`, wouldn't each node need to maintain a separate routing table for each unique `sub_protocol_id`?

**ogenev** 21:37
I think the ''overlay'" protocol idea is to just remove the boilerplate code of duplicating all messages for every sub-protocol, it still needs to maintain separate routing tables?

**jacobkaufmann** 22:36
That is not my understanding. Removing boilerplate could make implementations less complex, but it would not make the network(s) "architecturally less complex"

**mike.ferris** 23:10
or can you still use a single routing table, and the information about which nodes support which sub-protocols is embedded in the ENR?

**pipermerriam** 23:12
It's what <@!690224518383534174> said, removal of boilerplate, by having a standardized protocol that implements the management of the overlay networks for an arbitrary number of networks it makes it easier at the implementation/architecture level

**pipermerriam** 23:15
I think it is N routing tables for N sub-protocols, all built on the same base "overlay" protocol (who's purpose it is to standardize the protocol messages).

**pipermerriam** 23:16
This also removes some level of specification overhead.  If we had 6x sub-protocols (state/history/canonical-txn/canonical-block/tx-gossip/new-block-gossip) then we also have to have 6x specifications which all duplicate the same PING/PONG/FIND/FOUND messages and some of which also duplicate the same FINDCONTENT/FOUNDCONTENT messages.

**pipermerriam** 23:17
In theory there is some streamlining that can be done.  Things like liviliness checks can probably be shared across sub-protocols.  A recent success checking liviness in the "state" sub-protocol is probably adequate for skipping the liviliness check in the "history" sub-protocol.


### 2021-07-15

**kipit** 10:26
Intuitively, this seems to be the best / easiest solution to implement. Why is it not the case <@!364458974906548225> ?

**deme1744** 13:02
I actually assumed that this was the way to go, and for now, have implemented findnodes/nodes portal message types, by just using the base routing table of discv5 (This is in fluffy). 
It would indeed require some additional info in the ENR, and eventually might make use of the topic advertisement system when this gets added in discv5.
Having 6 additional routing tables seems...ugh. But perhaps it will be needed to find useful nodes quick enough..?

**jacobkaufmann** 13:08
Even if you have a single routing table, you will have to maintain some per-sub-protocol information on the nodes in that table to track which sub-protocol(s) each node participates in, correct? I don't know that there's any way to get around logically maintaining a routing table for each sub-protocol

**pipermerriam** 13:09
Combining routing tables isn't viable. Explanation in a bit when I have a minute to write it down.

**deme1744** 13:09
You'd have that data in the ENRs. But yeah, you'd need some additional information probably stored per node per sub-protocol, like radius and such. Data that comes from the sub protocols basically.

**jacobkaufmann** 13:13
Yeah, but even if that data is in the ENR, my thought is that you would want some structure on top of that so that you don't have to filter the routing table each time based on ENR information, so effectively you have separate routing tables

**deme1744** 13:14
Sure, you could do that. But be aware, that not all the nodes you contact will come from the routing table. A lookup will start from the routing table, but might eventually lead to a node that you will not store in the routing table.

**pipermerriam** 13:14
Primary reason is that there is limited space on each routing table bucket and you would end up in a degenerate state where a bucket is full but also has no entries for a given sub-protocol.

**deme1744** 13:14
Sure, but that is why we have lookups, no?

**pipermerriam** 13:16
No, we have lookups to be able to quickly and effectively navigate the network without requiring individual nodes to have full information.

**pipermerriam** 13:16
And this makes that worse/less effective

**deme1744** 13:19
Yeah, it will add delay, no doubt. But you could still do a first initial lookup, to get more nodes near that ID, and then do the data lookup on those.

**deme1744** 13:21
I personally wouldn't really dismiss it as not viable, without further testing/looking into this.

**ogenev** 13:33
Overlay network makes total sense to me, I thought that this was the plan from the beginning, didn't expected 6 PING/PONG specifications, one for every sub-protocol 🙂

**ogenev** 14:03
is this limit 16 node entries?

**pipermerriam** 14:12
Yes, 16 tends to be the reasonable limit.

**pipermerriam** 14:16
So this delay translates directly into increasing then total number of round trips necessary for network lookups which translates directly into user facing performance, and my expectation would be that it would be in the 5-20% range in terms of how much additional overhead would be incurred by this.  Assuming this is correct (which it may not be), that means incurring a 5-20% performance penalty for saving ~10kb of memory and a small amount of management overhead for the additional routing tables.  You also incur some additional maintenance cost by having a non-homogenous routing table for which you have to filter every lookup.

**deme1744** 15:26
Yeah, that all makes sense. I'm just a bit conservative when adding complexity for performance improvement that is perhaps not required (I was also wondering if there are security implications, but probably not, considering the amount of nodes on the different networks will be similar). Anyway, I get that in portal the amount of lookups is very important as it is directly related to the UX, and that this might already be an issue without this additional delay.
Looking at it a bit more, I guess there is also a complexity added by going the single DHT route, the overhead you talk off, additional filtering on findContent (like the enrs you return there in case of no content), and the fact that you'd need still some table per sub-protocol with subprotocol specific data anyway. And the different DHTs allows you to abstract the whole thing even from discv5 (not that this is such a good reason, but ok). So it seems justified ... I think 🙂

**pipermerriam** 15:28
Lots of quick replies by myself this morning on my phone between dropping kids at school and morning gym workout.  I appreciate the push back.  I get stuff wrong all the time and I'm always happy to defend my ideas and have them scrutinized.

**pipermerriam** 15:29
I'm not 100% sure that a client implementation couldn't find a clean API using some kind of merged routing table.

**samwilsn** 15:31
If you had a single routing table, how would you guarantee you kept a even single node for a given subprotocol? Couldn't you lose all information about the portal network?

**deme1744** 15:32
Well, you might not indeed. But the Global DHT should have them somewhere ;). But sure, this is the delay we talk about, to get those nodes, each time again, for each piece of data you need.

**deme1744** 15:33
Because if you could not guarantee even that, then how would you bootstrap your specific routing tables, starting from the discv5 routing table?


### 2021-07-16

**samwilsn** 17:25
Totally forgot to reply to this ^^;;

If you walk the global DHT for nodes closer to your target, there's no guarantee that the closer you get, the more likely you'll find a node which speaks your subprotocol, right? So essentially you lose all the nice properties a DHT gives you, and you'll end up just randomly walking the entire network until you happen across a node that is close and speaks the subprotocol.

**samwilsn** 17:26
>.>

**samwilsn** 17:26
<.<

**samwilsn** 17:26
I think.

**pipermerriam** 17:52
<@!689161464829050960> my mental model lines up with your thinking

**mike.ferris** 17:59
<@!364458974906548225> kind of bikeshedding here, but why call them "overlay" network and "content" network when they both seem to be overlay networks? If i'm understanding correctly they could instead be called "routing-overlay" and "content-overlay"

**pipermerriam** 18:05
The distinction may not be necessary but I **do think** that it is necessary.  Things like state and history are both going to use both.  I'm not sure about transaction gossip.  I don't think that the "content" network will actually be the right tool for transaction gossip.  If that is true, then bundling them together means that tx gossip network doesn't end up using the "content" parts.

The reason I am not sure tx gossip will use the "content" network stuff is that data in that network doesn't "live" anywhere specific.  You don't go find a transaction the way you find a piece of state data or history.  Instead the transactions "flow" around the network freely but ephemerally and you as a node passively discover, receive, and propagate the transactions around the network.  For this we do still need something like uTP since transactions can exceed the UDP packet size, but we don't need FINDCONTENT/FOUNDCONTENT.

**pipermerriam** 18:06
our functionality graph looks something like:

- overlay stands on its own
- uTP stands on its own
- content stands on top of overlay & uTP
- maybe a generic gossip protocol that stands on overlay and uTP (but I'm doubtful that this abstraction makes senses because tx gossip and header gossip both work very differently so doing them custom seems more appropriate)

**deme1744** 21:21
Right, good point regarding the walking towards a target. Makes sense that this property is not necessarily upheld indeed. I guess the point I was rather trying to make was towards the guarantee in the original question.

**samwilsn** 21:23
Right that makes sense. I guess my train of thought was that if you keep at least one subprotocol node you have an entry point to start from.

**deme1744** 21:24
Yeah, in practice not really be an issue, there will be sufficient nodes. But even if it is, random target searches should lead you to them eventually.

**deme1744** 21:24
And then when you can swap to the specific DHT they are on, your are settled, and don't have the issues of the common DHT


### 2021-07-19

**jacobkaufmann** 13:50
Here's my first draft of a basic chain history specification: https://hackmd.io/ctTNH9xsSu2ci9DeGidUsQ?view

All feedback welcome and appreciated. I figure it's better to get feedback early so that we can agree on some basic structures and begin to implement them.

I'm not sure whether `radius` values should be part of the ENR. This appears to be the only sub-protocol specific node information to communicate. In my experience, flexible key-value structures like the ENR are easy to abuse and can make implementations less straightforward, so my preference is to keep it external to ENR and keep ENR minimal

**konrads1315** 14:10
just fyi <@!694014391288332358>  I got some nice answers from Piper about chain history network in this github thread - https://github.com/ethereum/stateless-ethereum-specs/issues/66 (maybe there will be something useful there for this new spec)

**jacobkaufmann** 14:17
Nice, thanks for sharing!

**mike.ferris** 14:55
<@!694014391288332358> re: radius in the ENR, vs in the PING/PONG (which is the only current alternative as far as I can tell), this doc points out that checking node liveness (or checking radius) via Ping everytime a node is added to the table is a DoS vector: https://github.com/ethereum/devp2p/blob/master/discv5/discv5-theory.md#table-maintenance-in-practice, so we can't guarantee that we'll immediately have a radius after we get a NODES message

**mike.ferris** 14:56
so ENR might be the best way. I do agree about abuse/bloat (is there precedent for what should and shouldn't be added to the ENR?), but I wonder what you mean by make implementations less straight forward. Once you've got the ENRs it seems pretty trivial to extra key/value pairs.

**mike.ferris** 15:00
or if we want to leave them out of the ENR, we could just add them to the NODES message: `Container(total: uint8, enrs: List[Bytes, 32], radii: List[Bytes, 32])`

**jacobkaufmann** 15:49
Thanks for taking a look. The bloat is my main worry in adding stuff to the ENR. And by less straightforward, I mean that if we begin to add more protocol-specific things to the ENR, the logic to interpret the ENR could become messy as opposed to representing that information in a separate structure(s) that's easier to reason about/more explicit.

About the node checks via `PING`. I think that's a good point that we may want to include radius information in the `NODES` response.

Can you leave those comments on the doc? Might be better to track the discussion there

**mike.ferris** 15:50
Will do. Thanks for making this doc btw.

**mike.ferris** 16:02
another point against using the ENRs is that the radius updates quickly after hitting the storage limit, and each ENR update requires publishing it to a bunch of peers who don't necessarily care

**jacobkaufmann** 16:21
Right. Putting dynamic information in the ENR would add overhead for a node and its neighbors in each sub-protocol or overlay network it participates in (assuming it uses the same ENR for all)


### 2021-07-20

**pipermerriam** 07:45
I think ENR is probably not the right choice (for the various reasons that have been discussed here). Also, knowing the radius of another node can be "fuzzy". Not critical that we always have perfect information, only that we "eventually" get the information. Think through what sort of decisions a node makes based on another node's radius....

**samwilsn** 15:04
State implementers call right now, unless it's been cancelled

**ogenev** 15:08
link or it is canceled?

**samwilsn** 15:08
https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**newweiv** 16:07
will the weekly portal-network meeting be tuesdays at 10AM?

**mike.ferris** 16:45
Not sure of your timezone, but it's 11AM EST

**pipermerriam** 20:27
<@!403636673914863626> supposing I were making a slide using the 4 main wizard of oz characters,  Fluffy is the lion,  Trin is the tin man, is EthereumJS Dorothy or the Scarecrow?

**acolytec3** 20:27
hmm, probably the Scarecrow since I still don't feel like I have a brain for this stuff, 🙂

**pipermerriam** 20:28
love it

**acolytec3** 20:28
which makes ddht Dorothy because...it still hasn't found it's way home?


### 2021-07-21

**acolytec3** 15:09
Can anyone give this avowed non-rust dev a brief splainer on how to build/run trin?  Note, I'm running Ubuntu 20.04 if that matters.  I've cloned the repo, done this bit `TRIN_INFURA_PROJECT_ID="YoUr-Id-HeRe" cargo run` and rust throws a bunch errors like `error[E0658]: const generics are unstable` and then dies with `error: build failed`

**acolytec3** 15:10
I saw several stackoverflow conversations about needing to switch to a rust nightly compiler version and tried what was suggested here https://github.com/paritytech/substrate/issues/8590 with no luck

**acolytec3** 15:10
`rustup show` gives the following output for compiler versions that I'm using:

**acolytec3** 15:10
```
Default host: x86_64-unknown-linux-gnu
rustup home:  /home/jim/snap/rustup/common/rustup

nightly-x86_64-unknown-linux-gnu (directory override for '/home/jim/development/trin')
rustc 1.55.0-nightly (b41936b92 2021-07-20)
```

**nick.ghita** 15:13
trin's compiling on my laptop, here's my `rustup show` output 
```
Default host: x86_64-apple-darwin
rustup home:  /Users/nickgheorghita/.rustup

stable-x86_64-apple-darwin (default)
rustc 1.53.0 (53cb7b09b 2021-06-17)
```

**nick.ghita** 15:14
maybe try switching to stable rather than nightly? i believe it's `rustup default stable`

**acolytec3** 15:16
Hmm, must be my setup then. I switched to stable and it's still throwing the same errors

**nick.ghita** 15:17
did you try unplugging and plugging your laptop back in?

**nick.ghita** 15:17
jk, yeah i'm not sure but at this point maybe uninstall/reinstall rust seems like the next step to try

**acolytec3** 15:18
ok, will give that a shot.  And I'll give it the old reboot just for the heck of it.  You never know on a box as old as mine.  Could be a bad circuit that just hates rust (both the physical and the programming language kind)

**acolytec3** 15:20
I implemented very very primitive support for TALKREQ/TALKRESP messaging in the typescript discv5 library and got 2 instances of ultralight to exchange messages successfully but whatever I did also broke connectivity support with fluffy, so one step forward, two steps back as it were

**samwilsn** 15:24
What's the output of `which rustc`?

**samwilsn** 15:24
And `rustc --version`.

**acolytec3** 15:24
```
jim@MungoBungo:~/development/trin$ which rustc
/usr/bin/rustc
jim@MungoBungo:~/development/trin$ rustc --version
rustc 1.47.0
```

**samwilsn** 15:25
Ah, okay. You have a global rust installed as well as the version from `rustup`

**samwilsn** 15:25
So you'll want to uninstall that, or fix your path so that the `rustup` version is found first.

**acolytec3** 15:25
I think I installed it from snap rather than the install script so maybe that's the issue?

**samwilsn** 15:25
That certainly could be it.

**acolytec3** 15:26
ugh, package management, there to make sure we don't get anything else done

**samwilsn** 15:26
Heh, yep. 😦

**acolytec3** 15:26
it's almost as bad as dependency management in JS/TS 🙂

**samwilsn** 15:26
Whoa, nothing's that bad.

**acolytec3** 16:54
Well, that solved the install problem but now trin is complaining about not being able to create a ROCKSDB directory.  I specified a path and then did `chmod 777 /path/to/db` and it's still throwing this error:  ```
thread 'tokio-runtime-worker' panicked at 'called Result::unwrap() on an Err value: Error { message: "Failed to create RocksDB directory: Os { code: 13, kind: PermissionDenied, message: \"Permission denied\" }." }', src/portalnet/protocol.rs:234:46
```

**acolytec3** 16:55
Sorry, I can take this to DM or some dedicated Trin discord channel/server or something if this is clogging up this channel

**nick.ghita** 16:55
you'll need to have rocksdb installed on your system

**nick.ghita** 16:55
sorry - should probably update the readme to include that

**acolytec3** 16:56
Hah, no worries.  I can submit a PR.  There were a couple of others I had to install too, clang, openssl, etc.

**acolytec3** 17:03
<@!439193900096290816> Looks like I've already got `librocksdb-dev` installed.  Do I need any of these others?  - https://packages.ubuntu.com/search?searchon=sourcenames&keywords=rocksdb  I'm on focal

**nick.ghita** 17:11
I'm not sure tbh - is trin still complaining? These are the instructions I use to install it on my ubuntu cloud instance

**nick.ghita** 17:11
https://pyrocksdb.readthedocs.io/en/v0.2.1/installation.html#building-rocksdb

**acolytec3** 17:13
Yeah, it's still throwing the same error so I dunno.  I'll come back to it later and hopefully not clog this channel up anymore


### 2021-07-22

**pipermerriam** 07:22
Don't worry about clogging things up, that's what this channel is here for

**pipermerriam** 08:18
Talked with Barry whitehat yesterday and it sounds like they might have a viable solution for both DOS protection and peer ranking that could be layered onto our planned DHT networks. Status may have already implemented the DOS protection/mitigation in their main client. It's a ZK based gadget that can be used to establish a whitelist of allowed senders (such as using ZK to prove that you control the private key to an EOA with a non zero balance). From there it uses ssss (shamir's secret sharing scheme) and more math magic such that anyone who exceeds the sending rate limits will reveal themselves, allowing them to be added to a sort of ephemeral shared global blacklist.

Probably not did that's in any way immediately pressing but nice to know it exists.

**acolytec3** 09:20
https://vac.dev/rln-relay Here's the write-up on their concept

**acolytec3** 09:25
And here's a good audio discussion of it and really interesting history on whisper if you like that version. https://www.zeroknowledge.fm/186 The one question I have on this particular approach is I think Status relies on the idea of using a smart contract to register every participant in the network (at least I think Oskar describes that in the podcast) and I'm assuming that won't work for our use case so wondering if there's another way to enforce network membership in the way that spammers would still dox themselves into the blacklist?

**pipermerriam** 12:36
Also, I think I figured out a viable storage layout that let's us move from the GetNodeData approach with O(log(n)) access cost to nodes storing contiguous sections of the state trie with O(1) access costs for our state network that is viable under the current merkle trie layout. Will work on a write asap.

**pipermerriam** 13:39
Ok, I'm not sure whether this is at all clear, but here is my proposal: https://notes.ethereum.org/h58LZcqqRRuarxx4etOnGQ

**pipermerriam** 14:15
<@!453997683431178243> I'd be curious to get your 👀 on this since it is a problem you spent time on.

**deme1744** 14:15
So this is about moving away from storing & providing every trie node over the network and instead just provide the leave nodes and their proofs? I remember a post where it was described on how this solution was more complex because of proofs needing to be updated continuously? Although, honestly I didn't really understand how that was so different with having to walk the trie again for updates also. Any insight here, why the change? (I mean, don't get me wrong, I think it makes sense, for example just for the O(1) network lookups, just curious)

**pipermerriam** 14:17
The change is that we could never figure out how to assign the data in such a way that it was viable due to the imbalanced nature of the contract storage tries.  The *constant* updating of these proofs is something we'll have to look into whether it will be a problem.

**deme1744** 14:17
Right, I forgot that there was that issue also

**pipermerriam** 14:19
I'm still really skeptical of my proposed solution because I know that there are multiple smart people who have tried to tackle this and nobody figured it out with a **lot** of thinking and problem solving...  but I think what I'm proposing has all of the properties we've been trying to get....

**pipermerriam** 14:21
That property being that all of the "leaf" data is randomly and evenly mapped across the 32 byte keyspace without needing to know anything about how the data is actually distributed as a whole.

**jlokier** 16:00
Randomly mapping expands the amount of storage you need on proofs.  The way the storage is mapped looks to me like almost every storage slot will have to be accompanied by a proof the size of its path in the storage trie, because small accounts' storage slots are spread out among different nodes. This is because proof size reduces when related values in the same Merkle subtrees are kept together.

**jlokier** 16:04
The problem of imbalanced storage sizes is quite a problem though as you rightly pointed out though. and I suppose the proof sizes are small for small accounts, so perhaps it balances out.

**pipermerriam** 17:32
I think that being able to reason about this probably requires doing the work to either properly cumpute/model what this ends up looking like in practice or to actually enumerate the state and populate the storage of some nodes and see what it looks like and how much overhead we are seeing in terms of proof storage vs leaf storage. In general I think your assessment is accurate, that a lot of storage slots will exist in isolation with their accompanying proofs.


### 2021-07-23

**mike.ferris** 16:30
<@!240180844130598912> <@!403199329520713728> <@!690224518383534174> <@!694014391288332358> <@!556982778684637185> <@!472419717970133002> <@!403199329520713728> <@!755612893046636585> PortalNet CDAP Monday meeting at 11 AM again? Thumbs up this message if that works for you (thumbs down if not and we'll accommodate that). I'd think we're mostly going to talk about the Chain History work and sync about implementation of that PoC. Everybody's welcome though.

**kipit** 16:30
Will be there !

**kipit** 16:31
Sorry kinda missed the all week, was at ETHcc !

**kipit** 16:31
Crazy week

**mike.ferris** 16:32
Very jealous, hope it was a good time.

**mike.ferris** 16:35
<@!755612893046636585> is looking for a project (chain history might have too many chefs, TBD), and a little while ago <@!364458974906548225> mentioned he had a project in mind around an integration testing framework for p2p clients that we could use for portal network. I might be butchering that description, but <@!364458974906548225> do you have any more info you could point Victor to about that? Or advise whether that's something someone should work on now or not

**acolytec3** 18:11
On an unrelated note, the JS/TS `discv5` library now supports `TALKREQ/TALKRESP` so now ultralight can start participating in useful conversations with fluffy (and trin if I can ever get Ubuntu to cooperate). I'll be updating the repo this weekend with instructions on how to get something like real interop going

**jason.carver** 18:17
<@!403636673914863626> maybe the `TRIN_DB_PATH` environment variable is set to a folder that your user doesn't have access to write to? Or maybe its parent directory is missing?

**jason.carver** 18:27
Yeah, this seems promising! One interesting effect is that a node becomes perpetually responsible for any given account, so as the state root changes, you'll still ask the same node for updates to that account. Although the address hashes are randomly distributed (kind of, more on that in a sec), the *interest* in addresses is probably not. Most users will hit the ENS registry at some point, for example. This is similar to the problem of everyone being interested in the peer that's storing the state root, but at least that interest is for a limited time period. Once a node launches, it would perpetually be responsible for the same accounts (roughly). So there could be some incentive to re-roll the private key if you start hosting a "too-hot" spot of the state.

**jason.carver** 18:29
Anyone can do some work to tilt the balance away from random distribution (just run a bunch of hashes on random addresses), but of course there is a cost to create those addresses, if you want to unbalance the trie. (Although it's a one-time cost that's borne indefinitely)

**jason.carver** 18:33
So we would need to do some analysis on how big a slice of state a client might choose, and look at the cost of making that state 2x or 10x bigger than the others. (ie~ how much gas do you have to spend to create a bunch of addresses with the same first byte. Assuming the clients tend to split the state space into 1/256 chunks (which seems a reasonable approximation: it would mean storing less than 1G), how much gas would it take to store `1/25.6 * (total number of addresses)` in the state. This ignores storage, but the principle is the same, for when we go a bit deeper on the analysis.

**acolytec3** 18:42
I guess it's possible but I've passed in my home directory and the directory trin is running from and get the same result

**acolytec3** 18:42
that same `permission denied` error from above

**acolytec3** 18:43
and `ls -l` says I'm the owner on those directories

**acolytec3** 18:44
does `cargo run` run as a different user?

**acolytec3** 18:46
well...I'll be.  I don't understand why since the user I'm running with on Ubuntu is the owner of both my home and the trin directories but it works when I set the `TRIN_DB_PATH` to `~/development/trin` but not when I do `~/` 🤷‍♂️

**acolytec3** 18:46
now to see if ultralight can talk to it

**acolytec3** 18:56
Woot woot, Ultralight and Trin talking to each other.  Ultralight doesn't know how to speak `portal` protocol yet but at least they're on the same wavelength, from 🤝  to 😕
[attachment: unknown.png]

**jason.carver** 19:55
<@!364458974906548225> no need to reach out to <@!755612893046636585> , I just got him kicked off on the project

**samwilsn** 19:58
I would argue that `D` doesn't hold unless you can guarantee that a node in your own routing table has the data you want (which I don't think you can?)

I think kademlia gives you `O(log(n))` at best for lookups.

**samwilsn** 19:59
Read this as "kicked off the project" initially and was quite shocked.

**jason.carver** 20:01
Yeah, I agree with you, that the statement as written is not correct. My eyes auto-corrected to `0(1)` *content* lookups, each one of which takes `O(log(n))` network lookups

**samwilsn** 20:01
I guess you could argue that `n` is bounded, so you have `O(1)` but that screams shenanigans.

**jason.carver** 20:03
Then in the naive network, a single account lookup takes `O(log(n))` content lookups, which takes `O(log^2(n))` network lookups. (I'm still using very loose definitions, and these should probably be different n's)

**samwilsn** 20:03
Wait... I don't even think its `O(log(n))`, it's `Ө(log(n))` if my memory about `Ө` serves.


### 2021-07-24

**pipermerriam** 21:42
Carver's note about content vs network is accurate with respect to my intentions.  For any piece of state, I can know the exact position in the network where it will live.  I still may need to do some amount of network traversal to identify the nodes that are close-enough to actually have the data.

**pipermerriam** 21:46
Something that needs more eyes on this is the distance function.  I went with an absolute distance function that wraps the keyspace around on either side.  The reason for this is that xor doesn't preserve locality and I believe that we do need a locality preserving distance function in order to preserve the desired property that nodes store contiguous sections of the trie.  I'd like more eyes on this to validate/invalidate that xor doesn't gives us the properties we want and that either the proposed distance function seems appropriate or any suggestions on a different distance function.  Wrapping the keyspace on either end may be un-necessary complexity, since there's no benefit at the merkle proof storage level...  but I think that if we don't wrap it, the data on the far edges of the trie will naturally end up with 1/2 as much replication....


### 2021-07-26

**pipermerriam** 02:06
I'll plan on not formally presenting my idea for the  alternative layout aimed at providing O(1) state access on this week's call. I think recording at least that part of the call probably makes sense. I would like to check whether at least one person from each team will be present.

**mike.ferris** 15:01
CDAP Sync: https://zoom.us/j/99815556114?pwd=T1ZueWhmc3JvVm0rOXgzYjBHTExpZz09

**mike.ferris** 15:06
<@!403199329520713728> <@!755612893046636585> <@!690224518383534174> <@!556982778684637185> if you can make it^, no worries if not

**ogenev** 15:08
joining

**mike.ferris** 15:41
oh no, one sec

**mike.ferris** 15:42
https://zoom.us/j/98902639287?pwd=MVRTWWFseGFLaFM5QkdOdDhZWFlBUT09

**newweiv** 15:56
apologies, i couldn't make it today, but i'll be at the portal network meeting tmrw


### 2021-07-27

**pipermerriam** 14:55
Implementers call in 5 minutes: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**jacobkaufmann** 16:15
<@!425615769280315392> <@!689161464829050960> and any others from Trin, do we want to establish a time to discuss binary organization?

**samwilsn** 16:15
Sure!

**samwilsn** 16:16
I'm in UTC-4

**samwilsn** 16:16
(EDT)

**jacobkaufmann** 16:17
UTC-6 (MDT), and my schedule can accommodate pretty much any time in the next few hours

**mike.ferris** 16:20
I'm open for the next few hours as well

**samwilsn** 16:20
Today and tomorrow don't work for me, but I'd consider myself optional.

**jason.carver** 16:38
Yeah, unfortunately this is blocking too many to wait, I think

**samwilsn** 16:38
I'll try to attend whatever time you do it at

**jason.carver** 16:39
How about at the next hour, 10 pacific?

**ogenev** 16:39
I'm UTC +3 but I will try to attend too

**samwilsn** 16:39
So ~20 minutes?

**jason.carver** 16:39
Yeah

**jason.carver** 16:57
https://us02web.zoom.us/j/84636904226?pwd=eldZQVp2TU0zUlBmZk9wczQ1TGVldz09
<@!694014391288332358> <@!690224518383534174> <@!689161464829050960>

**jason.carver** 16:57
(re: trin architecture, for whoever else wants to join)

**samwilsn** 17:33
```
#[tokio::main]
async fn main() {
    let state = tokio::spawn(trin_state::main);
    let history = tokio::spawn(trin_history::main);
    i_forget_the_syntax_for_a_select(state, history).await.unwrap().unwrap();
}
```

Is kinda what I was thinking for a first pass at the new `trin` crate.

**jason.carver** 17:35
maybe `trin_blocks`? I think we might regret name collisions with "history" later

**jason.carver** 17:35
anyway, make a call, and we can discuss on the PR 🙂

**mike.ferris** 17:36
<@!694014391288332358> I'm ready to pair on that whenever, you have a time in mind?

**jacobkaufmann** 17:38
Ready now, lemme ping you

**samwilsn** 17:40
Just because I like making names:

 - `trin-chronicle`
 - `trin-chain`
 - `trin-archive`
 - `trin-annals`
 - `trin-saga`
 - `trin-train`

**mike.ferris** 17:41
is archive not also a name collision?

**samwilsn** 17:41
With archive nodes?

**mike.ferris** 17:41
yea that's what i was thinking. what's history collide with?

**mike.ferris** 17:42
oh

**mike.ferris** 17:42
i didnt read far enough to realize this was a joke

**samwilsn** 17:42
Me? I wasn't actually joking 😛

**samwilsn** 17:43
I just like silly names

**jason.carver** 17:43
Haha, no, not joking actually! I just appreciated the brainstorm. Also, I think it's totally okay to be silly with naming, as long as it's also clear.

**samwilsn** 17:44
The holy grail of names is a funny pun that's also actually meaningful.

**jason.carver** 17:45
I think trin-saga is fun. But yeah, maybe let's move this to a PR or issue. Everyone in <#796057759858425866> doesn't need our full deliberation 🙂

**mike.ferris** 17:46
gotcha, i thought you were renaming the 6 networks that piper posted about a few weeks ago and i got gradually more and more confused as i went down your list haha

**mike.ferris** 17:47
trin-train: the portal subnetwork for requesting the names of popular trains

**samwilsn** 17:47
What was the value of treating them as completely separate DHT networks again? I think I missed that discussion.

**mike.ferris** 17:48
being able to opt-in to only certain ones, and not care about others

**mike.ferris** 17:49
Here's the benefits copy and pasted from Piper's original message about it: https://discord.com/channels/595666850260713488/796057759858425866/864927936610959440
"- the ability to only use the parts you care about....  stateless clients that only care about validating blocks could only be part of new block gossip.....  miners could choose to only participate in tx gossip.... 
- keep differently shaped data stored separately..... 1 billion transactions vs 12 million block bodies... canonical transaction index data is way less important that chain history data so we probably don't want to apply the same eviction rules to them...."

**samwilsn** 17:50
Ah! Thanks.

**samwilsn** 17:52
Seems like we could cram all the key-value stores into one DHT, and just disambiguate when requesting the value. Or am I wrong in assuming that "most" participants in one portal network will participate in all portal networks?

**acolytec3** 18:12
<@364458974906548225> have you already linked to those docs you shared in the call earlier? I wanted to look over them later but wasn't sure which link to look at

**mike.ferris** 18:39
<@!403636673914863626> https://notes.ethereum.org/h58LZcqqRRuarxx4etOnGQ


### 2021-07-28

**acolytec3** 00:02
Is anyone here familiar with this work?  https://github.com/zmitton/eth-proof

**acolytec3** 00:03
I'm not sure if it intersects with our work or not or if it's even valid.  I ran across it when working on an unrelated issue for ethereumjs but it's got me wondering if this has any application for our work (assuming it's even valid, which I can't 100% ascertain yet)


### 2021-07-29

**pipermerriam** 15:46
<@!694014391288332358> lets meet in 2 hours 15 minutes at noon "mountain" time to discuss the STORE message concept within the various portal networks

**jacobkaufmann** 15:55
Sounds good

**pipermerriam** 17:59
<@!694014391288332358> and anyone else who wants to join: https://us02web.zoom.us/j/89908007975?pwd=UG55V0FUd3M4cGZMMzZKTGpvb094QT09

**mike.ferris** 18:17
<@!364458974906548225> joining now


### 2021-08-02

**mike.ferris** 15:03
CDAP Weekly Sync: https://zoom.us/j/98041545373?pwd=dUVqeEJtd05EZzNHV3dxMzA1bG9nUT09

**mike.ferris** 15:45
<@!690224518383534174> one day i'll get a paid zoom account...until then let's finish the convo here.

**mike.ferris** 15:46
or on the PR would be probably be better


### 2021-08-03

**nick.ghita** 14:55
Hey guys, bit of a scheduling snafu on my end, so I won't be able to make the sync. Short update from me, I'm back from time off and jumped back into merkle trie implementation in trin - hope to have a pr up asap

**pipermerriam** 14:59
Implementers call happening now: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**acolytec3** 23:08
Since I think I heard <@!783601578779082753> mention it in the call this morning, a general question for trin/fluffy devs, are either of you looking to support other transport mechanisms than straight UDP?  I'm exploring how to add websocket support to the JS discv5 library so we could conceptually run Ultralight in the browser so was curious if any other clients would be able to support connections.  I could always set up a relay node that sends browser based node requests out to the broader network but it adds a central point of failure back in that we are hoping to avoid


### 2021-08-04

**mike.ferris** 14:00
Piper has mentioned using WebRTC

**acolytec3** 14:00
That's definitely a possibility, but WebRTC seems to be way harder to implement (at least in my experience)

**acolytec3** 14:01
it's honestly a better choice since browsers only allow websocket clients and not servers so I would need for trin/fluffy/nodejs-Ultralight to run a websocket server for it to work

**acolytec3** 14:02
but, i'm starting with that to see if it's even a possibility.  I'm working on building out a primitive websocket transport module for the JS/TS discv5 library and will see if I can get it up and running and get ultralight to at least do the discv5 handshake from the browser over a websocket

**pipermerriam** 18:50
I believe one difficulty here is going to be the dichotomy between long-lived-connections and datagram/connectionless. My understanding of websockers and webrtc is that both are long lived connections and it may be awkward to map the discv5 protocol onto that since it wasn't designed for that purpose/context

**pipermerriam** 18:52
(I know very little about webrtc)

**acolytec3** 18:54
It's pretty similar as far as I can tell and implemented naively, I think you're exactly right that it's not a right fit.  What I'm contemplating is where the non browser nodes run a web socket server as one of their multiaddrs and then browser based clients would temporarily open sockets each time they want to send data.  It's not ideal but I don't see any other way around it.  It's also limiting because browser clients would only be able to connect to non-browser clients

**pipermerriam** 18:54
None of that is intended to discourage. I'm really curious to see what you find in this experiment

**acolytec3** 18:54
It's a pretty sub-optimal place to land but I think it's the only way that browser-based clients could interact with the portal network

**acolytec3** 18:54
think of it as kind of an ultra-ultralight client 🙂

**pipermerriam** 18:56
Webrtc allows for a broader range of options since it shows for browsers to cross connect to each other without middleman? But still suffers from needing to open/maintain new connections for every interaction?

**acolytec3** 18:56
because if you think about it, browser based clients wouldn't be able to really store any data/state/history.  They'd be purely consumers of the network, so I dunno if we even want to do that, now that I think more about it

**pipermerriam** 18:56
What about localstorage?

**acolytec3** 18:56
WebRTC is about long-lived connections and generally needs a signaling server in the middle to connect up individual browser clients

**acolytec3** 18:57
but once they're connected, they are p2p

**acolytec3** 18:57
it might work, it's kind of how libp2p has things today

**pipermerriam** 18:57
Right, they may need help getting connected but it can be done with that assistance

**acolytec3** 18:58
yeah, i think the difference is WebRTC is still about long-lived connections (as far as I know).  You can't open/close them willy-nilly

**acolytec3** 18:58
unless I've misunderstood the tech

**acolytec3** 18:59
I dunno, I'm just experimenting at this point but if it's not desirable to have a truly client only browser based node, then I won't chase it.  To your point, it's all dependent on long-lived connections in the browser so kind of antithetical to the whole proposed architecture

**acolytec3** 19:00
and browser based nodes are going to be pretty ephemeral even by portal network standards so not useful participants in the overall sharing of data.  To your point, you could store stuff in localstorage but the node would have to have an open socket, either websocket or webRTC channel with another node to ever get requests


### 2021-08-09

**mike.ferris** 15:01
CDAP Portal Network Sync: https://zoom.us/j/99415908225?pwd=eXpvYVUrRlVRMTEvWXA1WG53ckZhUT09

**lightclient** 15:47
scam https://ethresear.ch/t/add-a-minimum-burn-per-block-no-more-0-tx-blocks/10266

**lightclient** 15:48
(jk, not really a scam just not fully thought through)

**mike.ferris** 15:54
haha i was expecting "idea: send 1 eth and i'll send you back 10"

**jacobkaufmann** 23:16
Question on the discv5/overlay routing tables that I could not conclusively figure out. If a node is in the overlay routing table, will it necessarily be in the underlying discv5 routing table?

For context, we will need to build and manage a separate routing table for each overlay network a portal node participates in. I'm not sure if there needs to be some sync mechanism so that particular events (e.g. evictions) that occur on the discv5 routing table "bubble up" automatically to the routing table(s) of the overlay network(s)? Otherwise, we may have to "rediscover" those events at the overlay level. However, if a node, or even most nodes, that are in the overlay table are unlikely to be in the discv5 table, then such a mechanism adds complexity without much benefit

**jason.carver** 23:20
It's totally plausible that a node gets evicted from the underlying while still in the overlay (which is a key reason we track them separately). So, 👍 for not worrying about propagating events across tables.

**jacobkaufmann** 23:20
Thanks!

**pipermerriam** 23:23
I started this document today.  It's a WIP but the intent was to write down in a very granular manner all of the "units" of functionality that go into a full state network portal client.

https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g#A---Base-Protocol

This document is not going to be inline with the current spec but my plan is to work on updating the spec alongside this document.  If the implementation teams find this useful, it might be a good way to track relative progress on the individual implementations.

**pipermerriam** 23:24
My intention is also to add dependency links between different items to form a sort of DAG of the different units of functionality

**nick.ghita** 23:24
<@!364458974906548225> seems like permission to access is forbidden

**pipermerriam** 23:25
I'm trying to keep it agnostic of specific implementation details, but there is definitely going to be some level of architecture-opinionatedness with respect to how different things are implemented.

**pipermerriam** 23:25
I literally do this every time I share a new document on hackmd... it's now public


### 2021-08-10

**konrads1315** 07:27
I just would like to confirm something, does the `diff` in https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g#D1---Distance-Function function body means `node_id - content_id` ?

**mike.ferris** 14:51
I get the impression that diff is supposed to be delta (or the other way around). I'm not 100% though

**ogenev** 14:55
Hello, I will join the call today but I will be on mute, I have a sore throat and don’t feel well. On my side, I was working on PRs for extracting a core package for trin and bootstrapping the chain history crate. PR is also pushed for fixing a small bug which prevented trin to ping the bootstrap node. Next, I will work on implementing ACCEPT, OFFER and STORE messages for trin-history and then probably join <@!755612893046636585> on exploring the testing framework.

**pipermerriam** 14:58
Gonna be a few minutes late. Still dropping off kids at camp.

**pipermerriam** 14:59
Can we push this mornings sync meeting back 10 minutes?

**pipermerriam** 14:59
Alternatively, you guys can start without me

**acolytec3** 15:00
I'm good to start late

**cheechyuan.eth** 15:00
wont be joining today. was tied up to other stuffs in the past week

**acolytec3** 15:11
https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09  implementers call link for today

**pipermerriam** 15:45
The simplest idea for a starting point from my perspective seems to be having each client be able to run a bootnode that support PING/PONG/FIND/FOUND to allow establishing the DHT.

**pipermerriam** 15:45
This allows us to establish a public test network of long lived nodes

**newweiv** 15:56
sorry i couldn't make it today. i've been working on implementing advertise & requestProofs for Trin client, and also I've begun exploring the creation of a testing framework and will probably join forces with ognyan in the near future

**newweiv** 16:01
how would we accomplish this so that the nodes be long lived? i am working on writing a script that starts a trin client, greps the logs for the enr of the node, and then takes that enr to use it as a bootnode enr when starting a second client. then that pair of nodes can pass network msgs between each other, but i'm confused on how to make the bootnodes long lived?

**pipermerriam** 16:48
It should be possible to write the client in such a way that the bootnodes somewhat ignore the *extra* protocol messages, so the bootnodes in theory can be long lived and semi stable.  The other nodes in the network can come-and-go, but it would allow us to test in a public testnetwork

**pipermerriam** 18:45
<@!694014391288332358> just realized that OFFER/ACCEPT/STORE doesn't fit cleanly into the discv5 request/response paradigm.  I think this is ok, but probably worth pointing out because this would be yet another place where we would be going against the *base* protocol's un-enforceable rule that all requests have a corresponding response messages.

**pipermerriam** 18:46
I think the right way forward is to submit a patch to the base protocol definition to loosen this from a MUST to a SHOULD with some context.

**jacobkaufmann** 19:03
That’s a good callout. Off the top of my head I guess the alternative is to use some form of ack message (eg STORED)?

**pipermerriam** 19:05
The ACK simply to comply with the request/response seems un-necessary so I'd say the default course of action would be to simply have STORE exist without a response message and to acknowledge the diversion from the stated rules of the base protocol in the spec.

**pipermerriam** 19:06
The uTP messages are likely to do the same thing (all TALKREQ, no TALKRESP) so unless we're going to comply across the board, I don't think we need to start inserting response message types where they aren't strictly needed.

**jacobkaufmann** 19:14
That makes sense. Just wanted to make sure it was considered and better understand the reasoning. I’ll make sure I acknowledge this in the history spec this before raising the PR

**pipermerriam** 19:48
Ok, I've completed a simple first pass on my document: https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g?view

I attempt to outline all the functionality needed by a client on a decently granular level.  I'd be curious to get some 👀 from any of the implementation teams on 1) whether you think this resource will be useful to you and 2) whether there's anything outlined there that you have questions about and 3) whether there is anything that you see that I missed.

**pipermerriam** 19:49
this is state network specific but <@!694014391288332358> if you want to look over my sections that cover the OFFER/ACCEPT/STORE it is relatively simple to map those onto the chain history network instead.

**nick.ghita** 20:06
re: <@783601578779082753> question earlier in this channel - <@!364458974906548225> in the `return` statements for the new distance function, is `diff == delta`?

**pipermerriam** 23:00
<@!439193900096290816> <@!783601578779082753> yes, that was a typo.  I've updated the document to reflect that.

**pipermerriam** 23:06
Also added the stackoverflow answer that I pulled the structure/logic of that function from and a few example test cases.


### 2021-08-11

**konrads1315** 09:34
Hey everyone I have few questions about new distance function in state network,
maybe someone already grokked those already  🙂 
1. The doc states, that we will be able to retrive leaf data with O(1) complexity,
I wonder how is it possible i.e we won't have full view of the network, so if leaf
is on node which is not in our routing table, then we will need to localize node which holds this leaf in the network, which has higher complexity. Or maybe it is just a shortcut for saying
that "if we have node which holds data in routing table then lookup is O(1), otherwise we it is 
lookup complexity + O(1)"
2. the doc states also that this new function will be `determining proximity between a node and content`
so should proximity between nodes be still defined as xor ? (my guess is not, as whole routing table will be organised by this new distance function but I am not sure there)
3. what is the lookup complexity for this new function ? As I understand for xor it is
O(log(n)), because with each lookup step it reduces number of possible 
nodes by 2 (nodes are organised in binary tree structure), but when I think about this new
function I somehow do not see it. My guess the worst case is O(n/2), when node_id and content_id
are on the opposite parts of the key space, but this maybe just me missing something.

**konrads1315** 09:43
Also one question about https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g?view#B---Sub-Protocol-Messages, should `ping/pong/find_node/nodes/find_content/content` messages be defined as in https://notes.ethereum.org/tPzmxQD_S3S3uvtpUSA0-g (with subprotococol ids) or like in current chain history and state networks specs (without subprotocol id) ?

**konrads1315** 13:18
one another, more organisational question, I remember at some point, there was someone from cdap program working on uTP implementation for fluffy  ? Is this still the case ?

**pipermerriam** 15:33
For question 1 about O(1) complexity: the document ignores the network traversal.  Previous model was O(log(log(N)) network traversals **and** data retrievals.  This new model is 1 network traversal + 1 data retrieval for each piece of state.

For question 2 about where the new distance function should be applied.  Yes, it needs to be applied to both `distance(node_id_a, node_id_b)` and `distance(node_id, content_id)`

For questions 3: it should still be O(log2(N)) aka, a binary search.  The main difference between these two distance functions is that xor guarantees that there is exactly one node that is *closest* to a piece of content.  The new distance function can actually have two nodes have the same distance.  This property isn't important to our network design so losing it doesn't effect us.

**pipermerriam** 15:34
I'll get sub-protocol id's added.  This would be in conjunction with getting the main spec updated to contain OFFER/ACCEPT/STORE.

**pipermerriam** 15:36
<@!240180844130598912>... was that Austin who was going to be looking into doing this?

**kolbyml** 15:43
He was but I don't think is going to end up actually doing it, but who knows

**kolbyml** 15:44
As far as I am aware he hasn't really started more then 10 lines, but that could have changed in the last week and I am unaware of it


### 2021-08-13

**pipermerriam** 16:28
I realized this week that there's an unsolved piece of functionality to be worked out for state network. Right now the proposed gossip mechanism will ensure that proofs for new and updated state will be distributed to the appropriate nodes at each block. What is missing is a mechanism to allow nodes storing untouched state to update their proofs to be valid against the new state root.

**pipermerriam** 16:36
going to open an issue in the stateless specs repo

**pipermerriam** 17:08
issue opened here: https://github.com/ethereum/stateless-ethereum-specs/issues/69

**pipermerriam** 17:22
<@!472419717970133002> taking a look at your preliminary spec here: https://hackmd.io/JDr8ffpqRQqZcSIoHvxM0Q

It looks like your plans for the Epoch tries are slightly different than I've been modeling in my head.  Here's my understanding of what you are proposing:

Specifically, you propose a "rolling" window of blocks for the epoch trie.  Supposing an epoch size of 4, my understanding is that the progression would look like this:

- block 0:
  - master: [root([0,])]
  - epoch: [0,]
- block 1:
  - master: [root([0, 1])]
  - epoch: [0, 1]
- block 2:
  - master: [root([0, 1, 2])]
  - epoch: [0, 1, 2]
- block 3:
  - master: [root([0, 1, 2, 3])]
  - epoch: [0, 1, 2, 3]
- block 4:
  - master: [root([0, 1, 2, 3]), root([1, 2, 3, 4])]
  - epoch: [1, 2, 3, 4]

Is this accurate?  If so, I believe it introduces a level of overhead that we may wish to avoid.  Specifically, the epoch accumulator will be constantly shifting the leftmost value out of the list and appending a new value to the end.  This will require the SSZ merkle trie to be completely rebuilt at each block.  If we assume epoch sizes of 2048, then at each block, a node will have to perform 2047 hashes to recompute the merkle root once the accumulator is full.

The alternate model is to not use a rolling window:

- block 0:
  - master: [root([0,])]
  - epoch: [0,]
- block 1:
  - master: [root([0, 1])]
  - epoch: [0, 1]
- block 2:
  - master: [root([0, 1, 2])]
  - epoch: [0, 1, 2]
- block 3:
  - master: [root([0, 1, 2, 3])]
  - epoch: [0, 1, 2, 3]
- block 4:
  - master: [root([0, 1, 2, 3]), root([4,])]
  - epoch: [4,]

Under this model, the node only has to perform `log2(N)` hashes to recompute the merkle root of the accumulator at each block, which for an epoch size of 2048 is just 11 hashes.

**pipermerriam** 17:25
On the surface, eliminating the rolling window might look like it makes re-orgs harder, but I think in practice there's not really much added difficulty, since it's just a matter of keeping around the accumulator from the previous epoch until the "finality" window has passed (with finality meaning whatever number the client chooses as the maximum supported re-org size)

**mike.ferris** 19:03
did you type out those Ascii tries or do you have a tool that does that for you?

**pipermerriam** 19:50
Manually drew them with some vim-fu

**pipermerriam** 19:52
I really would love a simple tool for modeling simple merkle proof diagrams but just manually modifying one of those ascii diagrams is pretty low effort

**lightclient** 19:57
^ this would be really awesome

**pipermerriam** 20:40
ASCII representation of hexary trie seems clumsy....  hard to fit so much into the space and still have it have any visually meaning

```
    0:  R
        |
    1:  0 1 2 3 4 5 6 7 8 9 a b c d e f
        | | | | | | | | | | | | | | | |
        | | | | | | | | | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | | | | | | | | | |
        | | | | | | | | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | | | | | | | | |
        | | | | | | | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | | | | | | | |
        | | | | | | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | | | | | | |
        | | | | | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | | | | | |
        | | | | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | | | | |
        | | | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | | | |
        | | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | | |
        | | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | | |
        | | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | | |
        | | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | | |
        | | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | | |
        | | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | | |
        | | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        | |
        | +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
        |
        +--- 0 1 2 3 4 5 6 7 8 9 0 a b c d e f
```


### 2021-08-14

**newweiv** 16:38
<@!690224518383534174> regarding the portal net testing framework, is there a script that can automatically boot up 2 trin nodes and connect them to each other, instead of manually grabbing the enr from the logs?

**newweiv** 16:38
i was thinking about creating one, if we deem that necessary

**kolbyml** 18:23
<@!364458974906548225> so just a quick question.

Would you want me to expose a byte stream or handle the data internally and return the chucked payload concatenated on connection close.

If I was to expose a byte stream for some things we might want to start it off with a byte for length of the total payload and a checksum.

I mean handling it all internally would probably be best because the other code has no concept of connections really.

**kolbyml** 18:23
Also currently from most specs I read it seems like one "connection" per payload.

**kolbyml** 18:24
Anyways I implemented a short implementation of LEDBAT and I finished extension support.

**kolbyml** 18:25
Currently I just need to think of a way to handle timeouts if we are going to and how it will interact with the rest of the client. Then I will start to test it.

**pipermerriam** 18:25
I'm not sure how well this fits into the rust context but I'm pretty sure something that looks like a socket where you can read bytes from the stream as they arrive is the desired interface

**pipermerriam** 18:26
I forget, are utp streams unidirectional or bidirectional?

**pipermerriam** 18:28
I think we want to avoid having the utp code know anything about payloads and for it to only focus on exposing readable, writable, and closeable streams of bytes

**kolbyml** 18:28
I would think bidirectional, but don't quote me.

**kolbyml** 18:33
Ok I will work/think/look into that and I will assume you guys will look into handling those bytes then.


### 2021-08-15

**kolbyml** 00:41
<https://hackmd.io/ctTNH9xsSu2ci9DeGidUsQ>

**kolbyml** 00:42
Anyways referencing Jacobs spec he wrote, I just want to put out a few things and apparently an open dialog is good so yeah.

**kolbyml** 00:43
Damn it isn't a issue with his spec he copied Piper interesting

**kolbyml** 00:43
[attachment: unknown.png]

**kolbyml** 00:45
<@!364458974906548225> <@!694014391288332358> You guys both have this as 4 bytes and the connection-id would actually be 2 bytes. Is there any specific reason for this?

**pipermerriam** 02:59
<@240180844130598912> I can't speak for <@694014391288332358> but my guess is that it's just a typo.

**kolbyml** 04:29
Ok.

**kolbyml** 05:34
<@!364458974906548225> can I add the Senders ENR in the payload in the SYN Packet? (That is the first packet in the connection handshake) I mean that would probably be the easiest way to give the other Node our ENR to send Talk Requests back.

Another option solution would be to keep a vector of ENR's for connections or something <https://github.com/sigp/discv5/pull/78#issuecomment-886052341> Which was a issue brought up here, because we can't guarantee we have a nodes ENR in the routing table. 

The first solution would definitely be easiest with how things are currently setup, but maybe something along option 2 would be better cause apparently store will only use talk requests too, so it will need option 2?

Also should I ask you on topics like this, or should I just do something/change something and ask for forgiveness later or however the saying goes?

**kolbyml** 06:13
Or I guess I can do option 1 just to get something out the door and work on 2 later I guess that could be a good option

**cheechyuan.eth** 11:22
thanks <@364458974906548225> will edit my draft spec

**ogenev** 13:23
I will start thinking about the testing framework this week. As Jason  proposed, it will be good if we do the first tests manually and then automate them. By the way,, are you currently working on this issue: https://github.com/carver/trin/issues/64 or you want me to assign it to myself?

**newweiv** 13:36
sounds good. i'm planning to take a look at geth and see how they run some of their tests. i haven't had a chance to read into depth those docs yet since i've been focusing on testing but i plan to take a look in these next couple of days

**nick.ghita** 16:28
<@755612893046636585> fyi just in case it is useful - you can fetch a trin node’s enr over the “discv5_nodeInfo” jsonrpc endpoint rather than scraping logs

**pipermerriam** 17:11
Base protocol should already be capable to keeping enr updated on both sides. The handshake to establish the encrypted channel ensures that one side gets an updated ENR and that the other side knows whether they need to request an updated record as informed by knowing sequence numbers.

**pipermerriam** 18:26
So by the time that the utp protocol messages start flowing there's an assurance that at least one side has a fully updated ENR and that the other can pull an updated ENR if they do choose

**kolbyml** 20:01
K I will just assume kbucket has it then


### 2021-08-16

**__lithp__** 05:49
the erigon team has a tool somewhere in their repo which exports graphviz diagrams, could be a good starting place: https://github.com/ledgerwatch/erigon/blob/devel/cmd/pics/pics.go

**konrads1315** 06:24
Thanks for answers! I have a little follow up:
1. If there can be now two nodes with the same distance to the piece of content, doesn't that mean that lookup may not converge to precise set of closest nodes ? (checkout this so answer about swapping distance function in kademlia: https://stackoverflow.com/questions/40217741/changing-kademlia-metric-unidirectional-property-importance)
2. What is main rationale for swapping distance function ? I mean `xor` is pretty nice metric for the data we are going to store in state network. Leafs in state trie which have longer common prefix lies closer to each other in trie structure, and are closer to each other according to `xor` metric. Which means we could define radius as a function of common prefix and leave `xor` as distance function.

**konrads1315** 10:18
One more thing I am not sure in new state network scheme is key structure. 
Currently in all specs and networks we in `FindContent` message, we are sending `content-key`
and the receivier is supposed to derive `content-id` from it to decide if he have the content or not.
https://notes.ethereum.org/h58LZcqqRRuarxx4etOnGQ#Account-Trie defines `content-key` for state leafs as  `keccak(address)` and `content-id` as equal to `content-key`.
https://notes.ethereum.org/h58LZcqqRRuarxx4etOnGQ#Contract-Storage-Tries defines `content-key` forstorage leafs as `keccac(slot)` but `content-id` as `get_content_id` function.
The one thing I am not sure of, is that there is no way for the receiver to discern
if he received storage or state key, as both as just keccak hashes, so there is no way
to compute `content-id`
The way I see it:
1. We either define `FindContent` in state network as having `content-id` instead of
`content-key`, so the burden of deriving `content-id` is on the sender
2. Or have `content-key` for state leaf as it defined, and for storage leafs as
`kaccak(slot) || slot.toBytesBigEndian` (where `||` is byte concatenation). So if
key is larger than 32 bytes then it is obvious it is request for storage data.

**newweiv** 13:50
is portal cdap group planning to have a meeting today at 11am ET?

**mike.ferris** 15:00
Yes

**mike.ferris** 15:00
CDAP Sync: https://zoom.us/j/93222307608?pwd=UW9aUEJkSjUzeWtYdGYvTndPMlQ4dz09

**jacobkaufmann** 15:39
Is there an implementer's call tomorrow? IIRC <@!364458974906548225> is doing a retreat with his team so there will not be a call this week

**newweiv** 17:12
so i was having trouble understanding the purpose of offer/accept/store when we already have findcontent/foundcontent. but my understanding of it now is that if some node requests content with `findcontent` and successfully retrieves that content from some other node, it "gives back" to the network by then sending an `Offer` message to the closest node that did not return a content during the previous lookup, but is interested in the content. and in this way the original requesting node is getting and giving back, like tit-for-tat in bittorrent. is this why we are implementing these msgs?

**newweiv** 17:17
for the portal network, if part of the purpose if making lightclients and letting people make txns without having to proxy to infura, instead just doing it through their portal client, will they have to be online all the time? since i am assuming most people probably won't be online all the time with their wallets.

**jacobkaufmann** 18:58
The mechanism you are describing is a way to distribute content items close to nodes who don't have it. More fundamentally though, findcontent/foundcontent are messages that allow nodes to retrieve content from nodes who already possess it whereas offer/accept/store are messages that allow nodes to distribute content to other nodes in the network. The mechanics are similar to get/insert for a traditional hash table


### 2021-08-17

**pipermerriam** 14:54
For content keys, I would propose we use the scheme:

- state trie key: `content_key = Container(content_type: uint8, address: bytes20)` where `content_type` is some constant like `0x01`
- content storage key: `content_key = Container(content_type: uint8, address: bytes20, slot: uint256)` where `content_type` is some constant like `0x02`

Derivation of `content_id` from these would use the following two functions:

```python
def get_state_trie_content_id(address: bytes20) -> bytes32:
    return keccak(address)

U256_MODULO = 2**256

def get_content_storage_content_id(address: bytes20, slot: uint256) -> bytes32:
    base_content_id = int.from_bytes(keccak(slot), 'big')
    offset = int.from_bytes(keccak(address), 'big')
    content_id = ((base_content_id + offset) % U256_MODULO).to_bytes(32, 'big')
    return content_id
```

>Requests for content would also need to include the desired state root but I'm leaving that out of this example stuff for simplicity.

**pipermerriam** 14:58
I'm going to refer to my new proposed distance function as the "absolute" distance for simplicity.  I am reasonably confident there is no practical difference in using either xor or absolute distance.  The only difference is that in the extremely rare case that two nodes are exactly the same distance from a piece of content which should be roughly the same likelihood as a hash collision (1/2**256) that there is some trivial/minor ambiguity about which node would be ultimately responsible for storing the content... but in reality both nodes would store it.

**mike.ferris** 15:00
Is there a call today?

**acolytec3** 15:05
evidently not.  I logged in and nobody was on

**pipermerriam** 15:08
we are having my team on-site so me,jason,nick,brian are all out

**mike.ferris** 15:34
This is a good question that I'm curious about as well. I've been envisioning ultimately running a portal network client integrated locally with an iOS/Android wallet app. I don't know about Android, but I'm pretty sure that on iOS you can't be handling network traffic once your app is in the background (you can do some hacky APNS stuff, but that's all centrally coordinated). So our app could only be functioning as a portal network node for the time that the wallet app is actually open, which probably won't be much.

**mike.ferris** 15:35
Anybody have thoughts on that?

**pipermerriam** 15:38
I believe that the "mobile" use case is going to be one that evolves and may take some additional figuring out.

**pipermerriam** 15:39
the mobile clients may be more "leechy" than others... which may the the fuel for figuring out things like throttle controls

**acolytec3** 16:03
Yep, this is the same basic issue for browser clients (if/when I finally get it working)


### 2021-08-18

**newweiv** 18:28
thanks, that makes sense. so findcontent/foundcontent are analogous to GET operation and o/a/s are analogous to INSERT. i see that in the spec, there are 2 places where offer/accept/store are used: finding content, and storing content. the storing content makes sense, since that's essentially what o/a/s seek to do, but why have an o/a/s chain be initiated after finding content? im guessing that it helps to make the network more self-reliable in a way

**jacobkaufmann** 22:09
It's a mechanism to distribute content to nodes "close" to the content that do not possess it so that they can also serve that content. Otherwise, subsequent requests might all go to the same node who responded with the content in the first request


### 2021-08-20

**pipermerriam** 15:02
We've had a really good week of on-site in-person discussions.  Most everything has been centered on state network, though we did walk through designs for the other networks.  Next steps are going to be getting everything we figured out written down clearly and then walking through it with those of you that are interested.

**pipermerriam** 15:05
There's really only two major highlights, 1) we both figured out that the O(1) storage layout for state results in an inability to get exclusion proofs for most contract storage.  The solution we've figured out is to actually model the network in both ways, allowing data to be retrieved either as O(1) direct access to leaf data, or to use GetNodeData style trie walking as a fallback for exclusion proofs.  2) adding support back into the network for GetNodeData style retrieval is going to be part of the new gossip procedure that we've got worked out.

**thiago_crowdtainer** 19:14
i am a little worried about this: by leaving mobile/browser as a an after-thought, portal network risks putting itself in a spot where it is neither a super light client (think smartphone mobile apps) and also doesn't act as "the replacement for infura", since it falls more into the buckets of "full nodes", albeit with a sort of distributed database. Meaning, if portal network nodes need to be online most of the time and have low churn, I might as well put it into a computer with 100GB or more of storage and a 24//7 good internet connection. In which case it is mostly back to the current situation except eth clients are now more inclusive because the "hardware barrier" is lower (thus helping decentralization) for eth clients. Of course this also helps on the long-term sustainability front which is greatly alleviated; But, this big issue remains on what to do with clients that need to quickly (within a few  seconds) know what the tip of the chain is, read data and send transactions with those tricky rpc calls, but is otherwise most of the time offline and can't contribute resources at all to the network. The current hope seems to be that there will be so many portal network nodes (since it is cheaper to run an eth client with portal network for its database then otherwise), that enough such  nodes would be willing to altruistically serve mobile and browser users.

**thiago_crowdtainer** 19:20
This could also work but seems to have the same risks as with what we’ve seen with the old server/client model in geth where full nodes simply don't want to serve these "leechy" users

**thiago_crowdtainer** 19:21
I'm not saying the current portal network design isn't good, but just something I wish people would think more about

**thiago_crowdtainer** 19:25
however, if stateless paradigm gives enough "cryptographic confidence" for light clients to be safe interacting with all their needed apis (including the hard to achieve rpc calls), then it might not be a huge problem to have the "infura model"; My knowledge is not good enough to tell whether this statement is true or not though, maybe someone can correct me.

**thiago_crowdtainer** 19:26
looking forward to the write-ups!


### 2021-08-22

**pipermerriam** 02:41
There's a work in progress pull request in the stateless specs repository

**pipermerriam** 16:13
High level overview.  We settled on a model where the network is storing all of the data in two formats.

1. Trie data that supports `GetNodeData` style trie traversal.
2. Contiguous proof data that supports the O(1) access pattern to get directly at the leaf data.

This duplication increases the total amount of data stored in the network which is an intentional trade-off to ensure that we can retain the O(1) access pattern.  The `GetNodeData` style data is what allows for exclusion proofs to be generated (which otherwise cannot be done in most cases with the O(1) proof data).  Similarly, the `GetNodeData` style data is what allows nodes to update their contiguous proof data.


### 2021-08-23

**mike.ferris** 15:01
posting cdap sync zoom in a few minutes, running a few behind today.

**mike.ferris** 15:04
CDAP Sync: https://zoom.us/j/94013779727?pwd=d0RRWjFnQnlZZDc1bXJiRVhXQTlMUT09

**pipermerriam** 20:43
I'm going to plan on doing a longer form walk through of the state network stuff that was worked through in our on-site last week in the implementer's call tomorrow with the hope to accelerate getting everyone else caught up on the latest plans.


### 2021-08-24

**pipermerriam** 14:54
implementers call in 5: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**acolytec3** 15:04
Sorry all, can't make it today.

**pipermerriam** 15:09
<@!472419717970133002> did you ever see this: https://github.com/pipermerriam/ddht/blob/0d943f564d6102aabf7d5fd499251b002c7401ee/ddht/tools/exfiltration.py

**cheechyuan.eth** 15:10
no i hv not. thanks for that

**konrads1315** 15:15
about testing, I have recently read a nice write up about optimisation of of dht in ipfs - https://blog.ipfs.io/2020-07-20-dht-deep-dive/, and the have written their own framework for testing and simulating dht and p2p systems https://github.com/testground/testground, maybe there would be something interesting there.

**thiago_crowdtainer** 16:02
Are these calls recorded / public ?

**pipermerriam** 16:03
no recordings, wish I'd recorded the one today because it'd probably be useful... but I didn't

**pipermerriam** 16:03
Everything I talked through today will be written down extensively in the stateless specs repository

**ogenev** 16:10
thanks, I will look into it.


### 2021-08-25

**pipermerriam** 14:31
<@!439193900096290816> https://geth.ethereum.org/docs/rpc/ns-debug#debug_dumpblock

**pipermerriam** 14:32
That gets us an access list

**pipermerriam** 14:33
and `eth_getProof` seems to get us 99.99...% of the necessary proof data (likely missing the extension node case that Jason has identified)

**jason.carver** 19:13
> Retrieves the state that corresponds to the block number and returns a list of accounts (including storage and code).
Hm, that definition still isn't clear to me whether it's pre-state or post-state data. Still valuable to know about, either way!

**nick.ghita** 19:21
once my geth node fully syncs, i can test it out to see

**jason.carver** 19:25
Unfortunately, empty lookups happen quite a bit, and the cost of a naive approach can be meaningfully slow in a big contract. Typically, the data seeker doesn't *know* that the data is missing, so they've probably already asked many peers and received empty responses, before they even try looking it up using GND style approach.

I remember two optimizations for empty lookups that we've discussed: a protocol-level one, and a client-level one.
- at protocol, we could have a peer store 2-3 levels of the trie rooted at a given intermediate node. 2-3x fewer content requests is meaningful
- at client level, run both approaches in parellel when getting contract storage (ie~ run GetNodeData & direct-to-leaf in parallel), rather than wait for a bunch of empty responses to decide that the data must be missing.

**jason.carver** 19:43
FYI, I am asking the EF to do the access management steps necessary for me to move the `trin` repo (https://github.com/carver/trin) over. Obviously that will mean updating your github urls to .../ethereum/trin , and it should also mean that the Windows CI build starts passing again. Everything else should stay the same (including: who has merge access).
I'm not sure how long it will take, but I'm guessing... 2-10 days? IDK, bureaucracy has a huge stddev, and I don't have many data points.


### 2021-08-26

**pipermerriam** 01:38
I think we chase this stuff once we have a network that works, but yet, I think that optimizations to make exclusions proofs faster are going to be valuable

**pipermerriam** 16:19
Kolby, let me know when you wanna chat uTP, sounds like <@!755612893046636585> wants to join too

**pipermerriam** 16:21
<@!240180844130598912> ^ forgot to tag you

**kolbyml** 16:21
I am up whenever

**jason.carver** 16:22
Post a link?

**pipermerriam** 16:24
my zoom is misbehaving

**pipermerriam** 16:25
might work if someone else hosts...

**jason.carver** 16:26
https://us02web.zoom.us/j/89263567663?pwd=VmhKUmtMdmZSaW5WYkQ1emRpejgzUT09

**pipermerriam** 16:26
nope, might have to restart my machine...  just a moment

**pipermerriam** 17:05
meeting continuation: https://us02web.zoom.us/j/88255999262?pwd=b0VyQ2VNM3FLZ09ObWIrK0FYUEh5QT09

**jason.carver** 17:25
Initiating the `trin` repo transfer soon. It may be a little bit before it's available under the ethereum org repo

**kolbyml** 17:28
ty Piper for the time to clear this up with me :)

**kolbyml** 17:32
Cause that was kind of a blocker for me

**jason.carver** 18:09
Done. You can now update your remote url for trin with something like:
```
git remote set-url upstream git@github.com:ethereum/trin.git && git fetch upstream
```
Where `upstream` is whatever you called your remote that used to be at `carver/trin`. If you didn't fork the repo, then your remote is probably `origin`. FWIW, we usually favor forking to your own repo, so that the joint repo has a small, clean set of branches.

**pipermerriam** 20:54
Some of you likely have invites to the `github.com/ethereum` org that you'll need to accept for continued permissions on the trin repo


### 2021-08-27

**jacobkaufmann** 21:30
So I've been working on header validation for the history network in trin, and while initially I was just going to use Infura to validate some header by hash, I decided to look into validating the PoW seal. Turns out this is more complicated than I thought b/c ethash.

From what I understand a client needs (at minimum) the ethash cache. The ethash cache is a function of the seed and the sequence of preceding block headers. From the spec of LES, it seems that the client is not validating the PoW but instead ensuring that a block header's number/hash/difficulty matches what it receives from the server's canonical hash trie.

There is a JSON RPC `eth_getWork` that returns the PoW hash, the seed hash, and the difficulty target, so it appears to me that we would need to be able to know the seed for PoW validation and to serve the seed as a part of history

**jacobkaufmann** 21:33
To me it seems that this was overlooked in my own research and discussions for the history network spec, but maybe this is not an issue for some reason unknown to me?

**newweiv** 21:57
hmm. the way i understand the goal of the portal net is it lies between the 2 extremes of a full node vs. a light client which relies on infura. so it stores a moderate amount of data, and overall uses more resource than a super light client, but way less than a full node, allowing it function as wallet w/o relying on LES or infura node. with one goal of the portal net being to try to allow "wallet" like clients w/o relying on infura, i was trying to think of what devices do people currently use as wallets, usually a mobile app or browser extension like metamask, and those end up being leechy. the portalnet is supposed to be self scalable like bittorrent, so every node that joins contributes some of their resources. but i'm not sure, how long does a node need to be "online" in order to be useful? would me just logging onto metamask to send a txn which might take 1 minute contribute "enough" resources? i think <@!843971820994822184> was looking into running a daemon/service as part of the portal client app which would be interesting

**newweiv** 21:59
and ig the other main goal of the portal net is to allow stateless clients to have json-rpc api functionality. but this still raises question of why run a portal net client, unless you're really gungho on privacy and security. but i also suppose to have a fully functioning client that also serves api, you could run a stateless + portal client combo

**jason.carver** 22:07
Yeah, almost every different portal network relies on having a header oracle. I wouldn't get too hung up on PoW verification, since PoW will only be around for less than a year. I think it's fairly plausible that we end up offering a CLI switch to use either a beacon client or Infura, as a source of headers. So Infura pre-merge (without validation) isn't a terrible start, we'll get around to the preferred solution (running a beacon client) sometime after the merge.

**jacobkaufmann** 22:16
Wish I would've asked sooner on that one. And to confirm, a portal client would simultaneously run a beacon client, and beacon clients are able to verify pre-merge PoW blocks? My Eth2 knowledge is somewhat limited here, and it's unclear to me whether you're suggesting that the node running the portal client is also running the beacon client

**jason.carver** 22:23
> beacon clients are able to verify pre-merge PoW blocks
Well, they'll have to do something near the merge to understand PoW. I'm not filled in on the details (if they're even decided), but it's a transitory issue that only matters for less than a year. After the merge block gets finalized, then we can hardcode the header at that block and derive all the history from that without any PoW validation.

**jason.carver** 22:24
Yeah, I'm suggesting that users could decide to run a beacon node alongside the portal client to serve the header chain (which is the core of all the rest of the data: state, block bodies, etc). Or if they want to reduce the local load, they could just use Infura.

**jason.carver** 22:26
> Wish I would've asked sooner on that one. 
lol, story of every software dev's life. X)


### 2021-08-28

**potuz** 00:25
I know nothing of the portal network but the beacon client will not know how to verify execution blocks neither before nor after the merge

**potuz** 00:26
Unless you're counting the execution engine as part of the beacon node, but I suppose it's this very engine that you want to avoid

**potuz** 00:27
The beacon node will have some info though

**pipermerriam** 17:33
Verification of execution won't be in scope for portal supported use cases since state retrieval will be orders of magnitude too slow. I think it will definitely be an active area of research since things like  access lists and some amount of cooperative coordination may be capable of making timely retrieval viable.

I believe what carver was referring to is that post merge, portal clients will still need a "header oracle" to track the tip of the chain. The naive way to do that would embedding a beacon light client. I'm guessing there are a variety of ways we can accomplish this requirement

**potuz** 18:32
Ah thank you, that's right if you only need the header then certainly it can be done with a light beacon client.

**mike.ferris** 21:10
"How long does a node need to be online in order to be useful?" is a question I've been thinking/reasoning about as well. Also: how often can a node not respond to queries before it is a net drain on the network? I've been researching a few methods for running in the background on iOS, though I have yet to do some experiments to find out things relevant to the above questions, like what the usual max execution time of a background task in iOS (where we could be responding to requests), and how often you can run a background task before iOS says "woah you're getting carried away" and terminates you. Apple's documentation is vague in terms of these questions (it's just up to the OS at any given time to decide), but definitely promising for the case of when the phone is on a charger: https://developer.apple.com/documentation/backgroundtasks

**mike.ferris** 21:14
This doesn't consider the (in my opinion) larger issue of whether this peer-to-peer functionality will be allowed through Apple's App review process. From my past experience with this process, they might find issue with the censorless-ness of the network.

**kolbyml** 21:14
Apple has no way to test the p2p functionality

**kolbyml** 21:14
They test it more at face value

**mike.ferris** 21:15
yes, but that's relying on them to never find out what it's doing.

**mike.ferris** 21:15
I've submitted apps that got approved, and then I change one minor UI thing and submit an upgrade and all of a sudden I must have had a new reviewer because they grilled things that had already been in the app and it denied me.

**kolbyml** 21:16
I submitted Bitcoins p2p code and it was fine, which is just a basic TCP connection

**mike.ferris** 21:16
oh cool that's good to know

**mike.ferris** 21:16
what's the url to that app?

**kolbyml** 21:16
I would agree about the UI thing though

**mike.ferris** 21:17
My main point is: yes I agree we'll probably get in, but in that case is it because of their own ignorance that they will eventually correct? Or they're actually cool with it?

**kolbyml** 21:17
I don't remember if the app is open sourced yet

**mike.ferris** 21:17
i mean the link on the app store

**mike.ferris** 21:18
if it's up there

**kolbyml** 21:18
Oh it got removed later because the people didn't want to add moderation

**mike.ferris** 21:19
exactly my main worry

**kolbyml** 21:19
Fair fair

**mike.ferris** 21:20
More generally, it's just scary that in order to have most of the phones on earth able to support the portal net, we have to hope that we don't piss off 2 companies. Which makes me wonder whether it's unwise to try.

**kolbyml** 21:20
Google at least doesn't give a rip

**kolbyml** 21:21
I don't even think they review apps on android

**kolbyml** 21:22
Also at least on android you can easily side load

**pipermerriam** 21:31
I think a side-loadable android app that someone could simply run on an old android phone that is plugged into a charger is an interesting way for someone to contribute to the network using an outdated device...

**kolbyml** 21:32
Yeah I didn't think of it like that, sounds like a pretty good way to prevent some ewaste

**pipermerriam** 21:34
I believe that this will be in interesting metric to simply measure and observe in the live network.  Boot a new node, collect metrics, look at graphs that show things 1: like requests that the node could not satisfy vs requests that they could, 2: how fast the storage of the node fills up  and maybe most interestingly 3: inbound vs outbound units of content (content the node serves vs content the node consumes (probably both from gossip and direct requests).   

Once we can observe these trends, we can do some analysis on where the opportunities are for the node to more quickly become useful...

**thiago_crowdtainer** 21:53
they don't mention the exact time, because they don't want you to count on it; The idea in iOS is that when the app is sent to background (or screen is locked), they send your app a signal to clean-up as quick as possible (to avoid corrupt state), after a few seconds the OS halts it to save battery and there's nothing the app can do about it. Actual allowed background time won't go for more than 30 seconds from my experience.

**thiago_crowdtainer** 21:54
Now that I know more about portal-network design, we can forget about it running on mobile phones. Except for edge cases like the one piper mentioned, that somehow you want to leave some old phone running continuously like an old laptop; though not sure how long such setup would last.

**mike.ferris** 21:56
I'm pretty sure that the cleaning up background tasks is distinct from the entire BGTask framework in iOS 13: https://developer.apple.com/documentation/backgroundtasks

**thiago_crowdtainer** 21:56
oh yeah, that API you refer to is for something else: long-running downloads, or small update operations (like fetching the latest tweets)

**thiago_crowdtainer** 21:57
to the best of my knowledge, that also can't be used for portal because when it starts and stops executing is decided by the OS

**thiago_crowdtainer** 21:58
you may use that api to download some data from infura for instance, but not to run a serious portal client

**mike.ferris** 21:58
It can be used by portal despite start/stop being decided by the OS, if the answers to the questions that I listed above turn out to be favorable.

**thiago_crowdtainer** 21:59
which questions?

**mike.ferris** 22:00
1.) How long does a node need to be online at a given time in order to be useful? 
2.) how often can a node not respond to queries before it is a net drain on the network?

**mike.ferris** 22:00
both basically aiming to find thresholds for when a node is leeching vs contributing to the network

**mike.ferris** 22:01
Those are likely not the best fundamental metrics to be looking at, but that's the idea

**thiago_crowdtainer** 22:01
I highly doubt for the portal to function, random phones popping up while powered cable and the OS randomly deciding this background process can run, will be enough to sustain a useful portal client

**mike.ferris** 22:01
I will defer my doubt or lack of doubt until after we have the numbers

**thiago_crowdtainer** 22:01
all that said, portal network may be a stepping stone to develop let's call them "ultra light clients" that are actually meant for mobile devices

**thiago_crowdtainer** 22:02
sure. I'm just saying from my experience this has very little chance of working with this background api

**thiago_crowdtainer** 22:02
the churn would be waaay high

**thiago_crowdtainer** 22:03
we will definetly need a complementary solution, maybe we can check what other folks are doing .. I've been reading for instance this article: https://diyhpl.us/wiki/transcripts/stanford-blockchain-conference/2020/celo-ultralight-client/

**mike.ferris** 22:03
I don't think that this statement is consistent with this documentation: https://developer.apple.com/documentation/backgroundtasks

**thiago_crowdtainer** 22:04
i'm not sure about that. "Longer tasks can optionally require a powered device and network connectivity."

**mike.ferris** 22:04
my understanding is that "Longer" in that context is being used in contrast with "minutes" in the prior sentence

**mike.ferris** 22:05
Leading me to believe that the background task can run for hours on power, and minutes not on power. Depending on the results of our experiments to answer the above questions, some amount of minutes on the network may be a net contribution.

**thiago_crowdtainer** 22:06
what I'm basically trying to say is, these OS'es are design to be extremelly efficient in terms of battery , and they are designed to operate in the client/server model: the client makes a request, server responds, done. Trying to do something different will be a fight where we're set to loose.

**thiago_crowdtainer** 22:07
sure, I agree. If for portal to work it is enough that the device fully synced 10 hours ago, yet it can jump to the head of the chain in 3 seconds and operate quickly from there, then there might be chance. But then again this is still mostly a "leechy" device that is 97% of the time not contributing to the network. Which, from what I understood, is not the base assumption for the portal network as a whole.

**mike.ferris** 22:12
Yea, that was one of the directions I was thinking when I wrote this message a bit ago: "More generally, it's just scary that in order to have most of the phones on earth able to support the portal net, we have to hope that we don't piss off 2 companies. Which makes me wonder whether it's unwise to try."

**thiago_crowdtainer** 22:12
and, I didn't event start to mention the issues with these mobile networks; recently I tried to operate my beacon node behind such celular network, and I could get zero peer connections, since the ports used by these modems are usually closed by default for all inbound connections.

**mike.ferris** 22:13
Interesting, noted

**thiago_crowdtainer** 22:13
one of the plans it was possible to open a port, but you had to pay extra for that and go through a painful configuration- and this was with an actual 3g router, for mobile phones they didnt even offer it

**thiago_crowdtainer** 22:23
unfortunately I don't see much options in such environment. Probably the best that can be done is have a sort a few "trustless infura servers", i.e., that provides that latest data (using stateless clients + perhaps data from portal network), in a way that the app can be rasonably sure about validity of it , from a certain checkpoint (weak subjectivity should play a big role here). Maybe with some zero-knowledge proof magic it could be done. Then for the issue of "leechy clients", I'm not sure how to solve, probably some form of payment would have to be involved here for each request (I don't see how else to do this)

**thiago_crowdtainer** 22:29
meaning: ethereum stateless protocols + some recent subjectivity gets the app quickly to know about the canonical head of the  chain. Assuming this is super cheap, then (or in parallel) send a request to a few centralised servers (infura) - paying them through some other channel, and when receiving the response, make use of portal's data / cryptographic proofs to check also the payload coming from "infura" .

**thiago_crowdtainer** 22:30
if no one does this, probably some company would fill the gap, but if we could figure the payment part maybe there's a chance it could be an open protocol one day

**pipermerriam** 22:30
Take a look at https://github.com/ethereum/stateless-ethereum-specs/issues/71 for an idea of how we might get browsers onboard

**pipermerriam** 22:30
<@!403636673914863626> ^

**thiago_crowdtainer** 22:51
<@364458974906548225>  I highly recommend checking this out: https://docs.celo.org/celo-codebase/protocol/plumo . The approach in your link above is nice and can work for browsers, but it would be really cool to have some idea how to feed these more "parasitic" mobile devices. If this is sorted out (the most extreme case), then probably it could be used in addition to the browser approach mentioned (even in browser environment)

**jacobkaufmann** 22:58
I was looking at Celo as well, but I didn't have the time to investigate too deeply

**thiago_crowdtainer** 23:29
“We show that the SNARK proof spanning 6 months worth of blockchain validator updates are quite feasible: proving costs about USD $12 worth of computation on modern cloud infrastructure, and verification can be done in about 6 seconds on a low-end smart phone.” Yes, this looks quite good .. https://docs.zkproof.org/pages/standards/accepted-workshop3/proposal-plumo_celolightclient.pdf

**thiago_crowdtainer** 23:30
Maybe people at EF are aware of it, but were waiting for proof of stake, so that the approach  is viable.


### 2021-08-29

**thiago_crowdtainer** 00:26
Hm, unfortunately it seems this might actually not work at all with Eth’s consensus algorithm

**acolytec3** 09:41
Sounds very similar to what libp2p is doing with the relay servers implementation https://github.com/libp2p/js-libp2p-relay-server


### 2021-08-30

**mike.ferris** 15:30
CDAP Portal Sync (at 11:30 am EST from now on): https://zoom.us/j/92366142962?pwd=WHdNbzc1R3RnYkpENjEvKytyZUFUZz09

**pipermerriam** 19:07
Huzzah! merged first draft of history network specification.  That gives us draft specs for state and history, and a preliminary spec in place for header accumulator.  No urgency, but that leaves us needing draft specs for:

- tx gossip network (this probably needs to be written by me/piper)
- header gossip network (which includes the accumulator)
- canonical indices networks (maybe two independent specs to keep tx and blk-number separate)


### 2021-08-31

**pipermerriam** 14:59
implementers call..... NOW!!!! 🤓    https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**jacobkaufmann** 16:08
What are the implications (if any) of the new state network design (with both GetNodeData and O(1) leaf) with respect to the load balancing issue Jason brought up the other week, where the holders of e.g. the Uniswap contract are going to be disproportionately hammered with requests and state updates

It's not obvious to me how the changes would affect that issue at all. The pre-existing `POKE` mechanism appears to be responsible for alleviating the issue, but IIRC this mechanism was around at the time of the original discussion and might be insufficient for dealing with mega-popular contracts

**pipermerriam** 20:22
New design that duplicates storage will in theory provide "some" alleviation since the nodes holding the block state root node are no longer the single global entry point into the state. But there are still going to be hot spots (like the uniswap contact) and those hot spots will exist on static locations meaning a node that ends up responsible for a popular account or popular piece of state is going to continually be on that position of responsibility under the O(1) storage model,even as the account or storage value changes....so there may be "undesirable" posts of the keyspace which experience ongoing high load.

**pipermerriam** 20:23
This is something I expect us to have to mitigate but my preference would be to only do said mitigation once the problem can be observed and measured, otherwise we may not be able to make how effective or solution actually is


### 2021-09-01

**acolytec3** 15:36
Note to team, finally have a breakthrough with the browser <-> nodejs connections with ultralight and I have a browser based client able to connect, complete the handshake, and send/receive `TALKREQ`/`TALKRESP` messages with ultralight

**acolytec3** 15:37
It's still very hacky at this point but my next step will be to extend the `discv5` implementation further to allow ultralight to run both a UDP socket and maintain connections with browser based clients

**acolytec3** 15:41
which should enable the PoC UDP proxy for browser clients we discussed yesterday


### 2021-09-02

**pipermerriam** 03:29
Badass.  Is the idea here that non-browser clients in the network could/would benevolently act as the proxy for browser-based nodes?  Do the proxy nodes open additional UDP ports for the clients they are serving as a proxy for?

**samwilsn** 03:30
Probably a dumb question, but if every node runs these proxies, why not just make the proxy the default network protocol?

**pipermerriam** 03:32
I think the proxy is less ideal because its websocket-or-webrtc which are long lived connections, the theory which has not been validated that trying to do UDP-shaped stuff over these types of connections will end up incurring additional overhead due to redularly opening and closing the connections.

**pipermerriam** 03:34
But, the same isn't true for using websocket-or-webrtc for a single long lived connection that is being stapled to a UDP socket because it's a single websocket/webrtc connection that stays open the whole time

**samwilsn** 03:34
So you negotiate with another peer to maintain a long lived connection, that peer handles the shortlived stuff, mitigating the overhead of many expensive-to-establish connections for the browser client?

**pipermerriam** 03:34
yes, assuming my assumptions about what Andrew posted above are correct

**samwilsn** 03:36
I guess this would let a browser contribute storage to the network, at the expense of leeching bandwidth.

**samwilsn** 03:36
Interesting.

**acolytec3** 12:18
I haven't gotten far enough to figure out the proxy piece.  At present, I've got ultralight (my nodejs client) talking `discv5` to both browser based clients over websockets and then other portal network clients (fluffy in my experiments last night) over UDP in a single application but I'm not bridging traffic between the two yet.  I've never built anything like a straight up pass-through proxy so will need to think through how to make that work.  My thought for a first step from what I have now is to basically have the ultralight client consume requests from the browser clients, rebroadcast them to the UDP network, and then take any responses and send them back over websockets to the browser clients

**acolytec3** 12:18
though this would be sub-optimal at best

**acolytec3** 12:19
since we've basically reduced the whole browser thing to a client/server model again

**acolytec3** 12:22
I need to dig deeper into how libp2p does their relay server.  Conceptually, the relay server becomes close to invisible on the network except for at the multiaddr level so a browser client's multiaddr would ideally look something like `/dns/ultralightrelay.server/p2p/browserclient.ip.address/` to the broader network

**acolytec3** 12:24
Or maybe it's even simpler than that.  I need to research how to build network proxies 🙂

**acolytec3** 12:29
This is more or less what I want to imitate - https://gateway.ipfs.io/ipfs/bafybeidyvt7edehj4uvjdomv4um5hxvg5wzlcnax3aooljylbdruor2z6y/concepts/circuit-relay/

**pipermerriam** 13:52
If it's a thin proxy I think it's slightly different from client/server because in theory a cheap VPS could proxy hundreds-or-thousands  of nodes, unilke today where you need a big fat server to run an ethereum node which can serve ~50-100 light nodes? The *cost-per-server* in the proxy model could be very very inexpensive.

**acolytec3** 13:53
sure, if it's a true proxy and not re-broadcasting which is all I really know how to do right now.

**pipermerriam** 13:53
My mental model for this has been to establish a very simple protocol over the stream side to frame the raw UDP packet payloads in both directions.

**acolytec3** 13:54
right, and I think I get what you're saying, but I just don't know how to build it at this point 🙂

**acolytec3** 13:55
my current level of knowledge says that the browser clients are actually sending their messages directly to ultralight which is consuming them and then rebroadcasting just the content from that message out to the UDP network, gathering responses, and then responding back to the browser client with the actual desired content

**pipermerriam** 13:55
maybe I can write my thoughts down on what that simple protocol would look like in more objective/descriptive terms

**nick.ghita** 15:55
@ everyone contributing to trin - I have a pr up proposing a change to the base trin architecture, I'd love to hear everyone's thoughts on the proposal https://github.com/ethereum/trin/pull/89

**kolbyml** 22:13
I am not home yet and I'm just viewing it from my phone, but I really like this approach I would call it an improvement, because ideally I think we should only have 1 instance of discv5 and this seems to do that instead of having a separate initialization for each network which would use different ports and be unideal. So that is a thumbs up from me :).


### 2021-09-03

**newweiv** 23:03
late to the party, but i just read through the PR and like the approach as well. also had some thoughts on db but i'll just put in issue


### 2021-09-06

**mike.ferris** 15:30
CDAP Sync: https://us05web.zoom.us/j/82990077626?pwd=eWYwbDFPR0ljWUtlKzhJbFA5L1FHdz09


### 2021-09-07

**pipermerriam** 14:16
Implementers call in 45 minutes

**pipermerriam** 15:05
https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**pipermerriam** 15:34
The `Client` and `Network` in the python POC (aka DDHT) are the main low level and high level interfaces:

- https://github.com/ethereum/ddht/blob/master/ddht/v5_1/alexandria/client.py
- https://github.com/ethereum/ddht/blob/master/ddht/v5_1/alexandria/network.py

And here's where it implements the handling of `FindNodes`: https://github.com/ethereum/ddht/blob/master/ddht/v5_1/alexandria/network.py#L334-L356

**pipermerriam** 15:42
sorry for dropping out there at the end,  thanks everyone for their updates


### 2021-09-08

**pipermerriam** 23:54
<@755612893046636585> just realized that we're likely to have content keys on the history network that are not simple sha256 for content-id derivation.

**pipermerriam** 23:56
If we support retrieval of individual transactions from a block body then we will likely want that content key to map to the same content-id as the encompassing block body within which the single transaction is embedded.

**pipermerriam** 23:58
Cc <@843971820994822184> as this has some weird implications on the storage database since it means multiple content keys could map to the same content-id


### 2021-09-13

**mike.ferris** 15:30
CDAP Sync: https://us05web.zoom.us/j/89070762836?pwd=aDRYZ1B5QTFid01MNXEvaGFOU2hwdz09

**newweiv** 16:00
I was referencing this post here (last paragraph): https://github.com/ethereum/stateless-ethereum-specs/issues/72#issuecomment-910862301 in the meeting. it seems we can use either content-key or content-id as the primary key into the database. since we now have many-to-one mapping of content-key to id, then the content-id isn't a uuid anymore and thus maybe is not a good primary key, unless we add some other data to it. so i was wondering what's the pros & cons of just using the `content-key` as the pk instead, since that is still universally unique <@!843971820994822184>. I suppose one thing may be the id is going to be a nice, constant 256 bits, but the key is more variable, which may make it not optimal?

**mike.ferris** 17:19
we can't use the content-key as the primary key because we *want* multiple primary keys to map to the same piece of data (instead of storing every tx twice).  each piece of data stored in the DB on disk should have exactly one way of indexing to it, so content-key wouldn't work unless we store the same transaction under both the transaction content-key and within the block referenced by the block body content-key.

**mike.ferris** 20:05
Oh, I think I now get what you're saying <@!755612893046636585> : if we are changing incoming `content-key`s for individual transactions to look like the `content-key` for the corresponding block body, why not just use the `content-key` as the primary key in the database? Yes I think the only reason is that we need primary keys to have a constant number of bits

**mike.ferris** 20:08
`content-id` is still a uuid as far as data objects stored in the DB on disk are concerned.

**mike.ferris** 20:10
i think it's useful to think of the `content-key` for an individual transaction as a virtual key because there's the translation/redirection that happens only in that case.


### 2021-09-14

**acolytec3** 00:14
Following on my takeaway from the last implementers call, I've reworked my websockets implementation of discv5 transport somewhat and built out the simple proxy/UDP relay that <@!364458974906548225> mentioned so now browser based discv5 clients can interact with the UDP based clients via the relay and it's transparent to the broader network

**acolytec3** 00:15
It's only a proof of concept at this point but it allows browser based nodes to complete the discv5 handshake and exchange packets successfully as long as the proxy stays up.

**pipermerriam** 00:17
Very cool  to have this concept validated.

**acolytec3** 00:17
If anyone wants to take a look - this very simple react app https://github.com/acolytec3/discv5-browser and this proxy https://github.com/acolytec3/ultralight-proxy make it work

**acolytec3** 00:34
start the proxy and then the react app.  The discv5 client is available in the browser console with `discv5.addEnr(...` or `discv5.findNode(...`

**newweiv** 01:24
yep, this makes sense, thanks

**deme1744** 14:36
I'll be skipping today's call as I got sick. I didn't get to creating the issue to discuss on the reuse of the different network protocols / overlay abstractions, but I'll try to get to that soon.

**pipermerriam** 14:56
Implementers call in 5 minutes: https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09


### 2021-09-15

**kolbyml** 05:30
https://github.com/ethereum/trin/pull/85

**kolbyml** 05:32
uTP is merged on Trin so that is nice I am no longer blocking people, if anyone needs any help message me for usage, how the data gets exposed is also open for changes depending how you guys want to use it. I have an idea I want to do rn, but it is open.

**kolbyml** 05:32
Finally this took forever 🥳 hmm I wonder what I should do now, idk feels good to merge a lot of work.

**pipermerriam** 13:39
You could work with whoever is implementing either FINDCONTENT/FOUNDCONTENT or OFFER/ACCEPT to use uTP for the actual data transfer.

**kolbyml** 14:21
Sounds like a plan

**seroze1** 19:09
<@!240180844130598912>  can you suggest any references  for networking

**newweiv** 20:22
can anyone give me a general direction of where to head for using "SSZ Container sedes" to decode a payload? That's what the specs say, and I have some ideas but not sure what that means. I'm trying to write a function that takes in a content-key and returns the content-id. The content-key is made up of a `Container` type which I need to decode and parse

**pipermerriam** 20:23
https://www.ssz.dev/

**pipermerriam** 20:23
should have a breakdown of how each SSZ type is encoded/decoded

**newweiv** 20:25
thank you, will look into it

**kolbyml** 20:26
Networking is pretty broad. I mean for what I did the Socket Programming was abstracted so I didn't have to do that myself


### 2021-09-16

**jacobkaufmann** 00:50
This is on the page that Piper sent, but just in case you missed it, there is a rust implementation maintained by sigma prime: https://docs.rs/eth2_ssz/0.3.0/ssz/

**cheechyuan.eth** 01:23
you could look into my repo https://github.com/chee-chyuan/accumulator_v3  . where i used List and Containers

**potuz** 13:37
Here's the list of implementations, depending on the language you're more familiar with, you'll be better off looking directly at that code than trying to implement it yourself. 
https://github.com/ethereum/consensus-specs/issues/2138


### 2021-09-18

**newweiv** 03:22
<@!690224518383534174> are you working on the issue of handling reqs/responses with an event loop? https://github.com/ethereum/trin/issues/102 i was planning to take a stab at it if u were not

**ogenev** 12:23
Let's discuss this in the issue's thread. When overlay protocol PR gets merged, it will require redesign of the current event handlers to support multiple networks in parallel.


### 2021-09-20

**seroze1** 11:52
what are the standup times of this group

**ogenev** 12:32
Every Tuesday from 9:00 to 9:30 GMT-6

**deme1744** 14:05
<@!364458974906548225> and others: I finally got to typing (and coding) something out regarding how to get to reuse the portal wire code for now: https://github.com/ethereum/stateless-ethereum-specs/issues/78 
I hope it is mostly clear, if not, I can also try to explain better in the implementers call tomorrow.

**deme1744** 14:15
On another note: I think we (Fluffy team) never gave feedback on the idea of having this functionality document: https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g
I think it can be a great help for client implementers, to track functionality and  also because purely specifications might not always give an immediate idea of the amount of work/features it actually contains.
So for Fluffy I've actually copied it into an issue (https://github.com/status-im/nimbus-eth1/issues/830) that we will use to prioritize work and also for externals to have a quick view of the state of the Fluffy project (and thus compatibility or lack thereof).

**pipermerriam** 14:25
Sweet, I'm really glad that document came in handy.  I'll check in with the trin team on whether they want to do the same thing.  <@!202397237962211328> this document (from deme's post just above) might be useful: https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g

**deme1744** 14:29
Cool, this way we can also feedback additional features into the document that were missed for now.

**mike.ferris** 15:30
Portal CDAP Sync: https://us05web.zoom.us/j/84165043099?pwd=T29VcDdkSXoyZkxyMnZLclYzMUZwUT09


### 2021-09-21

**nick.ghita** 14:02
Implementers call in 1 hour - https://us02web.zoom.us/j/82763999854?pwd=Uy9sR1ZxeUJhc0crckFKanV5VERCdz09

**ogenev** 14:47
<@!510413979080720385> JFYI, what you are proposing is currently implemented in Trin. We use the `protocol` parameter in discv5 `talk_req`  to distinguish between the different networks.

**deme1744** 14:53
Great, and yes, it is what I expect that clients would do in order to reuse the wire protocol code and avoid duplication, the suggestion is nothing special :). By also separating it in the spec, we would be sure that the wire protocols remain the same (they currently aren't between state and chain history).
This is why I'd suggest we start from this, as it is simple, and when necessary we can reassess if further abstractions/subprotocols/specific payloads/etc. are needed.

**seroze1** 15:19
what does fluffy team do?

**deme1744** 15:31
Fluffy is a Portal client in development, just like Trin, but written in the Nim language. Code is under our nimbus-eth1 repository: https://github.com/status-im/nimbus-eth1/tree/master/fluffy

**seroze1** 15:35
Cool

**deme1744** 15:35
See also our (older) introduction post: https://our.status.im/nimbus-fluffly/


### 2021-09-22

**deme1744** 15:21
<@!364458974906548225> What is the purpose of the ENR database in your feature list: https://notes.ethereum.org/8LbisMwtR4yK64SBosb_2g#C---ENR-Database ? 
Is it about storing (useful) ENRs to quickly connect to peers when the node gets started or restarted? And thus also avoid relying solely on bootstrap nodes.
Or rather about having some sort of additional "cache" of useful peers aside from the routing table (although I'm not sure of why that would be needed right now).

**pipermerriam** 15:38
Does your routing table store the full enr? Or just nodeid?

**deme1744** 15:38
Full ENR

**pipermerriam** 15:39
Kk, then you probably don't need that functionality.

**deme1744** 15:39
Ah, so you meant it as a lookup database of nodeid to ENR mapping?

**pipermerriam** 15:39
In the python prototypes, routing table was nodeid only. So the database was used to look up endpoint information

**deme1744** 15:40
Right, got it.

**pipermerriam** 15:40
Yes, to look up ip address and port

**deme1744** 15:42
OK, cool. Thanks for clarifying that. 
An ENR (persistent) database  will still be useful for us to bootstrap from after restart.

**nick.ghita** 22:04
The trin team is thinking about starting a new channel for trin-specific implementation discussion. We don't want to overload this channel from its more general portal network discussion. There are a couple of options, and I'm curious if anybody else has any thoughts / ideas. 1️⃣  for a `#portal-trin` channel in the Eth R&D discord server or 2️⃣ for a new Portal Network discord server that would host all Portal Network related channels & discussion

**pipermerriam** 22:05
I'd 👎 option 1️⃣ as there's no other channels here that focus on specific client implementations of things, so maybe this is just a question of whether we want to do 2️⃣

**nick.ghita** 22:09
Makes sense - well how about a 👍 for moving to a new discord server or 👎 for keeping the general discussion here (and trin-specific discussion will find a home elsewhere)

**pipermerriam** 23:23
I'm also looking to rename our specification repository https://github.com/ethereum/stateless-ethereum-specs to `portal-network-specs` and finish clearing out everything from that repository that isn't portal network related.


### 2021-09-23

**nick.ghita** 15:17
Here's an invite link for the new Portal Network discord server - https://discord.gg/395U3F4s

**pipermerriam** 16:33
I believe I'll plan on moving this channel to the graveyard sometime next week.  Lets move all discussion over to the new discord as of now.


### 2021-10-25

**pipermerriam** 14:28
https://discord.gg/c3GFEQzxDE


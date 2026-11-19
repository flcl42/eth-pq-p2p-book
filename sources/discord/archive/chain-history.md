# #chain-history

Eth R&D Discord, category: Channel Graveyard. Source: github.com/ethereum/eth-rnd-archive.


### 2020-03-18

**pipermerriam** 23:02
Totally dependent on capacity but I'm inclined to at least try pursuing the dht idea for headers, block bodies, and receipts in the interim as I think that network will be significantly simpler to reason about. It would be useful on its own and would provide the foundation to build the state network later if the idea is still appealing.


### 2020-03-19

**samwilsn** 17:41
I agree that it's absolutely worth pursuing, even if it isn't directly part of the eth1x critical path.

**pawandhananjay** 18:07
any writeup/resources you can point me towards re this effort? interested to learn more

**samwilsn** 18:48
I have a small reading list of general background information, but not specific to this effort.

**samwilsn** 18:48
Would that be useful?

**pawandhananjay** 19:11
yep definitely..please share 🙂

**kiwi.eth** 19:12
https://medium.com/@pipermerriam/stateless-clients-a-new-direction-for-ethereum-1-x-e70d30dc27aa this is a good intro one

**kiwi.eth** 19:13
https://blog.ethereum.org/2019/12/10/eth1x-files-fast-sync/

**samwilsn** 19:14
https://pdos.csail.mit.edu/~petar/papers/maymounkov-kademlia-lncs.pdf <- The paper that describes the Kademlia protocol.

http://blog.notdot.net/2009/11/Implementing-a-DHT-in-Go-part-1 <- Easy to follow walkthrough of building a Kademlia DHT in Go. Covers most of the basics, and you end up with something functional. 

http://citeseerx.ist.psu.edu/viewdoc/download?doi=10.1.1.68.4986&rep=rep1&type=pdf <- Discussion of attacks on the Kademlia protocol, and some mitigation strategies.

**kiwi.eth** 19:15
Not sure if pawan meant specific to the dht stuff or eth1.x in general 😅  both cases covered haha

**samwilsn** 19:16
We (Quilt) have been trying to collect useful resources into a repository. PRs welcome!

https://github.com/chainrg/reading#kademlia

**kiwi.eth** 19:21
Can we pin that? 🙂

**kiwi.eth** 19:21
Maybe in the eth1.x channel?

**kiwi.eth** 19:22
Or where? hmm

**samwilsn** 19:22
It's probably too broad to pin to eth1x or here, unfortunately.

**kiwi.eth** 19:23
Ah alright, thanks for the list 🙂

**pawandhananjay** 19:32
thanks for the resources..:)


### 2020-03-23

**pipermerriam** 17:00
<@!689161464829050960> if I were to run with the DHT myself, I think I'd probably do it in the following phases.  I would plan to do all of these using libp2p

1. aggressively minimal POC:
  - kademlia network with the very rough mechanisms for arbitrary key/value style storage.
2. minimal MVP
  - kademlia network with scheme for storing and retrieving block headers in the network.
3. extend MVP
  - extend the network to support receipts and block bodies
4. ???  (witnesses?  state?)
  - whatever makes sense based on what we've learned.

**pipermerriam** 17:02
curious what you're thoughts are on this approach

**dryajov** 17:11
This sounds reasonable as a first step.

**dryajov** 17:12
Anything state related is contingent on how we choose to rework state/witnesses

**samwilsn** 19:51
That seems to line up with how I'd do it, <@!364458974906548225>.

I think, in parallel to creating a minimal PoC, we should discuss how to address/chunk the different types of state.

I'm worried that the naive approach of mapping a hashed account address to an account directly would generate too much network traffic.

If we assume a node donates 100MiB of storage, and we assume witnesses take up half of that, we can fit _roughly_ 41,000 accounts. That's 41,000 announcements of "I have this account", which seems like a ton of wasted bandwidth.

On the flip side, the storage trie is sparse, so simply slicing it into equally sized chunks seems unlikely to help.

@mhswende linked a fork of geth that had some code for chunking I've been meaning to look into: https://github.com/karalabe/go-ethereum/tree/lescdn/trie

**dryajov** 21:27
Here is the fork we used in mustekala - https://github.com/musteka-la/go-ethereum/tree/wip/slicer. We've exposed a GetSlice RPC method, but of most interest is probably the chunking functionality

**pipermerriam** 21:28
maybe we can do better by looking into whether we can allow multiple ways to store/announce the same data:

- granular: announce each account that I have the data for (The `key` would be something like `/account/<hash(address)>`)
- bulk: announce that I have all of the accounts under the trie prefix `0xdeadbeef`.  (The `key` would be somethign like `/account/0xdeadbeef`

Ideally both use the same underlying mechanism to avoid storage duplication complexity.  When looking up an account you might start by looking up the exact `key` for the account and then iteratively back your way up the key prefix looking for someone who has the *bulk* data.

**pipermerriam** 21:36
Mabye a different way of saying that is:  

Can we sidestep the *hard* problem of evenly dividing the state into chunks that are the right size by instead changing to protocol to allow individuals to choose their chunks however they choose and just have the protocol support a way of broadcasting what chunk you have.

I think this introduces a different problem which is that assuming I want the acccount  under the imaginary key: `0xaabbcc` and someone has it inside of a chunk unde the prefix `0xaab` how do I efficiently discover they have it.  Is it ok for them to enumerate looking up `0xaabbcc`, then `0xaabbc`, then `0xaabb`, then finally `0xaab` where they finally find what they are looking for?  Or can we do better and make it possible to have them query the network for `0xaabbcc` and have the network be *smart* enough that it can find the record that advertised `0xaab` and match it against the request....

**dryajov** 21:37
I think this complicates things a lot. I would have everybody on the same size prefix, this simplifies both lookups and announcements.

**dryajov** 21:38
Having variable size prefixes requires a complicated lookup mechanism that I'm not even sure is possible in practice.

**dryajov** 21:38
With the right size prefix, the chunks will be small enough that it should not be an issues even for the smallest client.

**pipermerriam** 21:38
I've just yet to see a scheme for chunking the trie data that doesn't rely on having a wholistic view of the entire trie to determine appropriate chunk boundaries.

**pipermerriam** 21:39
> With the right size prefix, the chunks will be small enough that it should not be an issues even for the smallest client.
> 
The idea of a "right size prefix" is a function of the total trie size though right?

**dryajov** 21:39
well, we know the theoretical max of a particular prefix size

**pipermerriam** 21:40
sure, for a full trie we know the maximum possible size of the data that could be under a prefix

**samwilsn** 21:41
Yeah, I was thinking of gossiping the total state size, then you can roughly guess what piece you need to download.

**pipermerriam** 21:49
I don't claim the problem of chunking to be intractable but I've been loosely looking at this same problem for around 2 years and I haven't seen a good solution that allows a naive actor who does not have access to the state to be able to precisely identify a chunk of the state.  This applies to both acconuts and storage.  Hence, I've started looking for a way to side-step needing such a mechanism and instead look into whether the system can be designed to effectivly accomidate range queries and storage

**dryajov** 21:51
Range queries are even more of a problem IMO, I haven't seen a DHT that supports that outside of a few thesis without an implementation.

**dryajov** 22:03
So I think there are two approaches to solve this and each has it's own shortcomings.

Approach one is to chunk everything with a fixed prefix size. This is actually harder to accomplish that what it might appear at first, because we don't have a good way of telling what the full state is, the best we have is an address space, but since the trie can be hollow, there isn't really a way for us to tell that when a chunk is missing from the network is it because the trie is hollow for that range accounts or the chunk itself is missing, with a long enough prefix, it's possible to hit regions of the tree that are missing accounts in succession.

One way to solve this, is to have fallback nodes (full nodes?) that will step in when a chunk is missing and will be able to tell for sure if the chunk is missing from the network or is missing from the trie.

Approach two is to introduce a lookup mechanism that will gradually backtrack towards shorter and shorter prefixes if the chunk can't be located, this helps solve the issue in  `1`, but it introduces it's own issues in the form of complicating the lookup mechanism. Which I'm not sure if it has any practical implementation, nor how well it scales to a network of 1000s of nodes running on commodity hardware and networks.


I think approach 1, tho clunkier is probably the simplest one at this point.

**pipermerriam** 22:19
I'm currently reading about https://en.wikipedia.org/wiki/Locality-sensitive_hashing#Locality-preserving_hashing which appears to potentially solve the desired property of having headers that are close together hash to roughtly the same spot in the network.

**dryajov** 22:22
Yeah, I've looked into it when doing my research, my question was and still is, in this model, what is the the granularity of what we're hashing? Is it account level or is it still chunk level (collection of accounts)?

**pipermerriam** 23:02
Where I'm at right now is that the account space seems feasible.  We have un-answered questions but overall I don't see anything that appears to restrict us from finding a scheme that chunks the account data somewhat efficiently across the nodes of the network.   What I haven't wrapped my brain around is how to do that with contract storage.  They storage tries are imbalanced and differ greatly in total size.  I haven't had any inspiration thus far on how to evenly divide them up, much less chunk them.

**pipermerriam** 23:25
this is interesting: http://ceur-ws.org/Vol-741/DEM03_ForestieroMastroianni.pdf

**pipermerriam** 23:31
DHT structure that sorts the keys, automatically distributing the data evenly across the nodes


### 2020-03-24

**dryajov** 13:22
that looks very interesting, will give it a read

**pipermerriam** 14:37
Also this: https://booksc.xyz/book/50431694/ca65d2/

**pipermerriam** 17:54
Looking around, it appears there is a decent body of research out there on performing range queries on DHT networks so I'm optimistic about being able to potentially store the data naively at account level granularity and still have efficient retrieval.  Open question is still whether the network can handle the massive size of that data if done totally granularly.

**.vbuterin** 20:34
One shower thought regarding incentivization in the state network

**.vbuterin** 20:34
History and receipts are not needed for syncing or any kind of truly "necessary" application

**.vbuterin** 20:34
They are an extra for some kinds of dapps

**.vbuterin** 20:34
And for archive syncing and the like

**.vbuterin** 20:35
Hence, IMO it's ok for the state network to charge for that data

**.vbuterin** 20:35
If a dapp requires old data, then that dapp can just request a "pay $0.5 for a package of old data access" permission

**.vbuterin** 20:36
And if we do that, then we maybe can get economic incentivization for people to be willing to run nodes to store the stuff

**.vbuterin** 20:37
And recent history/receipts (we can pick arbitrary cutoff as default, eg. 2**23 sec ~= 3 months) and recent/current state can be free

**dryajov** 20:43
Yeah, it's definitely a good idea to charge for misc/auxiliary/historical data.


### 2020-03-25

**afdudley** 15:36
> If a dapp requires old data, then that dapp can just request a "pay $0.5 for a package of old data access" permission
I am trying to get a beta version of this out the door this month, we have all the pieces, getting them into production has been slower than expected.

**afdudley** 15:37
we are using connext and eth to charge for the bytes.

**.vbuterin** 15:38
It would be nice if we can nudge the ecosystem to "the base network only guarantees 3 months, you need some other thing to go beyond that" fairly soon

**trent_vanepps** 15:41
<@!273808422753796097> methinks that applications / developers will not make the switch until they are forced to

**.vbuterin** 15:57
Ideally it's not apps that would need to switch but clients; we can keep the API the same

**trent_vanepps** 16:04
ah i misunderstood, i was thinking how some apps depend on logs, maybe this isn't related


### 2020-03-26

**.vbuterin** 12:51
yeah, some apps depend on old logs, others only depend on recent logs, still others don't need logs at all

**.vbuterin** 12:51
the first class WILL experience a choice between degraded functionality and having to pay


### 2020-04-04

**pipermerriam** 17:21
A quick update on my work here:

I've hammered out a basic DHT client to experiment with.  You can find the source here: https://github.com/ethereum/alexandria  (It is heavily based on the protocol used by discovery v5.)

Over the next week my focus will be on implementing basic storage and retrieval of content by a key and then one of the DHT mechanisms for doing range queries.  Currently I'm leaning towards [Skip Graphs](https://en.wikipedia.org/wiki/Skip_graph).  Once I've got this working my plan will be to try and do some live testing.  I'll spin up a number of nodes myself (as well as probably asking for volunteers to run them as well) and then feed the header chain into the network and experiment with various queries to see how the network performs for things like random lookups or actually pulling the full dataset back out of the network.


### 2020-04-08

**pipermerriam** 00:22
The client is now operating in what seems to be a relatively stable manner, doing the "DHT thing" of maintaining the routing table, advertising, looking up, and retrieving content by key.  I've got it exposing a basic JSON-RPC API for convenience.  Like I mentioned, my next two goals are 1) skip graph implementation and 2) exporting metrics from running clients to facilitate the creation of graphana style visuals to inspect the nodes and network.


### 2020-04-14

**pipermerriam** 14:37
I now have a working "local" implementation of a Skip Graph.  the data structure is quite cool.  I'm now working on porting the implemetnation to operate over the network which looks like it will be reasonably straight forward.  Range queries here we come.


### 2020-04-20

**afdudley** 00:08
https://oxide.computer/podcast/on-the-metal-6-kenneth-finnegan/


### 2020-04-21

**pipermerriam** 17:43
I believe I have hit the point in my exploration where I'm ready to sit down and write down what I've learned.  Rough take-aways are:

1. It would be quite trivial to extend the existing Discovery V5 protocol to serve content via key/value DHT structure.  Even a boring vanilla DHT could easily provide all of the historical chain data (headers/receipts/blocks).
2. The SkipGraph looks like a viable tool for a more complex DHT that supports range queries.  This could be used to improve the efficiency of retrieval of chain data.  Support for range queries are probably required if we want to host and serve state data on this network.

I'll work on an post for the research forum to better capture these things.


### 2020-04-28

**_prototypo** 07:36
Hi all, PegaSys Team X has been working on a proposal to allow Stateless nodes to get the information they need to answer more JSON RPC API calls. We think the key to that is to allow them to efficiently cache the most active account and contract state.

We've put a document containing our proposal here:

Enabling Efficient Caching of Accounts and Contracts in Eth1.x and Eth2 using Referrers https://hackmd.io/-_II-qyQR6OOeS8J7gMVgQ?view

Any reviews, comments, edits or suggestions would be wonderful. Cheers.

<@!364458974906548225> You might want to have a look prior to our call tomorrow.

Special thanks to <@!689635476826619924> <@!688889240125308981> <@!636680106630316033> and others not on Discord for their contribution to this proposal!

**_drinkcoffee** 07:50
Tagging <@456226577798135808>  on this too - see above ^^^^

**_prototypo** 07:53
Oops, I completely missed mentioning <@!461762841641484302> who is a co-author on the above. Sorry, Horacio!

**_drinkcoffee** 07:54
<@692550965856829481>  it has been a long day!


### 2020-04-29

**pipermerriam** 17:33
I just posted https://ethresear.ch/t/explorations-into-using-dht-skipgraph-for-chain-and-state-data-retrieval/7337 which is my write-up from my experimentation with DHT networks and Skip Graphs.  cc <@!461762841641484302>

**pipermerriam** 18:38
<@!692550965856829481> after reading through `https://hackmd.io/-_II-qyQR6OOeS8J7gMVgQ?view1` 

1) I'm not sure that the caching mechanism will be effective or sufficient to be useful for stateless clients.

I don't believe there is any global heuristic that can be used to define what should and should not be cached that would be effective across the various different "shaped" use cases.  A client might be used for any of:  backend infrastructure, personal use, developer use.  Each of these use cases is going to have different access patterns and even across the same types of use cases, the access patterns may be very different.  Because of this, I suspect that such a strategy is likely to only be useful for a constrained set of use cases and would thus be difficult to roll out new core networking infrastructure to support it.

2) Introduction of a new type of network operator (the Referrer) raises concerns for a few reasons.  It's highly unlikely that we can incentivise these nodes at the protocol level and it is reasonable to expect this network to require incentivisation.  If the assumption is that nodes will pay for access to the Referrer network, then we should probably just focus on the LES protocol because it serves the purpose of providing on-demand data and supports incentivisation payments.

For these reasons I've been focused on solutions that 1) do not depend on incentivisation **and** 2) does not create networks with asymetry in the types of nodes

**pipermerriam** 18:53
Incentives based solutions seem to fall short because we likely cannot provide the incentives at the protocol level which requires the incentives to come from the consumers which limits the use cases where such a solution will help since the use cases where people are willing to pay for data access are in the extreme minority.

Asymetric network based solutions fall short because they depend on maintaining a sufficient majority of "providers" to serve the "consumers", and unless the network natively implements swarming behavior to allow a large imbalance between "providers" and "consumers".  Similarly, just like in bittorrent, it seems necessary to ensure that the distinction between "provider" and "consumer" is thin and that "consumers" can easily also be "providers".

**thiago_crowdtainer** 19:19
“[...]which limits the use cases where such a solution will help since the use cases where people are willing to pay for data access are in the extreme minority.”
Hi <@364458974906548225> ; can you expand in the above ? I mean, everyone today literally *has* to pay for content/internet access, and at the application layer we can see it happening too (think Netflix).

**pipermerriam** 19:23
Yes, there are examples of people being willing to pay for services that provide value.  There are also a lot of examples of people being unwilling to pay for services that provide value (news? social media? weather?).  Specifically, I don't think there are many examples of people being broadly willing to pay for data.  Wikipedia? Research Journals/Publications? Pirating Movies/Music? Most of the internet....  

I'm skeptical that people will be willing to pay for such a service and I'm additionally skeptical that the subset that would be willing to pay would choose to do so, over the cost of just running a full node.  My thinking here is that if you're willing to pay, it is because you need high quality reliable service, and under this model, the more reliable way to do that is just to run your own full node.

**thiago_crowdtainer** 19:34
I agree with most of what you said, but, I think we need to be careful with content monetization versus content access. Access to news, social network, wiki, have been Pre-paid by 1-paying the ISP for access and 2- through ads or other means. 

 I think the topic of state provision is still at “infrastructure” level,  therefore people are likely to be willing to pay, and if they aren’t but value it enough,  they can still get access to it by running their own node (as you mentioned) and potentially paying with exchange of services. So my follow up question is: why is it a problem if people decide to run their own nodes?

**pipermerriam** 19:35
> why is it a problem if people decide to run their own nodes?
I don't think it is a problem.  What I was trying to say is that those who are willing to pay are also probably also more willing to just run their own node which is a roundabout way of saying, I'm not sure who would actually pay for data provision while running a stateless node.

**thiago_crowdtainer** 19:39
Ah ok, got it. When you say node you’re thinking of a stateless node, and I was thinking of something on the ideas like swarm

**thiago_crowdtainer** 19:45
Thanks for the clarification. So basically the problem is, who would actually be interested in paying for storage of this specific kind of data.

**pipermerriam** 19:46
> So basically the problem is, who would actually be interested in paying for storage of this specific kind of data.
I would phrase that as: "Who would actually be interested in paying for **lazy-on-demand-access** to this specific kind of data"

**pipermerriam** 19:47
👍

**benjaminion** 21:43
> What I was trying to say is that those who are willing to pay are also probably also more willing to just run their own node
Doesn't the existence of Infura suggest the opposite?

I'd pay micropayments for access to a decentralised version of Infura for sure. Much less hassle than running a full node.

**sky.cactus** 21:45
I would also pay for a market-priced utility over a centralized bundle-priced product.

**sky.cactus** 21:45
I need data, I don't need a relationship.

**sky.cactus** 21:45
I also would rather not have to trust a third party.

**sky.cactus** 21:45
So if I can get utility priced data without having to trust the provider my life becomes simpler/better.

**pipermerriam** 21:47
I am **not** saying nobody would pay.  I'm saying that those who are willing to pay are in the extreme minority and that most people expect to be able to use their ethereum client for free without having to fund a wallet for it to work correctly.

**sky.cactus** 21:48
Is this the question you are trying to answer: "Is there enough demand for trustless utility priced data to make it worth the engineering effort to implement?"


### 2020-04-30

**_drinkcoffee** 00:29
In our chat with <@456226577798135808> , we discussed the idea of a "stateless" client that can verify block headers AND stores the state for a set of accounts. The act of verifying block headers allows the node to stay up to date for the accounts. I could imagine people considering running one of these nodes in a VM in AWS.

**_drinkcoffee** 00:37
How this intersects with the pricing discussion above about micro-payments to Infura / paying for access is, running a VM in AWS is not free. My quick look at AWS's website seem to imply running a small VM would be around US$70 per month. Maybe this could be considered a price point for accessing data.

**_drinkcoffee** 00:38
My hope is also that operating one of these nodes wouldn't be as onerous as current nodes, <@!573787335796326400>

**_prototypo** 04:46
Thanks <@!364458974906548225> <@!301186049323958275> <@!700370276713627770> <@!573787335796326400> and <@!636680106630316033> 

I generally agree that determining heuristics for what information to cache is non-trivial and may need to be split in several ways. However, the possibilities are very unlikely to be numerous in practice.

It occurs to me that some use cases could benefit more from the ability to fill a stateless server with just the data you want. For example, what if you are only interested in specific accounts, such as yours and those you choose to trade with? Being able to efficiently cache just those accounts would be useful for that use case.

**hmijail** 11:08
<@!636680106630316033> , I've been told that keeping a current archive node in AWS costs about $50/month


### 2020-05-01

**_prototypo** 03:36
<@!364458974906548225> Would you be happier with the proposal if the Referrer concept was a *feature* of a full or archive node instead of a separate network component? 

In other words, an existing node could act as a Referrer for the purposes of tracking, collecting, and providing usage information to order accounts, contracts and other states by some metrics.


### 2020-05-08

**iannorden** 19:28
Archival node is 4.1 TB and you'll probably need that on SSD to keep up with i/o and use an instance with at least moderate network performance, so I'd expect it to cost significantly more than $50/month to run an archival node on AWS.


### 2020-06-24

**.vbuterin** 12:36
<@!364458974906548225> what's the latest progress on "state network" / "history network" stuff?

**pipermerriam** 13:54
@vbuterin https://ethresear.ch/t/explorations-into-using-dht-skipgraph-for-chain-and-state-data-retrieval/7337

**pipermerriam** 13:55
I'm currently leaning towards building the network out on top of v5 discovery. Last I checked with Felix they were modifying the discovery protocol to support this type of extensibility.

**pipermerriam** 13:57
So I need to check back in on that and see about updating the prototype to use the newest v5 protocol at which point we could start playing with it in the wild.

**pipermerriam** 13:57
Still a bit of research to be done if the network is used for state to get the skip graph implemented.


### 2020-07-03

**pipermerriam** 19:16
<@!453997683431178243> as promised: https://ethresear.ch/t/state-network-use-cases/7634

cc <@!689161464829050960> <@!461762841641484302>

Context: Trying to establish a framework for what it is that we want to build, which will then allow us to actually discuss architecture and specifics as they relate to the core requirements for the network.


### 2020-07-08

**pipermerriam** 17:11
<@!453997683431178243> <@!689161464829050960> <@!461762841641484302> I'm interested in scheduling a call for the four of us (and anyone else who is interested) to talk about "state network" with the expressed intent of moving towards an agreed upon goal and beginning to execute on that goal in the next 1-2 months.  Gimme a 👍  / 👎  on this if you would like to be apart of this.  To anyone else please give me a ✋ if you'd like to be included on the call (and maybe DM me your email address if you aren't sure I already have it).

**pipermerriam** 17:14
For the call I'm thinking early next week,  Tuesday/Wednesday  I'll leave timezone open for now and will zero in on a time that works for everyone once I know who's going to participate.

In the meantime, if you have not yet read the "state network use cases" forum post linked above, that is a good place to start.  Afterwards, if you have opinions or thoughts on the overall architecture of this network, now would be the time to start gathering your thoughts and writing them down in a way that is consumable by others so that we can all be in a good place to begin evaluating different appraoches/architectures and find a common path forward.

**madeof_tin7509** 17:15
I can add it to the calendar.

**pipermerriam** 17:16
thnkx <@!187490121698770945> if you're willing to do the PM/scheduling for this I would happily delegate that your way.  I'll forward on any names/email-addresses that get DM'd to me.

**madeof_tin7509** 17:16
Yep yep 👍

**madeof_tin7509** 17:16
I just got internet up at my new place.


### 2020-07-09

**madeof_tin7509** 04:31
Throwing in some dates/times. Thumbs up to ones that for work for you.

**madeof_tin7509** 04:31
Tuesday

**madeof_tin7509** 04:31
Wednesday

**madeof_tin7509** 04:31
And which time zone are you?

**madeof_tin7509** 04:31
America’s

**madeof_tin7509** 04:31
European

**madeof_tin7509** 04:32
The traditional time is around 16:00 UTC, but that is for both EU and US participation.

**hmijail** 08:33
Hey hey, Australia here ;P. Brisbane, AEST

**hmijail** 08:34
16:00 UTC is midnight here, so I'd vote for something else

**hmijail** 08:38
... and relatedly, it's hard to make sense of the day without a timezone, but I'd tentatively vote "Tuesday", which might mean my Wednesday

**pipermerriam** 17:48
I spent some more time writing up details of what I think a DHT based network would look like, based on my previous experiments a few months back.

https://notes.ethereum.org/EYRD1-NZQ5aVRCsM4fg92Q

Astute readers will note there is a big gaping hole around accounts and storage that needs to be figured out.  I'm hoping this can serve as either a starting point for specifying something DHT based if there is agreement on that direction, or can help inform alternate proposals for how this network is built.


### 2020-07-12

**hmijail** 05:33
<@!187490121698770945> , I would propose 22:00 UTC either Tuesday or Wednesday. https://www.timeanddate.com/worldclock/meetingtime.html?iso=20200715&p1=47&p2=179&p3=224

**hmijail** 05:34
(I'm assuming you're still organizing this?)


### 2020-07-13

**hmijail** 13:08
The time for that call that Piper proposed is getting closer, and <@!187490121698770945> has not answered for the last 5 days. I would like to be in that call, so I'll try to organize it. 
Since we all seem to be in America and Australia, I'd propose 
🇦 Tuesday at 21:00 UTC 
🇧 Tuesday at 22:00 UTC
🇨 Tuesday at 23:00 UTC
🇩 Wednesday at 21:00 UTC
🇪 Wednesday at 23:00 UTC
<@!364458974906548225> , <@!453997683431178243> , <@!689161464829050960> , <@!543900561460822016>  - please vote!

**madeof_tin7509** 22:20
B is great

**madeof_tin7509** 22:21
I got stuck moving around. Will make the event and zoom

**madeof_tin7509** 22:22
Glad we get to involve the Australian crowd. I feel we miss out on you Guys.

**pipermerriam** 22:22
Looks like roughly this time tomorrow yes?  timezones!

**madeof_tin7509** 22:22
Let me double check

**madeof_tin7509** 22:23
Yep 👍

**madeof_tin7509** 22:23
23 and 1/2 hours from now

**madeof_tin7509** 22:33
https://github.com/ethereum/pm/issues/194

**madeof_tin7509** 22:34
https://calendar.google.com/calendar/embed?src=ethereum.org_semftevk58vu53rv149mvkla78%40group.calendar.google.com

**madeof_tin7509** 22:34
Event added to the Eth/pm calender

**madeof_tin7509** 22:36
From the Event you can add yourself as a guest to the invite list. Or, just send me your email in a DM and I can add you.

**madeof_tin7509** 22:39
Add comments to the Github issue for topics to discuss

**_drinkcoffee** 22:39
Been busy on other stuff - hence joining the conversation late -  I will be there too

**madeof_tin7509** 22:39
Great!

**madeof_tin7509** 22:40
fyi, <@!453997683431178243> <@!689161464829050960> <@!543900561460822016>

**hmijail** 23:59
Thank you for setting it up, <@!187490121698770945>


### 2020-07-14

**madeof_tin7509** 18:03
State network Call in 4 hours 💪

**madeof_tin7509** 21:17
Call in 45 minutes:
Join Zoom Meeting
https://ethereumfoundation.zoom.us/j/97125549772
Github issue: https://github.com/ethereum/pm/issues/194

**pipermerriam** 22:03
For reference during the call

- https://notes.ethereum.org/g-npI1x7QRqoSzclvkLYzw
- https://ethresear.ch/t/state-network-use-cases/7634/9
- https://ethresear.ch/t/explorations-into-using-dht-skipgraph-for-chain-and-state-data-retrieval/7337/4

**madeof_tin7509** 22:11
@here Eth1.X State-network call. 

Time: UTC 22:00
Duration: 75 minutes.
Join Zoom Meeting
https://ethereumfoundation.zoom.us/j/97125549772

- https://notes.ethereum.org/g-npI1x7QRqoSzclvkLYzw
- https://ethresear.ch/t/state-network-use-cases/7634/9
- https://ethresear.ch/t/explorations-into-using-dht-skipgraph-for-chain-and-state-data-retrieval/7337/4


### 2020-07-18

**0xraino** 03:06
Are there any transcripts or recordings of this call? ^^^

**madeof_tin7509** 03:39
Recordings yes. I haven’t uploaded it yet 😅


### 2020-07-20

**zkfloof** 09:56
would love to listen to the recording once uploaded

**pipermerriam** 19:09
Sending them to you <@!213672586264051717> and <@!387536747476549632>


### 2020-07-22

**pipermerriam** 23:00
This is a good place to spend some time reading: https://github.com/ethereum/devp2p/issues?q=is%3Aissue+is%3Aopen+discv5


### 2020-07-27

**hmijail** 01:25
<@!364458974906548225> or <@!187490121698770945> , I'd also like the recording of the July 15 call (or transcript if there's one)

**madeof_tin7509** 08:31
Done


### 2020-07-29

**pipermerriam** 21:15
I've started working on a standalone implementation of discv5 in python.  Code can be found here:

https://github.com/ethereum/ddht/

I'll be working over the next week or two to bring it up-to-date with the bleeding edge spec found here: https://github.com/ethereum/devp2p/pull/157

I'll be using the `TALKREQ/TALKRESP` messages to implement some version of the messages needed to pass `key/value` content around the network.


### 2020-07-31

**pipermerriam** 16:52
After taking a look at re-genesis I can see some nice properties that would tie in well with the state network.  At each re-genesis event the entirety of the ethereum state is swept into being "inactive".  Subsequent blocks/transactions elevate inactive state to be active state.  This is done by transactions providing proofs.  Users (aka transaction senders) will need access to the inactive state in order to construct these proofs.  We could use the state network to store the static snapshot at the time of re-genesis, a data set that doesn't change or need to be updated, and the state network can then be used to construct the proofs needed to elevate state from inactive > active.  This looks like a really promising approach with allows a very large percentage (initial data suggests > 60%) of the state which is "cold/inactive" to be stored in the state network without any need to update it.

**pipermerriam** 16:56
There have also been talks of simply seeding the snapshot data via a torrent, which is probably a good and viable way for clients to get access to it, however, we expect access into the inactive state to start off high at the point of re-genesis and to fall off asymtotically towards zero as we get further and further away from it.  Under this model, if re-genesis happened 500k blocks ago, it might make less and less sense for clients to keep the old state around, and be more and more beneficial to have it stored somewhere like the state network where it can be queried without neededing to download the full thing.  I believe this may be especially true in the case where we are doing regular re-genesis events and we have multiple "layers" of inactive state.


### 2020-08-04

**.vbuterin** 23:12
One question about the regenesis model: how does it work between three epochs? That is, suppose you're currently in epoch N, and you're trying to access an account that was last modified during epoch N-2. Do you (i) need to provide both a witness for epoch N-2 and a witness for epoch N-1 to prove no subsequent change, or (ii) is there some crazy merge process when epoch N-1 ends that combines together the two states, or (iii) something else?

**.vbuterin** 23:13
Another question: are accounts that are in the inactive state (i) required to be part of an access list, or (ii) could tx execution unexpectedly trigger a requirement to access some particular account that has not been modifed in a long time?

**.vbuterin** 23:14
If the answers are (i) and (i), then this is remarkably similar to rent models from 1-2 years ago 😛

**.vbuterin** 23:14
Except I guess with discrete epochs instead of continuous

**madeof_tin7509** 23:31
Maybe dumb question. Could I send a transaction to myself to “refresh” my account to the current state? For availability

**.vbuterin** 23:34
of course you can


### 2020-08-05

**pipermerriam** 00:11
I think one interesting mechanism is that ALL inactive state that is included in the witness is elevated to active, so you can send a transaction that does nothing with a witness of whatever state data you wish to move into the active state regardless of whether the transaction actually touches that state during execution.


### 2020-08-06

**richguy81** 06:42
Why can't you threshold to miner fees ?


### 2020-08-26

**pipermerriam** 17:23
<@!296630428754771968> here's a somewhat sparse document of my intentions for serving chain history over discovery v5.1 - https://notes.ethereum.org/mh6eVBRIScagdTG4Jx4XUg


### 2020-09-01

**vorot93** 22:30
<@!364458974906548225> just as a heads up, rust-devp2p will be using Lighthouse's discv5 implementation - will Alexandria be compatible with discv5 as used in eth2?


### 2020-09-02

**pipermerriam** 00:27
<@!329594653097721856> right now "Alexandria" is being built on the v5.1 protocol which uses a diferrent wire protocol than the current eth2 network is using.  I believe the expectation is that once the v5.1 spec is finalized-ish that eth2 would migrate over to the new wire protocol. (v5.1 spec: https://github.com/ethereum/devp2p/pull/157)

**pipermerriam** 00:42
<@!296630428754771968> after chatting with Felix today I think that we can fix the advertisement problem by simply removing it and accepting that content is stored at it's location in the network.  The two biggest downsides that seem to come about with this are 1) it may be easier for an attacker to "own" a section of the network and thus censor or otherwise maliciously manipulate access to the data in that section of the network   and 2) running a "supernode" that stores lots and lots of data or specific data is no longer effective/viable since you'll be storing a lot of data that people will never ask you for since it isn't located near your node_id.

I think losing the supernodes/specialized-nodes is unfortunate but not a huge deal.  We should assume that 99% of the storage was going to come from broad participation of many nodes offering up 100mb-1GB of storage rather than single nodes serving 100's of GB of data.

The censorship of a section of the network is a real theoretical problem, and we should look into it and how we could potentially mitigate against it, but I'm not sure it's a deal breaker and the advertisement scheme still suffers from the same problem, just to a slightly lesser extent.

**pipermerriam** 00:43
(Also, dropping the advertisement simplifies the MVP/POC)


### 2020-09-03

**__lithp__** 01:05
<@!364458974906548225> sorry it took me a while to respond, I was trying to come up with ideas for what we could do. I really like the ability to run supernodes, and it saves us from having to worry about how much data the average node stores. If data is stored directly on the nodes, and a lot of people join the network and help out as they can, providing 1GB each, then we have to carefully tune the network to make sure less than 1GB of data is mapped to each node. If the DHT is just storing an index then we don't need to worry about the average node size, nodes can offer as much as they'd like to offer and the network doesn't have to be tuned. To be fair, if the DHT is storing an index then we have the same problem, but the index is much smaller than the actual data, so the problem is less of a concern.

There are some silly ways to get around the advertisement problem: instead of a DHT we could have a set of trackers which are special nodes which accept advertisements and serve the index to anybody who asks. I'm relatively down for this approach because you don't need to trust the tracker to do anything but point you in the right direction, and if there are 20 different orgs running them it seems pretty hard to censor data bybreaking all of them.

That's not a very clean approach though. Another might be to layers on a gossip protocol? Data lookup would work the same way, FIND_VALUE iteratively asks nodes which are closer and closer to the given value, until it eventually finds a node which has the value. However, data storing is a little slower, to prevent the problem where "I'm storing all 10M blocks" means sending 9k messages in the best case (one to every other node). Locally, you keep a partial index, and each "round" you pick a random bonded peer and send them a packet with parts of the index which are closer to them than to you. In response they send you parts of their index which are closer to you. Eventually, the index converges.

**__lithp__** 01:08
I haven't figured out all the details yet but something like this seems like it *should* work. It slows down advertisements a little, but means each peer is only sending 1 packet and receiving 1 packet each time step, which is a great improvement! Before I try to make it work, or try to put numbers to how quickly it would converge, do you have any thoughts or concerns?

**pipermerriam** 01:23
I like the "gossip" concept.  The direction seems beneficial, and your reasoning about benefits of supernodes is compelling.  I'm gonna ignore this problem for right now (under the assumption that you are focusing on it) and keep my focus on building out the MVP.


### 2020-09-04

**pipermerriam** 03:48
<@!296630428754771968> I lied.  I couldn't not think about it.  I wrote some things down here: https://notes.ethereum.org/mh6eVBRIScagdTG4Jx4XUg?both#Finding-Content


### 2020-09-07

**Deleted User** 09:58
I know this maybe only tangentially related, but here is something I just realised (why I didn't think of this before?). In Bitcoin p2p network, there are primitives `getaddr` and `addr` to get able to discover new peers via other peers. Ethereum does not have that, and discovery relies on 3 things 1) hard-coded peers 2) DHT, 3) DNS "-disco.net". I wonder what was the rationale for not doing `getaddr` and `addr`?


### 2020-09-08

**.fjl** 09:03
We used to have that, but it can lead to a very bad topology. I'm not sure if it would really improve anything if we added this back.

**.fjl** 09:04
The discovery mechanisms we have are pretty comprehensive, I mean.

**.fjl** 09:05
Bitcoin has the DNS-based discovery as well

**Deleted User** 10:26
Thanks!


### 2020-09-09

**pipermerriam** 01:39
Some more thoughts/writing on the DHT design, specifically around content transmission and merklizing content.  https://notes.ethereum.org/mh6eVBRIScagdTG4Jx4XUg?both#Transmitting-Data


### 2020-09-10

**pipermerriam** 14:49
The linked markdown document has accumulated a large amount of brain dumping over the last few days.  It's not optimized for consumption at this stage but there's a lot more detailed theory about how the network would operate with respect to advertising content and content transmission.  I'm hoping to re-write it sometime within the next 1.5 weeks to be more consumable and logically organized.

**pipermerriam** 22:28
<@!296630428754771968> in working on re-working the Alexandria spec, I realized that the key scheme I've been using for content can probably be reformed to reduce the size of our advertisement payloads.  Currently I've been operating using something like `/eth1/<chain_id>/header/<hash>`  I realize that this data structure is overly generic as well as human readable, both of which are not neccessary.

**pipermerriam** 22:36
Right now I'm thinking that we can do something much more compressed like `<fork-id><content-id><content-specific-data>`.  The `content-id` is to replace the `/header/` part, reducing it to a single byte.  Supposing the content-id for headers was `0x01` then a key for a header would be: `FORK_ID || 0x01 || HEADER_HASH`.  This saves ~11 bytes.  For some of the other keys schemes the savings will be higher.  Given the number of advertisements we expect to flow through the network... the savings here likely make sense.

**__lithp__** 23:54
Yeah, that makes sense to me. I know DEFLATE supports using a pre-built dictionary, we could use that to allow the names to be human-readable while still getting good compression, but it looks like SNAPPY wouldn't support that without a fair amount of custom work. Making it a bit smaller with these substitutions and then letting snappy do the rest makes sense to me. For now I've been assuming the names are 32-byte hashes


### 2020-09-11

**pipermerriam** 15:13
I took a little time yesterday to start re-working the Alexandria spec now that I have a more complete picture of what everything is likely to look like.  https://notes.ethereum.org/oUJE4ZX2Q6eMOgEMiQPkpQ

**evanvanness** 16:27
^ i can't access the link.  says "don't have permission"

**pipermerriam** 17:48
Will fix permissions here in a bit when I get back to my computer

**pipermerriam** 20:47
permissions updated


### 2020-10-18

**pipermerriam** 21:25
I've been thinking more on state network (in the context of a DHT).  No massive breakthroughs, but I did have some new intuition that I wrote down here: https://notes.ethereum.org/e8VFLDiUSPSn2v7VVM1CXw


### 2020-11-03

**pipermerriam** 17:58
Quick development update.  I'm plowing ahead with building out the Alexandria network.  Currently the overlay network is done meaning that  `alexandria` sub protocol over the `TALKREQ`/`TALKRESP` messages implements its own versions of `PING/PONG/FINDNODES/FOUNDNODES` and manages a routing table of only nodes that support the alexandria sub protocol.  Content tranmission is also done.  Content is transmitted in its entirety if it fits within a single UDP packet.  Othrewise it is merklized and transmitted in provable chunks (basically just a special purpose version of bittorrent).  That allows you to concurrently retrieve larger content from multiple peers and re-assemble the pieces locally without everything being verifiable along the way.  I'm now working on the advertisement system which is how you go about locating the nodes that have the content you want.  My guess is that I'll have advertisements fully working in 1-2 weeks.

After advertisements are done I'll be implementing the scheme for hostiing the header chain on the network, at which point we'll start a public testnet with the entirety of the header chain hosted and retrievable from the network for people to experiment with.  If anyone is interested in building out support for the alexandria network in their disc v5.1 implementaiton let me know and I can prioritize fleshing out the spec documents.  

Roadmap for what I'm doing is here: https://notes.ethereum.org/fVE9gmeWSryEpYO_Rf5K1g?view#Roadmap
Rough WIP draft of the Alexandria spec is here: https://notes.ethereum.org/oUJE4ZX2Q6eMOgEMiQPkpQ?view

**.fjl** 21:32
Sounds very cool

**pipermerriam** 21:37
If all goes as planned:

- client should be very lightweight compared to an ethereum client.  single CPU, memory footprint under a few hundred MB, low disk io
- bandwidth usage should be relatively constant.  It'll be chatty, but it shouldn't be as spikey as an ethereum node can be if say, someone is syncing from you.
- majority of the JSON-RPC API is solved.  Unsolved parts are EVM execution and state reading: `eth_call/eth_estimateGas/eth_getBalance/eth_getCode/eth_getTransactionCount`.  All the other ones that are about reading historical state are well understood and should be servable on demand from the network.

It's still early, but I'd love to help any of the clients join the network and lean on it for syncing chain history (and in-turn, allow them to *forget* about the ancient chain data and just retrieve it on demand when it's requested).


### 2020-11-13

**pipermerriam** 20:46
Does anyone have any objections 👎  to me renaming this channel to  🅰️  `alexandria` or  🅱️ `chain-history-network`


### 2020-12-12

**pipermerriam** 22:29
Closing in on my first major milestone of having the full header chain available on a "testnet" of Alexandria.  Right now I have it all working (content can be advertised, looked up, retrieved, and validated).  The next 2-3 weeks will be focusing on stability and low hanging performance improvements.


### 2021-01-08

**samwilsn** 19:04
What is a `logarithmic subset`?

**pipermerriam** 19:35
If there are N nodes that should be interested in something, log2(N) of those through some random selection mechanism

**samwilsn** 19:35
That's what I thought, thanks!

**samwilsn** 19:36
Alexandria is looking pretty cool, and I really appreciate the name.

**pipermerriam** 20:40
Something I've been thinking about with respect to advertisements.  Specifically, they provide a security mechanism and convenience mechanism:

- They make it more difficult/less-effective for someone to mine out an address range in order to eclipse some of the data that resides in that location
- They allow people flexibility in what they want their node to store (this has not been explicitly proven to be necessary or highly useful)

This security mechanism is most effective against data which an attacker can predict others would access in a specific part of the address space such as a specific account like the ENR address or specific historical blocks that are commonly acccessed (like the DAO fork blocks??)

Otherwise, the damage someone can do with this attack is less targeted and thus likely less impactful.   For example, if we're talking about looking up transactions by their hash.... transaction hashes are randomly distributed and it's unlikely that eclipsing some segment of the keyspace for transactions is likely to have a significant/detrimental effect on the network...

So I'm questioning the necessity of this mechanism because it accounts for a significant amount of the network complexity and the main bottleneck the network faces right now.

**samwilsn** 22:14
If I understand correctly, advertisements (and their table) are the indirection between content_id and node_id?

So if I want to find a piece of content, I ask the DHT for nodes close to the target content_id, then ask those nodes for advertisements, then follow the advertisements for the actual content?

The alternative without advertisements would mean nodes store content close to their node_id?

**samwilsn** 22:20
--
Do advertisements actually mitigate eclipse attacks? Couldn't you just mine out the address range the advertisements would be published to?

I think advertisements actually help mostly with optimizing distribution. If I download a piece of data, unless my node_id is close to that content_id, I will likely never be asked for that data.


### 2021-01-09

**pipermerriam** 15:59
Correct. They allow for nodes to choose (and optimize such as storing contiguous blocks) what they store


### 2021-02-04

**m.kalinin** 09:29
I have a follow up question to the discussion around chain history that happened during the workshop. Isn't getting rid of the promise to store the entire block history by every node in the system is one of the goals of Eth1.x research efforts? Isn't it a huge burden of today's Mainnet? cc <@!364458974906548225> <@!206016661470314496> <@!211091239112671234>

**holiman** 09:48
Wel, it's not insignificant, but it scales linearly with time. It's just a matter of downloading data. The huge beast of a problem that we're battling is state. IMO it's a problem that doesn't need an immediate solution

**vorot93** 09:50
I very much agree with the sentiment. Looking forward to actually activating reGenesis some day.

**m.kalinin** 09:56
One another related question. What nodes does the fast sync currently rely upon? As it takes some time to download the state there is a risk of the version of the state that is being downloaded to be pruned before the downloading is finished. Is this risk mitigated by maintaining archive nodes?

**ajsutton** 10:10
Doesn’t need to be archive nodes but there is a risk if you don’t download fast enough that you have to move to a more recent block and try again - that’s faster as most nodes are unchanged but it can blow out sync times a fair bit.

**m.kalinin** 10:15
Oh, I get it. Pivot block is a moving target for the fast sync. And then it would be good to do garbage collection to clean up orphaned nodes, though, an overhead in size that the garbage gives might not be that big in this case.

**pipermerriam** 15:15
We/I am indeed planning to address this as part of the stateless effort.


### 2021-02-05

**holiman** 07:59
In geth, we have to "bump the pivot" every 15 minutes or so, as we close in on the chain head. When you're still fetching leaves, it's not that much of a problem, but once you start closing in on the upper levels (e..g, as you near completion), the pruning is more successfull / the higher-up-nodes get unreferenced more often, so the forced pivot movements are more common towards the end.

**m.kalinin** 08:01
How much time does it take for geth to sync with mainnet in a fast sync mode?

**m.kalinin** 08:05
Nevermind, I have found some numbers here https://github.com/ethereum/devp2p/blob/master/caps/snap.md. Thanks Martin!


### 2021-02-07

**mightypenguin** 19:40
Has anyone done work on handling "dust" ETH balances and in ERC20 contracts?
Could we define a storage type in solidity with some configurable magnitude value that would round "dust" eth/token balances to 0 and thus not have to be stored anymore?

**mightypenguin** 19:41
I think this was done at some ETH upgrade HF in the past, but it was a one time thing and only for ETH balances? Having trouble finding the reference now.

**mightypenguin** 19:42
I'm somewhat interested (but strapped for time) to analyze how much state storage could be freed by this.

**mightypenguin** 19:45
Here's a blast from the past:
https://github.com/ethereum/EIPs/issues/168

**mightypenguin** 19:48
I think many of the concerns could be fixed by making the "dust" cleaning configurable.
e.g. Dollar tokens would probably use a much higher limit than WETH.
And this also makes it possible for ERC20 tokens to get this "Dust" handling behavior in a gas efficient way.


### 2021-02-08

**sky.cactus** 01:00
The first argument that pops into my head is "we already have that feature with the dust threshold set to 0".

**pipermerriam** 03:32
I think regenesis and cold state sweeping is the right place to focus our efforts if we want to cleanup those accounts.

**pipermerriam** 03:33
actually removing non-empty accounts (and clearing their balances) seems contentious


### 2021-02-10

**zkfloof** 13:39
looking for that graph of different dust thresholds against space savings


### 2021-02-11

**holiman** 15:51
Removing even 0-balance accounts with non-zero nonce is contentious, since it opens for replay attacks

**holiman** 15:52
We don't have any clean up of dust accounts, at all. Only if they were touched but not actually ever used

**holiman** 15:53
The number of dustish zerononce accounts are probably << dustish nonzerononce accounts

**holiman** 15:53
And wiping the former might be pretty low gain

**holiman** 15:55
But both could be removed, but it's t would require changing how tx nonces work

**sky.cactus** 16:21
That comment was meant to illustrate the fact that there is no obvious number greater than 0 where we definitely should burn dust.  It is just a spectrum between 0 and total supply, and such spectrum decisions are hard.

**sky.cactus** 16:23
We could say that nonces must have some high bits set to indicate the epoch they were created in (epoch durations of like a year, first epoch was 0 and lasts until this system starts).

**sky.cactus** 16:23
Any account with a nonce that is `< current_epoch - 1` can be deleted.

**sky.cactus** 16:23
And transactions cannot be included if they have a nonce `< current_epoch - 1`.

**sky.cactus** 16:24
Tools would *all* need to be updated to set the nonce to `eth_getEpoch() + eth_getEpochTransactionCount()`.

**sky.cactus** 16:25
Certainly not a perfectly painless strategy, but one that perhaps could allow us to *eventually* clean up accounts.

**sky.cactus** 16:25
It would, of course, break anyone who has a signed transaction from long ago with burnt keys.

**ryanleeschneider** 18:31
that feels like a pretty significant breakage, and is useful to remember why we need to continue to support legacy tx formats for the foreseeable future.  Maybe any nonce changes like this need to be coupled with a `TransactionType` bump and would only affect those new types?  Which of course complicates the ability to use this to cleanup dust...

**samwilsn** 18:40
I don't think supporting the legacy transaction format would be hard (add a transaction type with an `epoch` field, and assume all legacy transactions have an epoch of zero.) That would still effectively render legacy transactions invalid once the epoch increments though.

**samwilsn** 18:41
How big of a problem are dust accounts? There was mention of a graph?

**ryanleeschneider** 18:46
> That would still effectively render legacy transactions invalid once the epoch increments though.
Ya I think that's the main issue, how many users are operating under the assumption that they can sign a tx now and not broadcast it until perhaps years later but expect it to be valid and propagated.

**samwilsn** 18:47
Probably some nonzero number, but how many would still care given `N` years notice that their currently signed transactions would become invalid?

**pipermerriam** 18:48
I am reasonably sure that any solution for mitigating state growth which actually removes state from the state trie (the state root changes before/after removal) isn't going to be viable.  Zeroing accounts with non-zero nonces introduces insanity around re-broadcasting historical transactions sent by that account.  Erasing contracts or their storage introduces exploitable security issues.  Mechanisms that allow erasing and reviving have the same problems.

**samwilsn** 18:50
Having a nonce epoch would not allow rebroadcasting historical transactions, but instead would invalidate any signed but unsent transactions that exist today.

**pipermerriam** 18:50
Yeah, it is definitely solveable, but probable that solving it is going to be complex.

**samwilsn** 18:51
Yeah, for sure.

**pipermerriam** 18:54
The solution space that I think is really worth exploring is a mechanism that explicitely tracks when state was last "warmed" and a rule that says interacting with state that is sufficiently cold *requires* that it be warmed back up, meaning that the transaction includes a proof against the cold part of the state.  I haven't dug deep into this but i the nice properties:

- Effectively implements state rent because it requires state be *warmed* up periodically, which will cost gas.
- Side-steps the security issues that come from zero-ing accounts or storage since the EVM would not allow interaction with cold state unless a proof has been provided to warm it up.
- Explicitly allows clients to safely discard cold state since it cannot be touched by EVM execution without an accompanying proof.

This is also a nice direction because it takes us in the direction of stateless with a version of transaction level witnesses.

**pipermerriam** 18:55
This post by Vitalik is relevant: https://ethresear.ch/t/alternative-bounded-state-friendly-address-scheme/8602/12

**samwilsn** 18:55
Is that different from regenesis?

**pipermerriam** 18:56
Yes, it doesn't have an actual regenesis event, but instead has a rolling deletion of the stuff that is cold beyond a certain threshold **and** it doesn't reset the geneses of the chain.

**samwilsn** 18:56
Ah! Interesting.


### 2021-02-15

**mightypenguin** 20:34
One of the nice (if not THE nice part) of EIP1559 is predictable gas costs. I'm curious how predictable gas costs would be for "warming up" old state.
Would there be a constant "warmup" cost or would it be an increment of the cold period?
e.g. With a cold period of 1 month.
So if I need state from 6 months ago I pay 6x the warmup gas price?
So the older state becomes the more expensive to use it? That would mean that eventually we would have a lot of expensive to use, effectively orphaned state.
That would probably remove some use cases for ethereum.


### 2021-02-16

**sky.cactus** 02:25
I believe constant.

**samwilsn** 02:26
Warming it up requires a witness?

**pipermerriam** 16:37
I think constant cost, mostly because it's simpler and I have a hard time seeing how a variable cost system would improve the situation.  Just because something is **REALLY** cold, doesn't necessarily make is less valuable or less likely to be needed and it's hard for me to see what extra value is added by making the cost variable.

**pipermerriam** 16:38
(also, this is probably a conversation for <#796057759858425866> or maybe <#739145593762611250> as this channel is more focused on the historical blocks/headers/receipts type of data.)


### 2021-03-03

**pipermerriam** 14:46
<@!476250636548308992> this is the channel where we've historically discussed solutions for retrieving state history, the previous prototype was called "Alexandria" and uses an overlay DHT on the discovery v5 network.

**nishant0** 14:48
If i am understanding correctly, this would be the current draft of it, correct ?
https://github.com/ethereum/stateless-ethereum-specs/pull/54/files

**pipermerriam** 14:50
No, that one is focused on the ethereum "State" (https://github.com/ethereum/stateless-ethereum-specs/wiki/Glossary#state) which I realize in the glossary is still under the "Chain History" heading, but belongs under it's own heading.

- Chain History: Blocks (transactions & uncles), Receipts, Headers
- State: Accounts and Contract Storage

**pipermerriam** 14:51
This is the latest spec document that was produced late last year for Alexandria: https://notes.ethereum.org/oUJE4ZX2Q6eMOgEMiQPkpQ?view

But the real solution is likely to look decently different from that.  The advertisement mechanic turned out to be flawed (massive bottleneck with little upside)

**pipermerriam** 14:52
<@!476250636548308992> can I ask what the context is for your inquiry?

**nishant0** 15:20
This was mostly for my curiousity, wanted to look at how chain history would be kept in 1.x , specifically since it would be leveraging discoveryV5

**nishant0** 15:24
Compared to the spec above for Alexandria , what would be the main changes to it , would it be mostly a change to the advertisement protocol ?

**pipermerriam** 22:11
- Full removal of the Advertisement system.  
- Content is found at it's `content_id` location in the network
- Probably elimination of  `hash_tree_root` and in-protocol multi-packet responses in favor of something like minimal implementation of  uTP (https://www.bittorrent.org/beps/bep_0029.html) for streaming larger data payloads between nodes (block bodies can easily be 50kb).

**pipermerriam** 22:12
cc <@!476250636548308992> 

And there will be a gossip component that is separate from the DHT, either using libp2p or some version of the uTP protocol if we keep everything constrained to DiscV5 protocols.


### 2021-03-04

**nishant0** 01:26
Ah k thanks for the explanation here 
on this:
> - Probably elimination of  hash_tree_root and in-protocol multi-packet responses in favor of something like minimal implementation of  uTP (https://www.bittorrent.org/beps/bep_0029.html) for streaming larger data payloads between nodes (block bodies can easily be 50kb).
Is there any reason to continue going forward with UDP here vs TCP ? Do you anticipate these larger payloads might inadvertently end up throttling any other active TCP connections ? Or would this mostly be for implementation simplicity(constrained to Discv5)

**pipermerriam** 03:39
More for implementation simplicity.   1) Both transaction gossip and new state gossip are likely to be networks with a structured topology.  This topology is likely to be heavily informed by the topology of the DHT.  It seems elegant to not have to perform another handshake/negotiation over TCP when the nodes are already communicating over UDP  2) If we can achieve what we need with a single protocol then all clients only need DiscV5 and we can avoid added complexity of libp2p stuff  3) this is all somewhat dependent on whatever approach is used to do larger data transfers over UDP being performant enough   4) the native congestion control might be a really nice thing to have so that a background client doesn't impact other applications that are using the internet on the same machine.  we are shooting for lightweight.

**nishant0** 06:35
That makes sense, thanks for clarifying it. Makes sense to not having to open an additional tcp stream if possible. Thanks for all the answers ! Will dig more and post here if I have any questions

**.vbuterin** 15:08
<@!364458974906548225> or anyone else: what's the best doc to point to for current ideas around history retrieval schemes?

**.vbuterin** 15:08
People are asking "does my NFT die if I forget about it for a year" and we need an answer

**pipermerriam** 15:10
State (accounts /storage) vs history (blocks /receipts /headers)... I assume this is about state in the context of something like regenesis or cold state expiration?

**.vbuterin** 15:10
I would say both: historical blocks/receipts/headers, and historical state trees if we implement my state expiry idea

**.vbuterin** 15:11
But the techniques should be very similar for both, right?

**pipermerriam** 15:13
Correct, both have similar plans. Neither has been designed in the context of regenesis or state expiration so they may need some changes of we introduce those schemes

**pipermerriam** 15:14
Both are "boring" dht k/v stores with separate gossip networks

**.vbuterin** 15:14
The "key" in the k/v store would be (block, index) or (epoch, address) or something like that, right?

**pipermerriam** 15:14
The one for state has the start of a specification that is in a pull request in the stateless-ethereum-specs repo


### 2021-03-23

**sky.cactus** 12:03
Has there been discussion previously at all of using zkSTARKS to prove chain history so people can skip to latest block without having to download all previous blocks or acquire latest block hash from a trusted source?

**sky.cactus** 12:03
I don't think zkSTARK tech is advanced enough to prove an EVM transaction, but I'm still curious about the technique and possible future uses of it.

**lightclient** 14:26
<@!301186049323958275> Celo has an ultra light client called "Plumo", i don't know much about it but i believe they use recursive snarks to prove history

**lightclient** 14:26
there was a nice sbc talk about it last year

**ralexstokes** 16:30
as i understand it, the high-level idea is to make a snark attesting to a zkp that some light client committee did their job correctly, much like we are shipping in altair for the beacon chain

**ralexstokes** 16:30
it would be quite cool to eventually see something like this for the beacon chain!

**ralexstokes** 16:31
you would still have to deal w/ weak subjectivity but could imagine a proof that lets you skip all of the verification work to get to the head if you were offline for some time

**ralexstokes** 16:32
one caveat is that the current tech for recursive snarks involves two (aiui heavy) elliptic curves so we would have all of the overhead involved in deploying yet another curve at the base layer


### 2021-03-26

**.vbuterin** 00:00
hmm, what's the point of a zkp of a light client committee?

**.vbuterin** 00:00
You still only have the security of the light client committee

**.vbuterin** 00:00
Or is the goal to just use the zkp as aggregate signature verification?

**.vbuterin** 00:00
which I guess is reasonable; in theory in an eth2 context that could remove the 20 kB per day requirement

**.vbuterin** 00:01
yeah basically, doing full ZK-S*ARK validation of EVM execution is pretty hard

**.vbuterin** 00:02
Though I think it's the sort of thing that people are going to start working on soon

**.vbuterin** 00:02
Another earlier task is ZK-STARKing a few specialized components, like for example the beacon chain

**.vbuterin** 00:02
Though it turns out that even that is hard; you'd need to do a proof over BLS sig verification

**.vbuterin** 00:05
though maybe there's clever tricks that you can do; like for example if there's a curve whose curve order is the BLS12-381 field modulus then you can do a bulletproof of just the pubkey addition, and then you use batch verification on the bulletproofs

**.vbuterin** 00:05
I think making the beacon chain more ZK-friendly could be a cool and important research project


### 2021-03-30

**pipermerriam** 22:11
This looks like important reading: https://hackmd.io/@n0ble/ethereum_consensus_upgrade_mainnet_perspective


### 2021-04-29

**pipermerriam** 19:16
Is there anyone who would be interested in authoring an EIP to add an accumulator to the block header for the Eth1 chain.  The accumulator would be modeled loosely after the beacon chain accumulator for historical block headers.  (https://ethresear.ch/t/double-batched-merkle-log-accumulator/571).  Probably a new field in the block header.  Probably something that would contain at least (block_hash, total_difficulty).  This is valuable work towards making eth1 more friendly to light clients.  Worth noting that the total_difficulty inclusion is a little awkward at this stage with the merge being close around the corner, but we can work out that detail along the way.

**axic3354** 19:20
I think these two are relevant pieces (https://ethresear.ch/t/state-of-block-header-sync-in-light-clients/8047 and https://ethresear.ch/t/the-curious-case-of-blockhash-and-stateless-ethereum/7304), but they were put on pause due to https://eips.ethereum.org/EIPS/eip-2935, lately The Merge, and of course lack of time.

**axic3354** 19:24
And these two were somewhat related EIPs: https://github.com/ethereum/EIPs/pull/2622 and https://github.com/ethereum/EIPs/pull/2628

**.vbuterin** 20:05
What's the point of doing this now? Especially given that the beacon chain already includes a block hash and state root accumulator

**.vbuterin** 20:06
Why not just add history introspection opcodes into the post-merge cleanup hard fork?

**pipermerriam** 20:08
I believe you are right. Hadn't fully re-evaluated the need in the context of the merge

**pipermerriam** 20:09
Not sure it is adequate justification but getting this in pre merge would let us dig into pre-merge history much more easily.

**.vbuterin** 20:10
It would still only help us with a few months of pre-merge history

**pipermerriam** 20:10
I would advocate for the eip to backfill the accumulator back to genesis

**.vbuterin** 20:11
Realistically I think at merge time we can just run a script to generate some Merkle roots of history and receipt data, and applications can add special-case code to use that as a root

**.vbuterin** 20:12
Someone can just write a "history proof verifier" wrapper contract that accepts and checks proofs of the correct type


### 2021-05-01

**arnetheduck** 16:57
I'm curious why the two were combined - for example, having a block root accumulator separate would have allowed for trivial verification of blocks all the way back to genesis, which in turn could make syncing them easier / faster to verify

**.vbuterin** 17:10
Why would having a separate block root accumulator allow trivial verification?

**arnetheduck** 18:10
the block root accumulator is basically an extended merkle tree of the block roots in the state, or in other words the blocks themselves, so if one packages the blocks in blobs of `SLOTS_PER_HISTORICAL_ROOT` slots, they can all be hash-verified with the one root in the accumulator - as is, it gets trickier, one can get the state roots from the blocks but if there are slot gaps, its harder

**arnetheduck** 18:14
what would be nice about that root in particular would be that 8k blocks (slots) is a nice round number for "secondary" block storage and distribution and the accumulated block root would identify that set of blocks - we're thinking of storing 8k blocks + state in "era" files that are basically ssz dumps that could be easily distributed by any means, specially for long-term cold storage: https://github.com/status-im/nimbus-eth2/blob/unstable/docs/e2store.md#era-files


### 2021-05-03

**thiago_crowdtainer** 13:14
Hi all. Just wanted to throw an idea here, as food for thought: https://news.ycombinator.com/item?id=27016630 .. I think with a similar approach it might be possible to serve eth state for light-clients that function directly in the browser, if the right file format and data structures are used such that the number of queries are reduced enough to overcome network latencies. I think the work done by beam sync effort/team is already kind of in this direction anyways thanks to <@!364458974906548225>  and others


### 2021-05-28

**pipermerriam** 14:38
I propose merging <#796057759858425866> <#688086042959806497> <#806927594092101642> into a single channel #portal-network by renaming <#796057759858425866>.  Speak up if you object.  i'll do this sometime next week if there are no strong objections.

**pipermerriam** 14:39
This approach is quite interesting, though it inherently relies on centralized resources which certainly makes things complex for broad adoption.


# #data-availability-sampling

Eth R&D Discord, category: Consensus R&D. Source: github.com/ethereum/eth-rnd-archive.


### 2022-06-21

**djrtwo** 13:32
Hi! Given the DAS RFP -- https://github.com/ethereum/requests-for-proposals/blob/master/open-rfps/das.md -- and a bunch of inbound interest on this problem, I'm opening up a specific channel to discuss data availability sampling separate from <#595701195843174434> which focuses much more on the consensus construction of txs, commitments, state transitions, mempool, etc


### 2022-06-27

**qizhou** 23:49
A question: After reading EIP-4844, when will the function `is_data_available()` being called?  It is called in consensus (e.g., smart contracts) or just tell rollup nodes that the uploaded data is available on L1?


### 2022-06-28

**ralexstokes** 03:49
that functions acts as a predicate on the fork choice, only available blocks can be considered as part of the block tree

**djrtwo** 22:25
yep -- availability is a validity condition

(and "full sharding" is pretty much makin that function more sophisticated (and less resource hungry) using DAS)

**qizhou** 23:34
Understood.  So I think it means when a validator receives a proposal, it will check `is_data_available()` is true (or wait until it is true) before treating it as a valid block, right?

**qizhou** 23:39
Taking a look at DAS requirement.  The player that disseminates the rows or columns should be proposer (after receiving the block from builder according to my understanding from dankshard), right?  And looks like this may require significant egress bandwidth of proposer?
[attachment: unknown.png]

**qizhou** 23:42
The part that I am a bit confusing is that who (proposer/builder?) disseminates rows and columns to validators, and who (validators who received rows/columns?) disseminates data into the peer to peer data structure that can be used to query samples?


### 2022-07-29

**popef** 17:13
Sorry for the late reply. I just saw this. The block builder is supposed to disseminate the rows and columns because they are the one who put the commitments in the block. <@555483069038198827> can you confirm this?

**dankrad.eth** 22:43
Yeah block builder will do the initial dissemination


### 2022-08-10

**0x_osprey** 17:23
https://twitter.com/theo_diamandis/status/1557411932407140352?s=20&t=ji4Dr9NUTC0IfbJdQL9lrw

"formalize the multi-dimensional resource pricing problem in blockchains and propose a simple price-setting mechanism"


### 2022-08-26

**lightclient** 13:59
Hey, last call on this change: https://github.com/ethereum/EIPs/pull/5353

**lightclient** 13:59
will merge soon unless any other issues are found

**lightclient** 13:59
cc <@415548822983278593>


### 2022-09-07

**__kasey__** 16:44
From Danny's DAS building blocks[1] `We generally assume that we will require “honest” nodes to support some amount of sample querying on an altruistic basis. This is not a far departure from the existing assumption that honest nodes will serve historic blocks and/or state sync queries. Just instead of an honest node being expected to serve all block-data historic queries, it is expected to serve a subset of blob-data queries on a fixed range (e.g. 1 month).` At KademliaCon there were comments like requiring the network to persist samples for "1-3 months" or "the weak subjectivity period", so I'm wondering, after the initial attestation following a block where validators need to commit to samples[2] in their assigned columns, where are sample queries used in the protocol? Also has there been any spec on how those attestations will work? I mainly looked for it in the EIP-4844[3] consensus spec
[1] https://notes.ethereum.org/@djrtwo/das-building-blocks
[2] via https://notes.ethereum.org/@dankrad/new_sharding `Each validator is assigned to 32 random columns, which they also have to custody in their next attestation (meaning that the attestation will custody a total of 32⋅32⋅512 samples). `
[3] https://github.com/ethereum/consensus-specs/blob/dev/specs/eip4844/validator.md

**__kasey__** 16:48
(I should clarify that EIP-4844 is an interim step - p2p will just distribute sidecar blobs for the time being, so it isn't expected that future attestation behavior would be defined there. i'm hoping for a little help understanding what ethresearch threads / hackmds or other resources are useful/relevant at this stage to understand how samples will be used)

**__kasey__** 20:08
I'll attempt to self-answer after an incidental side conversation with <@755590043632140352> - I think the answer is:
1) full danksharding[1] in the future will likely include some kind of proof of custody in-protocol
2) L2s may choose to query L1 for samples in order to recover data (due to problems with their own persistence, or forks?) through whatever mechanism (eg DHT ) we settle on

[1] https://notes.ethereum.org/@vbuterin/proto_danksharding_faq#What-parts-of-full-danksharding-does-proto-danksharding-implement-and-what-remains-to-be-implemented


### 2022-09-10

**ctrl_alt_lulz** 19:18
sharing this fb/meta blog post that you all might find interesting, I think there's some good takeaways that could help with how DAS could work in Ethereum. Potentially like using the idea of different classes of validators, eg one suited for "coordination"/CPU heavy activities 

"Compute KZG proofs for 32 MB of data in ~1s. This requires a 32-64 core CPU. I think a machine that is capable can be built for <5,000$, proof of concept to be implemented. According to conversations with Dag Arne Osvik, it’s likely possible to do this on a GPU much cheaper"
https://notes.ethereum.org/@dankrad/new_sharding

https://github.com/ethereum/consensus-specs/blob/dev/specs/sharding/validator.md#sample-reconstruction

https://blog.acolyer.org/2014/12/16/f4-facebooks-warm-blob-storage-system/

I think especially if adding GPUs or new hardware, that a second validator class would be much less disruptive as well

**pietjepuk** 19:28
I think that post is about a PBS world, where the builders are indeed required to have more powerful hardware. That is decoupled from the validator entity though. A builder can still be a validator if they want, and run it on the same hardware. Just that not _every_ validator is expected to have powerful hardware to build blocks/store all history/state/etc.

**ctrl_alt_lulz** 19:31
^ I think eventually there will reach a point where specialization will need to happen just due to the increased system complexity of increasing scalability since web3 is really trailing web2 (it's just a lot harder to scale in web3), I think the hard thing would possibly be how you manage the balance eg if we needed a specialized validator, how do you keep that from being run by centralized entities and making sure enough of them are online

**pietjepuk** 19:33
Well, that is what PBS is all about isn't it? Embracing the centralizing effects of block building, and enshrining in into the protocol with safeguards against censorship and the like.

**ctrl_alt_lulz** 19:35
I think it's all about acceptable tradeoffs that overall result in a better ecosystem for everyone. i think a good model of validator split could be something like 30% solo operators, maybe 30% pooled dex operators, and maybe 40% centralized operators, that way there's enough architecture diversity to make the network even more stable overall

**pietjepuk** 19:43
I very much disagree that that is a good validator split, but that's more of a personal value than anything else. I would say that Ethereum is generally more of a "we want more decentralization" type of community. What are the technical merits to a large percentage of centralized validators?

If this ties in to your earlier discussion about computing requirements for validators, then I still have the following suggestions (assuming you haven't done so already):
1) Gather data on the usage as it scales with # of validator per node
2) Do clients differ on their resource usage?
3) Talk to client teams to see if there is anything that can be done to lower requirements/increase efficiency for high numbers of validators (i.e. reduce duplicate work).

**ctrl_alt_lulz** 19:46
^ i do have a rfp submission to build the tooling to do so and to help simulate network scenarios that test das. im not hard set on any certain percentage being centralized or not, but I also think some centralization includes/can be from these sorts of situations: eg i want to invest in ethereum in my 401k, and a financial institution buys ethereum and then chooses to stake it and returns the yields to people's retirement funds or for pensions

**ctrl_alt_lulz** 19:50
also I've got an idea on how to help power more solo stakers, can send you some details on dm if that's cool? would be curious on your thoughts

**pietjepuk** 19:54
I'm just some lurker though, definitely not very knowledgeable on DAS or resource use of clients. For long form arguments/discussions you can generally post to ethresear.ch or ethereum-magicians. And then you can link to them here if you want to get feedback on it or start a more interactive discussion.

**ctrl_alt_lulz** 19:57
definitely! yep the forum is the best place for longer formal discussions i agree. i usually use discord for idea brainstorming or sharing info to start chats that could lead to a formal write up

**pietjepuk** 20:08
Sure, if that's the intention then you can definitely hit me up in DMs. No promises I'll have useful feedback though 😉

**ctrl_alt_lulz** 20:11
haha, no worries about that the only requirement is being enthusiastic about ethereum 😛


### 2022-09-16

**ctrl_alt_lulz** 07:57
just submitted my formal 52 page technical proposal for the RFP for das, introducing a sophisticated validator orchestration and blockchain system network controller at near-real time coordination speeds at mainnet ethereum scale workloads. <:ethpurple:898538253202915368>

**sky.cactus** 10:11
Submitted where?

**ctrl_alt_lulz** 17:32
ladonna.higgins@ethereum.org
rfp@ethereum.org

If you want a copy I can DM you a link to the docsend pdf

**sky.cactus** 17:39
Best place is probably to post on https://ethresear.ch

**ctrl_alt_lulz** 17:41
It’s a non-public document at this stage and 52 pages long with sensitive design information. It’s a complex system design and addresses this topic in great detail and contains timeline and bidding information 

For context: I’d sent them an informal proposal and they asked for the bidding, timeline and formal write up in their reply 

https://github.com/ethereum/requests-for-proposals/blob/master/open-rfps/das.md


### 2022-09-24

**leobago** 09:40
[attachment: Danksharding.png]

**leobago** 09:41
Hello, is this a correct understanding of the DAS block structure?

**popef** 10:17
I think using the word "kzg proof" instead of "kzg commitment" makes more sense.

**popef** 10:21
icydk, the data of each sample is exactly 496 bytes (16 field elements with 31 bytes each). It's 31 bytes not 32 bytes, because the field modulus is already 32 bytes. If we allow the data to be 32 bytes, the data can be more than the modulus so we can make it only 31 bytes.

**popef** 10:22
https://github.com/ethereum/consensus-specs/blob/dev/specs/sharding/beacon-chain.md#misc

**popef** 10:23
Other than that, the numbers are approximately correct.

**leobago** 15:01
Great, thanks. I will fix those points


### 2022-12-03

**echo_alice** 18:38
Hey everyone.

I’m working on modeling a possible networking solution for DAS.  Just finished creating my project proposal to simulate a Secure Kademlia DHT on top of discv5.  

Feedback is welcomed!  Let me know what ya think:  
https://hackmd.io/@nWQbi7_nQnWPS0Xt_GbOVQ/HyHiEpD8j


### 2023-05-04

**emhane** 10:23
i'm all for the low latency! a link to an algorithm that allows that, Peri, is here in this document about my two cents on gossipsub in eth2 and DAS https://docs.google.com/document/d/1fyBaSMTJMZ5AEoSDQiAeISXmWs3UKkH7ywwJs28Gfeg/edit?usp=sharing


### 2023-05-05

**emhane** 04:11
Project Proposal- Model DAS - HackMD

**cskiraly** 09:46
Hi everyone,
I had a DAS related presentation titled “Data Availability Sampling from the Networking Perspective” in EthereumZurich.
I hope you don’t mind if I share it here. It is:
-  a generic intro (still not everyone outside of this group knows DAS 🙂 ), including the DAS block encoding structure, the data pipeline, etc.
-  some networking considerations, especially around reliability mechanisms in the distribution of samples to validators
- an intro to the simulator that we are building. Still very much WIP, but contributions are already welcome

https://www.youtube.com/watch?v=M-xkP4FzYMQ


### 2023-05-06

**emhane** 19:54
this is a nice approach to topology aware routing, makes solving k-disjoint path problem in the graph much more effective. nothing says, in section II. B.3., that the weighted graph of the network that is put together and distributed, has to reveal all ip addresses. if there is a good way to share it without sharing ip addresses of all nodes in the network, then this is a resilient approach. sharing all ip addresses of all nodes in one collection makes it easy for ISPs to block all traffic from the whole network at once without the delay of running discovery. when distributing the weighted graph of the network, it will come in a message from some source ip and it doesn't have to be labeled with ip addresses since all a node needs to know in order to do topology aware routing is the topology relative to the 1-st hop which is that source ip https://ieeexplore.ieee.org/document/9813897


### 2023-05-07

**emhane** 18:04
Got into DAS networking over the weekend and have some constructive criticism of using S-Kad out of the box <@801290185576415276>  and <@555483069038198827>  https://notes.ethereum.org/@Tz0EM_X0TUmpskrCBcYOPA/H13GjHrN3


### 2023-05-08

**lightclient** 13:38
> For this multipath approach to makes sense, we need to replicate data on the way or have open streams via the multipath.
why do you say the data needs to be replicated? i believe the multiple paths are to derisk the possibility of an adversary controlling nodes along the path, allowing them to make it seem the sample does not exist. only the terminal node should need to store the sample

**emhane** 17:19
“The sample doesn’t exist” this means in implementation: “the sample isn’t returned before a timeout”. What would you do when a request fails? Try a new peer. If all your peers in a certain bucket are malicious, you have a problem a lower level and DAS samples appearing not to exist is a high level consequence of it. And to your second point about there only being one node to store any given sample: will popular samples exist?

**lightclient** 17:21
requests for samples should be uniformly random, so every sample should be equally popular

**emhane** 17:30
But true your kbuckets could be polluted enough on the way so the timeout would accumulate to be very long. But it isn’t much different to the risk of that occurring now in discv5 on a regular find node query. I think that if no sample is popular there is little risk the attackers will target a specific hash (ie distance) to make a particular sample invisible and rather aim to fill as many of a nodes kbuckets as possible at all distances making most k disjoint paths start off bad if the attacker succeeds.

**emhane** 17:36
The gain in speed by not using d independent buckets will be bigger than the gain of trying to fix this unlucky edge case that an attacker has calculated exactly which sample some peer will look up in time enough to fill that peers kbuckets at the closest distance that samples hash can be relative to the node id of that victim peer

**echo_alice** 18:16
I think <@543900561460822016> meant to say terminal *nodes*.  Multiple peers store each sample.  In normal Kademlia the number of peers storing one sample would be the "K" closest nodes to the key.  S-Kademlia talks about implementing a sibling broadcast list, where the number of peers that store each sample is independent of the redundancy of overlay connectivity (length of k bucket).

What did you mean by "we need to replicate data on the way"?  Are you saying we need to replicate some peer connectivity data for each intermediary node along the path to our key/value?

**emhane** 18:21
for the k-disjoint paths to add value in discv5, content needs to be replicated on the way. if the goal is not to replicate data on the way, then the purpose of k-disjoint paths is defeated based on the points explained above.

**emhane** 18:26
the terminals can be the same node for the k-disjoint paths problem, but if the terminals are in fact mapping to different nodes, then finding the sample will be easier. what number of peers at most relative to the size of the network will look up a sample? is there any estimates on this?

**emhane** 18:30
the size of the space that should store this sample is bound by the number of peers that will look up the sample simultaneously and by the amount of requests a node can serve so all peers get their samples back in a reasonable time.


### 2023-05-09

**emhane** 10:15
if we can't estimate this number beforehand, we need a nice way to dynamically adjust the number of nodes that store a sample. perhaps we can count the hops we had to make to find our sample and decide smthg like "all samples should be retrieved in X hops". then taking the average of total hops to a single sample for the retrieval of the last Y different samples, and based on this average hops, adjust the size of our own sibling list.

only adjusting the own sibling list length rather than triggering a peer to adjust their list, is a nice way to avoid the 2 (or more) messages for the price of 1 message attack vector that p2ps have to be cautious of. triggering a peer to adjust their list, means we can tell a peer to publish samples to N peers with 1 message. furthermore, that 1 messages, if piggy backed on the "give me sample S" request, would be a request, which means that this 1 messages is not bounded by the health checks of the k-buckets, as a peer doesn't have to be in our k-buckets to send us a request. adjusting our own list based on the average hops to our samples, then serves as a metric for the size of the network relative to the distribution of samples. the inspiration for this is the traceroute protocol.

apart from "how many peers will fetch a single sample, mostly (more interested in mostly than average here, i.e. focus to cater the most common case if there is a significantly more common case)", i think the problem also definitely needs to be analysed based on: what time period can we expect samples to be retrieved, mostly? for example, mostly during the following 2 seconds after a sample is committed to the chain, with the rare occasion that a sample is fetch later until that state is allowed to be forgotten? or, mostly some minute after the sample is committed?


### 2023-05-10

**echo_alice** 14:52
In a non-adversarial scenario, we wouldn't be using this disjoint path lookup at all.  Only during an edge case attack would we use this disjoint path method, explicitly sacrificing latency for extra security

**echo_alice** 14:54
I've seen estimates in the past, but not sure where.  If I find sources, I'll share them with ya

**emhane** 16:34
ok i see! so it is a mechanism that will only be activated based on a certain criteria being met. any ideas on what that criteria should be? like X failed sample lookups or smthg along those lines?

**echo_alice** 17:08
That's a good question... I'm not sure and haven't seen too much discussion around criteria for what defines a DAS network attack

**emhane** 17:40
<@801290185576415276> the solution for non-disjoint path parallelism is already built in to discv5 in rust at least, try increasing this property up to 8, see what happens? https://github.com/sigp/discv5/blob/d2b39db63dcafd241f459ea7a780b059481d584b/src/config.rs#L128
and after that, one could build on top the delayed AIMD parallelism dankrad spoke ab in his skad notes, which is a very easy hack

**emhane** 17:42
check it out https://github.com/sigp/discv5/blob/d2b39db63dcafd241f459ea7a780b059481d584b/src/query_pool/peers/closest.rs#L256-L257

**emhane** 17:44
the default 3 is suggested by kademlia in section 2.3 https://pdos.csail.mit.edu/~petar/papers/maymounkov-kademlia-lncs.pdf


### 2023-05-17

**emhane** 18:18
Will only validators be storing samples? That would make this so much easier in sense of guaranteed availability as CL has a mechanism for offline penalties. On the down side it would mean more traffic targeted at validators and maybe especially at certain time points more traffic (like shortly after a sample is committed).

**emhane** 18:26
In that case what would be the strategy to re-locate the content a validator stores if it wants to cash out and exit?


### 2023-05-18

**emhane** 06:11
sigp/discv5 are using parity's kbuckets (same as rust-libp2p) with some augmentations. a limit on incoming connections in a bucket effects the probability of choosing k bad starting points for a lookup. so this is another approach to security if enabled. smthg also worth trying out in a simulation imo, and then trying to eclipse a node. https://github.com/sigp/discv5/blob/269b7f0fc73f85484b0c08929a8e7540ab5de20f/src/config.rs#L55-L57
https://github.com/sigp/discv5/commit/82c11b261fc65f0962f79612393a8ce2a4ccb01d

**lightclient** 07:49
it’s not clear, but it seems there should be two separate DHTs: first will be validator-only as we already have an expensive anti-sybil mechanism so it should stay rather healthy. The second would be a general full node DHT which would need an assortment of anti sybil mechanisms - something like “has ENS”, “nonce above 10”, “owns at least N of X token”, “gitcoin passport” etc. This idea idea is not fully fleshed out yet. This one would inherently have more sybil’s but with the right mechanisms should also stay quite healthy

**lightclient** 07:50
the validator dht can aid in reconstruction in case row and column gossip fails

**lightclient** 07:51
validators may need to write to both DHTs

**lightclient** 07:54
there is a bound on the amount of validators can exit per day, so would need a duplication factor of data high enough that if they all left it wouldn’t be an issue

**sky.cactus** 07:56
Seems far simpler, and more permissive, to just require a bond to participate.

**lightclient** 08:30
in which one, the validator or non-validator dht?

bond kinda goes against the idea that users should have to pay to run a node…

**sky.cactus** 08:32
Non-validator DHT.

**sky.cactus** 08:32
Users also shouldn't have to KYC (gitcoin passport) to run a node.

**sky.cactus** 08:32
I prefer pay over KYC if those are the only two options.

**lightclient** 09:10
its not a requirement to have a gitcoin passport, just an option - bonding could also be an option

**lightclient** 09:11
you can think about each mechanism as having some anti-sybil value and if the sum of your identifiers is greater than the sybil threshold you may join

**lightclient** 09:11
so you could easily just pay a large enough bond

**sky.cactus** 09:16
I'm still hesitant to include KYC protocols as part of that.  It can create a system where wealthy people get to be anonymous and poor people who want to participate have to KYC.  It may be better for end users to disallow the KYC solution entirely so poor people aren't tempted into doxxing themselves.

**sky.cactus** 09:17
That is, I'm hesitant to build systems that encourage doxxing in any way, even if it is just to save money.

**sky.cactus** 09:17
Also, such a system is 100% syballable by the gitcoin passport issuers, so this feels like a quite trusted setup while bonding is untrusted.

**lightclient** 10:31
saying “you have to pay X to join as a full node” is a non-starter, if we can’t design a system that works without this, we won’t be able to launch the system imo

**lightclient** 10:32
this is why it needs to be a combination of things, so hopefully  it all mechanisms are fully sybil-able

**sky.cactus** 10:33
Not launching a system seems reasonable to me if there isn't a viable solution.  I don't consider KYC anywhere in the system to be a viable system, and if you think bonding is non-viable then we don't have a viable system and should not launch.

**lightclient** 10:36
“you must have an ens name” is not kyc

**sky.cactus** 10:36
Gitcoin Passport is KYC I believe.

**lightclient** 10:37
it’s an example, but i personally don’t see why it is an issue if it is optional and not able to fully sybil the system if it is exploited

**sky.cactus** 10:37
ENS is semi-trusted at the moment.  In particular, new names can be registered freely by the ENS operators (DAO, currently, in the future by whoever captures the DAO).

**lightclient** 10:38
i think you’re over indexing on specific examples, not the overall idea of having requiring a combination of cheap, common anti sybil mechanisms

**sky.cactus** 10:38
"owns at least N of X token" could be trustless for some values of X like WETH, but that is functionally a bond at this point.

**sky.cactus** 10:39
All anti-sybil mechanisms reduce to either KYC, trust, or money.  I don't think we should be using KYC or trust in the system, which leaves money.  If your anti-sybil mechanism is just money, might as well just do bonding because it is super simple.

**sky.cactus** 10:43
I guess there is "reputation" as well, but no one has solved that in a way that doesn't simplify to KYC/Trust/Money.

**emhane** 11:37
so k-disjoint where k is some subset of the different overlays you describe, atm only two separate DHTs, so starting with k = 2.  it makes sense if the overlays don't overlap.

**emhane** 11:41
sharing NODES responses based on specific properties, e.g. validator or not validator,  are starting to look a lot like this research from last year 🙂
[attachment: Screenshot_2023-05-18_at_13.40.24.png]

**emhane** 11:43
but this version you describe <@543900561460822016> is more "High-liveness-guarantee backbone network"

**emhane** 11:43
and other properties

**emhane** 14:12
if you do find a reason for the overlays to overlap <@543900561460822016> (and then not doing the k-disjoint paths as it doesn't really gain anything), then upgrading the k-buckets to support overlays like shown below, will improve latency.
```rust
pub struct KBucket<TNodeId, TVal: Eq> {
    /// The nodes contained in the bucket.
    nodes: ArrayVec<Arc<RwLock<Node<TNodeId, TVal>>>, MAX_NODES_PER_BUCKET>,
```
if a node goes offline, all overlays will be aware of it, so only one overlay will lose the `request_time_out * (retries + 1)`  time on a query including a peer that goes offline.


### 2023-05-19

**emhane** 11:42
maybe it should be the other way around? high-random secure (random can't be gamed) backbone and high-liveness-guarantee is one of the edge networks (that is used most of the time).


### 2023-06-28

**owocki** 13:30
Hey hey; just saw this.  Gitcoin Passport has no KYC.  (you can play with it at passport.gitcoin.co , it just stores data on ceramic)

**owocki** 13:31
IMO Sybil resistence mechanisms reduce to either

1. biometrics
2. KYC 
3. web of trust
4. human presence based

each of these has their own tradeoffs (i agree with that the privacy concerns related to KYC/bio etric are really high, so i somewhat prefer web of trust personally, but thats kind of why passport is pluralistic, deriving its sybil resistence from multiple diff mechanism)

i did a podcast episode with professor bryan ford who has been working on sybil resistence for ~15-20 years, and thats where im sourcing my info from ( https://www.youtube.com/watch?v=PlDOjDu-mpU )

**sky.cactus** 13:43
> “stamps” of validation for your identity
GitCoin is functionally a KYC platform.

**owocki** 13:43
ok, if you are making up definitions, then there is not much for us to talk about.

**owocki** 13:44
KYC has traditionally had pretty strong nation state identification connotations.  but Passport does not.

**owocki** 13:46
feel free to play with it or do some research ( https://docs.passport.gitcoin.co/ ) and come back with an informed opinion.

**sky.cactus** 13:52
~~KYC in this context just means requiring people to prove who they are.  Asking for an email address, phone number, biometrics, etc. are all forms of identify verification/KYC.~~ Just realized what channel this is in, not an appropriate place to debate GitCoin passport.

**owocki** 14:00
̶t̶h̶e̶ ̶p̶r̶o̶b̶l̶e̶m̶ ̶o̶f̶ ̶s̶y̶b̶i̶l resist̶e̶n̶c̶e̶ ̶i̶s̶ ̶n̶o̶t̶ ̶a̶s̶k̶i̶ng peo̶p̶le t̶o ̶p̶r̶o̶v̶e̶ ̶w̶h̶o̶ ̶t̶h̶ey are̶;̶ ̶j̶u̶st ̶t̶hat̶ ̶t̶h̶e̶y̶ ̶a̶r̶e a un̶i̶q̶u̶e̶ ̶h̶uman̶ ̶i̶n̶ a̶ ̶s̶e̶t̶.  okay fine


### 2024-03-14

**bridge-bot** 18:28
<hwwang> Is it up?

**bridge-bot** 18:29
<hwwang> Oh it is! Thank you @bleesherman @pjickling 🙏


### 2024-03-28

**hsiaowei** 04:02
hello bridge


### 2024-04-08

**0xevan** 14:08
So...next steps for peerdas? 😅


### 2024-04-11

**0xevan** 01:37
https://twitter.com/Codex_storage/status/1772684951244382688?t=EqKNJh5Xj2CmGiDD9uFQ4A&s=19


### 2024-04-19

**sauliusgrigaitis** 06:51
Just wanted to reiterate on TG discussion. It was proposed to include unavailable (`is_data_available` false) blocks in FC. The current spec has two similar places - blocks with not yet validated payload are added to FC, such blocks are optimistic, however, if the head is optimistic - no validator duties are allowed. In this case, it's not possible to not add blocks with not yet validated payload, because CL FC needs to drive EL. But this problem is solved by refusing validator duties if the head is optimistic. The second place is where blocks are added to FC only when `is_data_available` is true. So this PeerDAS proposal to include unavailable blobs contradicts the current approach. My understanding always was that it's not secure to include unavailable blocks because those blocks can become permanently unavailable and votes of such blocks can't be counted. AFAIK all the implementations do not recalculate weights on `get_head` (it's very expensive in current implementations). So either all implementations need to start recalculating weights `get_head`, either unavailable blobs can't be included in FC if counting votes of unavailable blobs are considered insecure (that's how it is according to the current spec). If it's no longer considered unsecure, then we need to start to include unavailable blocks in Deneb.

**bridge-bot** 06:56
<fradamt> > if counting votes of unavailable blobs are considered insecure (that's how it is according to the current spec)

I don't think it is insecure. An adversary gets no advantage because they could cast their own votes for an available block on the same fork, and honest participants never vote for unavailable blocks (in 4844 at least), so if there are honest votes for a block which *appears* to be unvailable, it is actually the case that it is available.

> If it's no longer considered unsecure, then we need to start to include unavailable blocks in Deneb.

That said, I don't see why we should change how things work in Deneb. I am only proposing that we change how things work once we get to PeerDAS. Both solutions are fine for Deneb as far as I know.

**sauliusgrigaitis** 07:00
We should change because now we have an artificial delay because block waits until the last blob arrives. It it's not considered unsecure, then I don't see why we can't use it in Deneb in order to further prove that this approach works.

**sauliusgrigaitis** 07:11
hmm... seems you raised some FC security concerns previously 🙂 https://ethresear.ch/t/from-4844-to-danksharding-a-path-to-scaling-ethereum-da/18046#possible-fork-choice-attack-vectors-9

**sauliusgrigaitis** 07:12
I'm wondering was there a proper security analysis of this issue (counting votes of unavailable blocks).

**bridge-bot** 07:24
<fradamt> I think these issues are entirely solved by not having too low of a `CUSTODY_REQUIREMENT` though 😊 (re @DataAvailabilitySampling_bot: <sauliusgrigaitis> hmm... seems you raised some FC security concerns previously 🙂 https://ethresear.ch/t/from-4844-to-danksharding-a-path-to-scaling-ethereum-da/18046#possible-fork-choice-attack-vectors-9)

**sauliusgrigaitis** 07:32
I see, do you propose to do validator duties on a head that has unavailable children?

**potuz** 09:12
<@520034910149410861> how are you planning on filtering branches in FC? I faced the same problem for ILs in ePBS where I'm allowing blocks to be inserted even without an available IL. The options were to filter them directly at filter block tree or later at get head. I understand that there are in theory situations where a block with an available IL/data can become head even with an unavailable one as parent but I ruled them out all with (block, slot) voting. Thus I found that the simplest is to just not filter anything and modify get_head to give you the latest ancestor with available data

**bridge-bot** 12:56
<fradamt> I think this is dangerous, because if somehow (e.g. asynchrony) an unavailable block gets more than one committee worth of weight advantage, as far as I can tell there will be a deadlock. If B is the last available ancestor of this unavailable block, each proposer will extend B and get everyone to vote for its block, but this won't be enough to close the gap with the unavailable block. Basically everyone will keep trying to fork out the unavailable block but fail, and the head of the chain will always go back to B.

**bridge-bot** 12:59
<fradamt> On the other hand, what I am proposing is that you would follow the heaviest available subtree extending B. As soon as someone attempts to fork out the unavailable block (which they will, because it is not output as the head of the chain, but B is), they succeed in doing so (unless the unavailable block is meanwhile made available, at which point this is just a kind of ex-ante reorg)

**sauliusgrigaitis** 12:59
Isn't this similar to yesterday discussed attack?
[attachment: Screenshot_from_2024-04-19_15-58-38.png]

**bridge-bot** 13:02
<fradamt> Yes. This does not work with what I am proposing though, because it effectively ignores the red branch, *except for counting its votes on the available ancestors* (1,2,3)

**bridge-bot** 13:03
<fradamt> Another way to think about it is that it is equivalent to not importing (you completely ignore the red blocks) and counting votes for unavailable blocks as votes for their latest available ancestor

**bridge-bot** 13:05
<cskiraly> Those who have voted on those unavailable blocks have seen 1, 2, 3 as available, right? (and also the red ones, but this is not important now). So to me it makes sense to count their vote on them, just as <@520034910149410861> is suggesting.

**bridge-bot** 13:06
<fradamt> Yes, if they are honestly following the protocol. But anyway you only count those votes for 1,2,3 if you yourself see 1,2,3 as available

**bridge-bot** 13:09
<cskiraly> exactly.

**sauliusgrigaitis** 13:10
I need to think more, but in general, I don't like the fact that you are following not the actual heaviest subtree (in the picture it's the red chain, and the correct available chain would be only 1,2,3), but you decide to follow a different chain, which is not the heaviest.

**bridge-bot** 13:11
<fradamt> that's what you would also do if you didn't import the red blocks at all

**sauliusgrigaitis** 13:11
this example was a very basic

**sauliusgrigaitis** 13:11
[attachment: Screenshot_from_2024-04-19_16-11-21.png]

**sauliusgrigaitis** 13:11
this is also basic, but you can see how the fun starts

**sauliusgrigaitis** 13:12
I gues you can also do bouncing with unavailable blocks

**sauliusgrigaitis** 13:12
(at least a short bounding)

**bridge-bot** 13:12
<fradamt> (something worth pointing out is that we for sure will need to change how `is_data_available` is used, even though this might not be the chosen solution. Right now we just wouldn't handle the situation where `is_data_available` flips from true to false, because we would already have imported the block)

**bridge-bot** 13:16
<cskiraly> It is not that easy to make blocks unavailable and available at the same time. At least, in the 2D case with in-network repair, we are heavily amplifying availability.
On flipping from true to false: I'm not even sure I know what that means. Is that based on the current definition of  `is_data_available`?

**bridge-bot** 13:17
<fradamt> With a trailing fork-choice, you can initially see something as available and then after k slots require sampling to be completed, but it fails

**sauliusgrigaitis** 13:17
adversary will just vote on the unavailable blocks - that's easy, for the rest it will not be available

**bridge-bot** 13:18
<fradamt> that's quite different, because it's completely equivalent to a withheld block

**bridge-bot** 13:18
<fradamt> adding it to your fork-choice tree but ignoring it when running the fork-choice does not give the adversary any more power

**bridge-bot** 13:19
<fradamt> One way to think about it is that today we already have attacks with unavailable blocks, i.e., withheld blocks, and that what changes here is the introduction of partially unavailable ones, which are seen as available by some but not all. The comparison is:
-  Just like withheld blocks, they can be revealed (made fully available) after an honest proposal, with the goal of making honest attesters vote against it. E.g. B is unavailable/withheld, honest proposer fails to extend it, B is made available, honest attesters now vote for B instead of the honest proposal
- Unlike withheld blocks, they can accrue some votes from honest validators (those which see them as available). Importantly, we want to set the custody requirement to bound these votes. 
- Unlike withheld blocks, the proposer can see them as available while others don't, though it should be rare unless the proposer is targeted. This is a bit more problematic

**bridge-bot** 13:24
<cskiraly> that's if the "custody as sampling" (you had a good name for this, which doesn't come to my mind now) part is too weak. If it is strong enough, with enough columns (large  CUSTODY_REQUIREMENT), and fully randomized (enough bits used in the assignment function), you can only have a few nodes that are in true state if the block is actually not available. If instead it is actually available, I think a node should increase its sampling efforts to see it. The trailing fork-choice should give you time to do that. (re @fradamt: With a trailing fork-choice, you can initially see something as available and then after k slots require sampling to be completed, but it fails)

**bridge-bot** 13:34
<cskiraly> The sampling ReqResp we proposed with the initial timeout and then going after missing segments should give you plenty of time to find what's already out. The problem is that in the 1D case we don't have repair, so if you happen to sample columns that are actually not there, your sampling will fail.

**bridge-bot** 13:34
<fradamt> Sure (and that's why I keep saying we should have a reasonably high custody requirement), but it is still possible for a certain percentage of nodes (not even that low tbh, if the attack is targeted) to go from `is_data_available` being true to false. Even if it's not that many nodes, it still needs to be dealt with somehow. (re @cskiraly: that's if the "custody as sampling" (you had a good name for this, which doesn't come to my mind now) part is too weak. If it is strong enough, with enough columns (large  CUSTODY_REQUIREMENT), and fully randomized (enough bits used in the assignment function), you can only have a few nodes that are in true state if the block is actually not available. If instead it is actually available, I think a node should increase its sampling efforts to see it. The trailing fork-choice should give you time to do that.)

**bridge-bot** 13:36
<cskiraly> yeah, agree. Those nodes should somehow live-on. Might be naive, but maybe there's a case where you should stop voting until you see a clearer picture. (re @fradamt: Sure (and that's why I keep saying we should have a reasonably high custody requirement), but it is still possible for a certain percentage of nodes (not even that low tbh, if the attack is targeted) to go from is_data_available being true to false. Even if it's not that many nodes, it still needs to be dealt with somehow.)

**bridge-bot** 13:46
<cskiraly> The underlying issue I see is that we try to compress the two types of sampling into one `is_data_available` function, at least if I understand it correctly. I don't think we can easily hide that detail <custody_ready:F/T, sampling finished:F/T> from the decision logic on top.

**bridge-bot** 13:55
<cskiraly> In the Deneb version, is_data_available does not have this "compression aspect". It gives a bool because it is actually a bool. all Blobs->T, otherwise->F.
Here instead we are evaluating two dimensions, and to make it worse, we are pretending for some time that the sampling dimension is True, just to figure out later, in some cases, that it is actually False.

**potuz** 14:07
Yeah I get it that filtering at the filter level is safer however
1) In my situation I already have (block, slot) in place so an unavailable block cannot get 1 committee advantage (I think for that to happen the attacker needs to split the view amongh contending available branches and concentrate his power on the unavailable one, and even there I couldn' t come up with an attack that gives > 1 committee to the unavailable one). 
2) If I were to go with the filtering, the easiest would be in the loop for `get_head`  in which you choose your children and get the heaviest weight. I can filter out in that loop to consider only available children. But in this case a validator that has an unavailable IL (I'm concentrated in ILs vs blobs for a little bit) will deadlock until it recovers the IL from somewhere. 

I suppose  here is where ILs and Blobs are different: Are we OK to let the chain advance with gaps on ILs? (we have a guarantee that the ILs are indeed available if payload passed validation) 

On the other hand we are not OK to continue at all if a data blob is not available, so it's fine for this validator to be deadlocked until it finds the data somewhere. 

If the two statements above are OK, then I think my solution for ILs is the right one (filtering at the loop in `get_head`  will deadlock a validator for no reason) and  I would instead only filter when getting the children in `get_head`  for DA, does this sound right?

**bridge-bot** 15:16
<nashatyrev_a> BTW, don't we want to add a req/resp 'long polling' method like: 
```
poll_data_column_sidecar_ids(slot: Slot, column_indices:List[ColumnIndex]) -> List[DataColumnIdentifier]```

It may help to avoid receiving duplicate samples while sampling

**bridge-bot** 15:39
<cskiraly> Our proposal to avoid duplicates was to add an explicit timeout, and avoid requesting the same column many times in parallel , preferably requesting columns (later samples) one-by-one from different nodes. That mostly avoids duplicates, except when there are large network delays, or when you request it intentionally to intensify your search for some specific columns (re @nashatyrev_a: BTW, don't we want to add a req/resp 'long polling' method like: 
poll_data_column_sidecar_ids(slot: Slot, column_indices:List[ColumnIndex]) -> List[DataColumnIdentifier]
It may help to avoid receiving duplicate samples while sampling)

**bridge-bot** 15:50
<cskiraly> What you do in code is basically to map required column ids to candidates, and pick one for each. (If you don't have candidates, you should search and connect, which is another topic). You then basically go through the candidates with appropriate timeouts, starting with a long (say 4s) one, and then speeding up (this can also be triggered by seeing some attestations, or by receiving custodied columns), thus avoiding duplicates.
Eventually, one can also make some parallel requests when desperately needing some column (sample).

**bridge-bot** 16:12
<nashatyrev_a> IMHO polling several peers for IDs in parallel would be more reliable solution. 
In a happy case your solution would have smaller latency (by 1 RRT), however if there are delays in a subnet then finding a sample by requesting peers one by one with timeout may result in significant sampling lags (re @cskiraly: What you do in code is basically to map required column ids to candidates, and pick one for each. (If you don't have candidates, you should search and connect, which is another topic). You then basically go through the candidates with appropriate timeouts, starting with a long (say 4s) one, and then speeding up (this can also be triggered by seeing some attestations, or by receiving custodied columns), thus avoiding duplicates.
Eventually, one can also make some parallel requests when desperately needing some column (sample).)

**bridge-bot** 16:14
<nashatyrev_a> BTW one could utilize a combined approach: request a full sample from one peer and identifiers from others. 
This looks pretty similar to what Gossip is doing (re @nashatyrev_a: IMHO polling several peers for IDs in parallel would be more reliable solution. 
In a happy case your solution would have smaller latency (by 1 RRT), however if there are delays in a subnet then finding a sample by requesting peers one by one with timeout may result in significant sampling lags)

**bridge-bot** 16:44
<cskiraly> Yeah, collecting HAVE information is important. In my version we do that with usual IHAVEs, plus by piggybacking HAVE information on Resp messages. Note that HAVEs are very cheap, in case of 1D they are just 128 bits for a specific block. Basically free to piggyback if there is some message anyway.

When sampling columns, explicitly requesting HAVE info in advance might make sense because of the huge difference in size between data and the HAVE info. I see your point on that. I'm always starting with the 2D segment level sampling in mind. 
What is not clear to me is the timing of requesting the identifiers (the HAVE info). We do the timeout based request explicitly to free ourselves from having to decide a timing on receiver side without info on the state of others, reaching almost minimum delay on the happy path in most cases. This is because most of your peers will receive close in time to each other due to the exponential nature of the GS distribution. At the same time, we add the sequential logic to bound duplicates and still stay in delay bounds if we are not on the happy path.

For columns, the combined approach you mention might worth doing. Although it is not clear to me when would you send out the request for IDs, and what's the response logic on that. Do I respond immediately with what I have? Do I wait for at least one to be received, and then respond? etc.

**bridge-bot** 16:52
<cskiraly> Obviously, you would follow the sequential logic only until you are blind. Once you have HAVE info from peers, you can Req from nodes that claimed have the column (hoping to receive a response, so still setting some receiver-side timeout).

**bridge-bot** 17:09
<cskiraly> The delay advantage in the happy case comes from the reactive nature of the Req with a timeout. It is not the round trip time, but the fact that we don't have to time the request. I think you can also do something similar with the ID request, but it becomes a bit more convoluted. Since columns are large, you can do it e.g. in a "keep me up to date" fashion, sending a Resp every time a new column was received from the requested IDs. Might make sense since columns are large. This is kind of a subscribe to notification.

The basic assumption in our method is that you are OK with a bounded delay on the unhappy path, which allows you to cycle through many peers that are supposed to have the sample anyway. You can spend a few seconds before escalating your search, and even then, you don't want to overreact, because the block might actually be unavailable and become irrelevant. (re @nashatyrev_a: IMHO polling several peers for IDs in parallel would be more reliable solution. 
In a happy case your solution would have smaller latency (by 1 RRT), however if there are delays in a subnet then finding a sample by requesting peers one by one with timeout may result in significant sampling lags)

**bridge-bot** 17:21
<cskiraly> You could also base your effort on your needs.
- Do I have to attest on it? spend more effort upfront, risking duplicates.
- Do I only need its availability for attestations in later slots? allow more delay.
- Am I just a full node with no attestation duties? allow more delay.
etc.

**bridge-bot** 18:29
<cskiraly> A few more things:
- in our version, we also wanted to avoid sending the explicit list to limit exposure of your sample to a single node (would simplify attacks). Hence, the decision to prefer asking for individual columns(segments). 
- if you were thinking of a request with an instant reply, since the whole info is anyway just 128 bits (one bit per column), you can also avoid sending the interest list. Just ask for the bitmap, without exposing the list of columns you are really interested in.


### 2024-04-22

**bridge-bot** 11:51
<nashatyrev_a> I would prefer HAVEs to contain full `DataColumnIdentifier` to make sure a peer has the exact column and must respond to a subsequent `data_column_sidecars_by_root` request. It would still be neglected amount of traffic from my perspective.

**bridge-bot** 12:06
<nashatyrev_a> I believe a sampler may request HAVEs as soon as the beginning of a slot. If he needs a better security he may request excessive/all column indexes. 

With respect to req/resp interactions I think there are several possible approaches (I believe you have mentioned them already): 
- Long polling: just a single method which keeps a stream opened until all the requested HAVEs are responded or until a timeout. This is a new req/resp approach so may require some extra engineering/testing efforts 
- Subscribe/notify: there are 2 (one-way) methods: sampler subscribes to slot+indexes, custody notifies the subscriber with HAVEs whenever a new column is received. No timeouts are needed here IMO (re @cskiraly: Yeah, collecting HAVE information is important. In my version we do that with usual IHAVEs, plus by piggybacking HAVE information on Resp messages. Note that HAVEs are very cheap, in case of 1D they are just 128 bits for a specific block. Basically free to piggyback if there is some message anyway.

When sampling columns, explicitly requesting HAVE info in advance might make sense because of the huge difference in size between data and the HAVE info. I see your point on that. I'm always starting with the 2D segment level sampling in mind. 
What is not clear to me is the timing of requesting the identifiers (the HAVE info). We do the timeout based request explicitly to free ourselves from having to decide a timing on receiver side without info on the state of others, reaching almost minimum delay on the happy path in most cases. This is because most of your peers will receive close in time to each other due to the exponential nature of the GS distribution. At the same time, we add the sequential logic to bound duplicates and still stay in delay bounds if we are not on the happy path.

For columns, the combined approach you mention might worth doing. Although it is not clear to me when would you send out t <clipped message>


### 2024-05-02

**fradamt** 17:19
Something we were wondering with <@415548822983278593> is whether PeerDAS should have *per validator* custody from the first iteration. Is there any reason not to? We can keep the publicly computable custody, with a value chosen to provide a backbone of long-lived subscriptions for the subnets and enough "data density" for peer sampling. What we don't need is extra public custody for the purpose of pre-sampling guarantees. Since it is only useful for voting, we can make this extra-custody be per-validator

**fradamt** 17:20
This also has the benefit of "social attributability" of availability failures (if something unavailable is finalized it is possible to determine whose fault it is)

**bridge-bot** 17:30
<hwwang> Hi!

Based on the discussion with @jimmygchen, @nishantd, and <@520034910149410861> on DMs, I tried to break down and simplify the peerdas milestones for interop / 1st devenet
https://notes.ethereum.org/@ethpandaops/peerdas-devnet-0

M1-M3 should be simple.

M4 includes a need of adding `DataColumnSidecarsByRange` to the specs. I suppose some client teams already have it from the client end?

M5, we proposed a simplified version of `is_data_available`. It would be determined by “if I can download all my custody columns”. We should talk more about it onsite, but for now, we try to focus on sampling and interoperability.

Let me know if it make sense to you or not!


### 2024-05-03

**bridge-bot** 12:57
<nashatyrev_a> Does it make sense to set `CUSTODY_REQUIREMENT = 64` for the initial milestones to abstract over discovering/peering difficulties (with this value all peers are equally subscribe/custody all the columns)?

**bridge-bot** 13:23
<fradamt> Seems reasonable to me. Just making sure that the transition from blob distribution to data column sidecar distribution works seems like a good starting point


### 2024-05-06

**bridge-bot** 03:28
<jimmygchen> Alternative to consider: we could run some supernodes on the devnet, so there are always some peers to sample from. This would also allow us to test peer selection using the advertised ENR `custody_subnet_count` field (i.e. there exists some regular nodes that only custody min requirements) (re @nashatyrev_a: Does it make sense to set CUSTODY_REQUIREMENT = 64 for the initial milestones to abstract over discovering/peering difficulties (with this value all peers are equally subscribe/custody all the columns)?)


### 2024-05-07

**bridge-bot** 15:41
<fradamt> Wrote this document with Luca and Roberto to discuss some of the fork-choice related challenges of DAS: https://notes.ethereum.org/@fradamt/das-fork-choice
In particular, the first attack (a stronger ex-ante reorg) shows the need for a sufficiently high custody if we use the trailing fork-choice, while the second attack relies on being able to trick proposers into thinking that unavailable blocks are available, and is quite annoying because it doesn't require controlling a lot of stake. 
We discuss using the (block, slot) fork-choice to improve things and talk about a concrete spec modification, including a backoff scheme, but ultimately this still does not completely eliminates the problems, just makes the attacks more difficult

**potuz** 15:52
Ahh crap I wrote in the wrong channel

**potuz** 15:53
<@520034910149410861> just browsed this https://notes.ethereum.org/@fradamt/das-fork-choice, if you do go with (block, slot) or simiilar, could you please review the implementation for epbs that already has a (block, slot, payload_present) voting system? we are implementing that one, have that python version out and will soon open a PR to prysm to implemennt the Go version

**potuz** 15:54
I will review your proposal there to see if it's imcompatible with what I have, I would want to agree on incompatibilities early on so as to not be in a 7547+3074 situation again


### 2024-05-08

**emhane** 18:20
how about taking the randao from the most recent block, to hash the sample ID, and then making the nodes closest to the `h(randao, sample ID)` store the sample. it would take away the head start for malicious actors to generate node IDs similar to the sample ID.


### 2024-05-21

**fradamt** 11:05
I wrote a summary of some of the PeerDAS design decisions discussed at the interop, which imo really simplify it and derisk it: https://notes.ethereum.org/@fradamt/peer-das-design-interop

<@486477492434239488> this might be helpful to see the before and after, at least from a high level design perspective

**nishant0** 12:07
<@520034910149410861> Could you provide general access to the doc ? i can't access it

**leobago** 12:08
403

**fradamt** 12:28
it's open now


### 2024-05-28

**jimmygchen** 13:27
Great summary <@520034910149410861> 🙏 

I'm a bit more convinced now on the benefits of validator custody than before - I didn't really think reducing full node bandwidth is critical, however having large validators run supernodes is really appealing because it could significantly improve the network resiliency - although these nodes would have to up their hardware spec and bandwidth quite significantly to avoid delays in importing blocks and voting.

One thing that's unclear to me is the trailing fork choice section vs the last section on requiring peer sampling for justification. My read on this is that the former suggests we require sampling on older slots for attestation, while the latter suggests that we don't use it for attestation and only consider sampling results during justification. I'm guessing you're considering various options here, and I'd like to figure out what would be a sensible implementation for the initial implementation on mainnet. 

In terms of subnet count (64 vs 128), what are your thoughts on this - would finding and maintaining peers across all subnets be more difficult with more subnets? (might be worth some experiment too)

It sounds like the next devnet would mostly be network parameters changes + peer sampling for justification (and maybe increase blob count). It may be worth starting devnet-1 with sufficient number of supernodes. devnet-0 died as most nodes forked, and I suspect this may be caused by nodes not able to retrieve their custody columns from peers (just a guess without any evidence though, unfortunately we didn't check the logs in time and they're gone) so they ended up having different views of the chain.

**fradamt** 13:40
I have written another doc that’s more focused on the role of peer sampling in the fork-choice specifically 🙂 
https://hackmd.io/@fradamt/peerdas-fc2
TLDR: I suggest to use peer sampling to gate importing of new justifications, which both solves the issue of security of transaction confirmation for full nodes (you won’t consider something finalized if peer sampling fails, as you won’t even import any block that justifies it) and the issue of having attesters  locked on an unavailable chain in case of a supermajority attack. Also suggest to use peer sampling to filter out blocks from current epoch - 2 for a reason related to this supermajority attack case. Basically yes, we do have a trailing fork-choice instead of not having peer sampling in the fork-choice at all, but the trailing period is very long (a few minutes) and hopefully we can make it robust in that timescale 

Everything is condensed in this PR: https://github.com/ethereum/consensus-specs/pull/3779.

**fradamt** 13:44
In terms of subnet count, I would say (and Dankrad and the codex team have expressed agreement on this point at the interop) to just try out 128 and see if any issues arise?

**terencechain** 19:47
Hi <@520034910149410861> , is the latest thinking on fork choice changes reflected in https://hackmd.io/@fradamt/peerdas-fc2? I've been studying PeerDas fork choice and plan to create a comparison document with ePBS fork choice. I reviewed https://notes.ethereum.org/P1iDee8lTwyAtHpZwd8LMw?view, but it seems the second version supersedes the (block, slot) and backoff scheme components, which are much easier to reason about. The backoff scheme in fc1 won't be compatible with ePBS, I was a little relieved to see that go away so I dont have to write about it. cc <@755590043632140352>

**fradamt** 19:49
Yeah that's the latest document. I have convinced myself that for now there might not be a good enough reason to use variants of the (block, slot) fork-choice

**potuz** 20:13
Why do you think the backoff component is not compatible with ePBS?

**terencechain** 21:56
Why do you think the backoff component


### 2024-06-03

**hsiaowei** 10:23
Hi! To keep the momentum of PeerDAS R&D, I suggest we hold the first PeerDAS breakout session next week.

Given the locations of PeerDAS implementors, I propose we start at a time that is friendly for our Oceania devs, such as  UTC 10am.  (🥹)

Give a 👍 if you'd like to join?

**bridge-bot** 10:27
<hwwang> @bleesherman it seems the bridge bot (@DataAvailabilitySampling_bot) is broken and the bot didn’t push message to Telegram. Could you help take a look? 🙏

**bridge-bot** 10:28
<hwwang> [cross-posting for Telegram side]

Hi! To keep the momentum of PeerDAS R&D, I suggest we hold the first PeerDAS breakout session next week.

Given the locations of PeerDAS implementors, I propose we start at a time that is friendly for our Oceania devs, such as UTC 10am.  (🥹)

Give a 👍 if you'd like to join?

**jimmygchen** 11:53
PeerDAS proposer bandwidth problem

**paulj** 13:37
Bridge is up again after a bad gateway error

**hsiaowei** 13:38
Thank you <@86976728848687104> 🙏🙏

**hsiaowei** 16:28
PeerDAS breakout time survey (please vote on Discord side). UTC 10am.

1. June 10 (Mon)
2. June 11 (Tue)
3. June 12 (Wed)
4. June 13 (Thur)


### 2024-06-04

**hsiaowei** 15:36
Thank y'all! The first PeerDAS breakout will be on June 11th (Tue) at UTC 10 am: https://github.com/ethereum/pm/issues/1059


### 2024-06-11

**cskiraly** 09:03
I have created a PR to improve the description of on-the-fly repair and related cross-seeding based on what we've discussed during the interop. Here it is https://github.com/ethereum/consensus-specs/pull/3794

**hsiaowei** 16:15
Resource of today's call:
- Minutes: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit
- Video: https://www.youtube.com/watch?v=P86Dr9ABGeg

We also scheduled the next call on June 25th at the same time (fortnightly): https://github.com/ethereum/pm/issues/1070


### 2024-06-12

**abcoathup** 02:23
Can you create a short summary of the call?

I have created a wiki post (that you should be able to edit) for breakout #1
https://ethereum-magicians.org/t/peerdas-breakout-1/20275
This is in the style of **ACD Proposal 2: Breakout Room Templates** https://ethereum-magicians.org/t/allcoredevs-network-upgrade-ethmagicians-process-improvements/20157


### 2024-06-25

**hsiaowei** 09:16
sorry...

**cskiraly** 09:55
Regarding the question of "what if nodes change their address and thus custody allocation on a restart", we made some back of the envelope calculations. Here they are:

Total **amount of data per column in custody**:
     18 days * slots/day * avg(blobs/slot) *  columnsize = 18 * 7200 * 3 * (128KB / 64) = 777,600 ~= **0.75 GB**

At minimum custody, this means
        Full node: 0.75 GB * 4 = 3 GB
        Validator node: 0.75 GB * 6 = 4.5 GB

Average number of **intersecting columns **after new assignment:
      approx. 4/128 * 4 = **0.125 columns** , which means 0.75 GB * 0.125 ~= 90 MB

  - Serving data: Intersecting columns become part of the topic mesh, but it would need external trigger to be pushed because default gossipsub time window is much smaller. 

  - Probability distribution of intersecting columns (how many nodes will be seeding a given column after a full reshuffle)
    TBD

**Non-intersecting columns**: 3 GB - 90 MB … is still almost 3 GB 🙂

- This is both the amount of data a **node should download** to backfill, and the **amount of data it could serve if we make it possible**

- Serving data: Custody data is not lost, non-intersecting columns are still there, but in nodes that are not anymore subscribed to those columns.

- Should these nodes advertise this, and if so, how?
  - Gossip IHAVEs (on heartbeat or expedited) are limited to much smaller time window by default.
  - if we advertise it explicitly, we basically nullify the "privacy advantage" of changing the peer ID

**hsiaowei** 13:20
PeerDAS Breakout Room #2 resources
* Video: https://youtu.be/5U79hZOH4Uw
* Meeting notes: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing (Thank <@466006586477772831> for helping with notes!)

More follow up discussions are in  <#1252403418941624532>


### 2024-07-03

**popef** 09:22
I have a significant change to PeerDAS https://github.com/ethereum/consensus-specs/pull/3832


### 2024-07-09

**hsiaowei** 14:16
PeerDAS Breakout Room #3 resources

Video: https://www.youtube.com/watch?v=kr356fArKbI
Meeting notes: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing (Thank <@466006586477772831>  again for helping with notes!)

Key items:
- `devnet-1` has many forks that would be hard to recover. See the meeting notes for the issues)
- **ACTION: relaunch `devnet-2` by the end of the week with all the client fixes.**
- Please review "Decouple network subnets from das-core" PR (a potential `devnet-3` update): https://github.com/ethereum/consensus-specs/pull/3832
- Teams want to include https://github.com/ethereum/consensus-specs/pull/3800 into Pectra so that PeerDAS can be a pure network update (not hard fork).


### 2024-07-11

**jimmygchen** 02:11
There were some mentions of collecting metrics on the last call. Here are some basic local testing metrics comparing supernode and full node bandwidth on a small network for anyone interested:
https://hackmd.io/MiPD4ZJhQ8qFH1qnZcwKxQ#Network

**kevaundray** 07:51
Thanks Jimmy!

**kevaundray** 08:10
- > A PeerDAS full node is much lighter in terms of bandwidth usage as shown below

Do you know roughly what the reduction is here? ie 2x or 4x

- Is there a way to simulate poor connection on these devnets/local testnets? 

- From this (although not conclusive), it seems that the network bandwidth between a super node and a full node is about 10x for a small network


### 2024-07-12

**jimmygchen** 00:47
> - Is there a way to simulate poor connection on these devnets/local testnets?
I'm not sure if Kurtosis supports this out of the box, maybe <@412614104222531604> knows? But given that we're using Docker, we could configure the `qdisc` to simulate network latency using `tc`. (https://medium.com/@kazushi/simulate-high-latency-network-using-docker-containerand-tc-commands-a3e503ea4307) 

> From this (although not conclusive), it seems that the network bandwidth between a super node and a full node is about 10x for a small network
Yep would be interesting to see a larger network though. Also this was tested under "perfect" network condition, which means there's little extra block lookup / range sync activity. I suspect there would be more rpc requests to supernodes on a bigger and more realistic network, which could make this gap even bigger.

**jimmygchen** 00:50
> Do you know roughly what the reduction is here? ie 2x or 4x

Roughly I think a Deneb full node would consume half the bandwidth for blobs compared to PeerDAS supernode, so *based on this setup*, a deneb full node is estimated to consumex roughly 4-5x more bandwidth than a peerdas full node (with no validators attached)

**samcm** 00:50
Kurtosis itself can't do it, but it's possible to hook Kurtosis up to a Kubernetes cluster and simulate chaos there. There's a tool called `attacknet` which is the missing piece 😄

https://ethpandaops.io/posts/attacknet-introduction


### 2024-07-15

**fradamt** 15:20
Fwiw, 10x is also roughly what napkin math gives for those parameters

**fradamt** 15:22
Would be interesting to see what the breakdown is between bandwidth used for sampling and for distribution. In principle it should be about a 20-80 split


### 2024-07-18

**dmitriishmatko** 21:02
I hope it's the right channel for the question
I have the issue with consensus tests:
I don't understand this test format
https://github.com/ethereum/consensus-specs/blob/dev/tests/formats/kzg_7594/recover_cells_and_kzg_proofs.md
first of all it includes `proofs` which are not included in format description
and second, there are tests which should fail because of these proofs but I don't understand how could I check this without commitments

**jtraglia** 21:11
Hey <@425907307621122049> thanks for pointing this out. The sentence at the top is out of date. It only takes cells now, not cells & proofs. But the format itself is correct. It looks like the consensus-spec tests haven't been updated for a while (over a month) and no longer match the spec. The new spec tests do not include proofs.

**jtraglia** 21:12
For example:
https://github.com/ethereum/consensus-specs/blob/233129122bd289316f9aa5afbeefa25392618aa5/tests/generators/kzg_7594/main.py#L528-L534

**dmitriishmatko** 21:12
so format description is correct
I don't need to try to fix my runner for alpha.3
updated tests (alpha.4 or whatever) will be good

**jtraglia** 21:16
Agreed. Tag <@415109946682769408>.


### 2024-07-19

**sibkatya** 09:06
Hi <@466006586477772831> I am working on PeerDAS metrics. Can't see them in the prometheus while running kurtosis. I tried to build an image from DAS branch locally but it didn't help. What could be the issue with them? Maybe I am doing smth wrong. For example, I am looking for `data_availability_reconstructed_columns_total` but don't have it in the list. Though I see it in the code
[attachment: Screenshot_2024-07-19_at_11.59.38.png]

**jimmygchen** 09:27
Hi, are you running a super node? Only super nodes do reconstructions at the moment.

**sibkatya** 09:42
I guess so) How to detect it? Is it a specific param in the Kurtosis?

**jimmygchen** 09:45
https://discord.com/channels/595666850260713488/1252403418941624532/1262336157640032286

The config here contains the supernode flags for all clients. The node will have to subscribe to all data column subnets.

**sibkatya** 15:16
Finally it works 🫡  Thanks. ~~Watching~~ Monitoring you 😁


### 2024-07-22

**jimmygchen** 07:25
Breakout call tomorrow - please comment if you have anything to add to the agenda 🙏 
https://github.com/ethereum/pm/issues/1103


### 2024-07-23

**jimmygchen** 11:11
PeerDAS Breakout Room #4 resources

Video: recorded and will be uploaded later
Meeting notes: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing

Key items:
- Teams are mostly focused on client stability, optimisation and refactoring
- `devnet-1` was shutdown last week and `devnet-2` hasn't been scheduled yet as teams are focused on improving stability and refactoring.
- Teams noted the following changes for the next devnet launch
  - MetaDataV3 rpc query with custody subnet count
  - Clients to make sure initial syncing work and nodes can serve data column rpc methods reliably
  - Delay blob spamming to a few epochs after genesis


### 2024-07-25

**.fjl** 08:44
<@520034910149410861> <@964433541813375036> I looked into it after our meeting, and the formula to estimate the gossipsub data amount for relaying a message of size `S` is roughly `T = S*D + S*R`, where `D` is a protocol parameter of gossipsub, and `R` is the number of additional retransmissions generated by `IHAVE`/`IWANT` messages. We can determine `mean(R)` on a CL node by measurements.

**.fjl** 08:45
the default `D` is 6

**popef** 08:50
I thought you were talking about the overhead due to the high number of gossipsub topics.

**popef** 08:52
For the value `R`, ProbeLab received a grant to measure various GossipSub metrics in the mainnet. They published a series of ethresearch posts. https://www.notion.so/probelab/ProbeLab-GossipSub-Monitoring-Metrics-00f30152166a41d6a7e3facbbaf05287

**popef** 08:53
https://ethresear.ch/t/gossip-iwant-ihave-effectiveness-in-ethereums-gossipsusb-network/19686
https://ethresear.ch/t/number-duplicate-messages-in-ethereums-gossipsub-network/19921
are probably the ones to look at.

**.fjl** 09:00
I checked and it looks like R = 3 is a good estimate?

**popef** 09:01
From this post https://ethresear.ch/t/gossip-iwant-ihave-effectiveness-in-ethereums-gossipsusb-network/19686, the number of msg ids in IWANTs is low compared to the number of msg ids in IHAVEs, so I think `R` should be low as well.

**.fjl** 09:01
so let's assume 3 for now

**popef** 09:06
In Ethereum, `D` is 8. See https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md?plain=1#L240

**.fjl** 09:06
thanks!

**popef** 09:10
Where did you get 3? That seems high. Did you get it from https://ethresear.ch/t/number-duplicate-messages-in-ethereums-gossipsub-network/19921#expected-results-3 ? 
```
Study Description: Gossipsub’s design is inherently allowing for message duplicates. A brief model we develop shows that it’s normal to receive each message up to 3 extra times (as a duplicate). This excludes the gossip mechanism which propagates messages through the IHAVE/IWANT control message sequence.
```
It seems that you have only 3 duplicates even if the degree is 8 and this excludes the IHAVE/IWANT (which is `R`). I haven't read the blog post yet. I will do soon.

**.fjl** 09:13
So my understanding of gossipsub (from the perspective of a single node) is: the data will initially be published to `D` peers. Then the message ID will be published in heartbeat messages and requested for fetching by peers who have not received it. The number of these late transmissions is `R`.

**.fjl** 09:15
What they mean by 'duplicate' is the number of times the message is **received** by any single node.

**.fjl** 09:15
But I am trying to estimate the number of times the message will be **sent**.

**popef** 09:20
The expected number of times the message is **sent** should be the same as the expected number of times the message is **received**, right? because when you send, someone receives.

**.fjl** 09:22
yeah that's fair

**.fjl** 09:23
so that formula kind of computes the worst case.

**.fjl** 09:23
the initial publisher of the data likely will not get the benefit of deduplication, so they will need to transmit it more times than the average node

**.fjl** 09:31
anyway, so the whole point of trying to figure out this estimate, is that I was curious about the bandwidth requirements for DAS publishing of columns

**.fjl** 09:33
When <@415548822983278593> made that comparison "the load on a supernode in PeerDAS will be roughtly equal to that of a node handling a worst case block", I just felt like it should be explored more

**popef** 09:34
> so that formula kind of computes the worst case.
I don't think so. That looks like a normal average case.

**.fjl** 09:34
but then it doesn't match up with measurements at all

**.fjl** 09:35
(with `D = 8`)

**popef** 09:36
I'm not surprised with the number 3 because when the degree is D, on average you will receive D/2 copies and forward the message to another D/2 peers who will not send the messages back to you. So 3 is close to D/2=4

**popef** 09:36
(i'm reading how they come up with the number 3)

**.fjl** 09:36
yes.

**.fjl** 09:37
but when you are the initial node, you will send the message 8 times?

**.fjl** 09:37
isn't that what you are required to do?

**popef** 09:37
Yes

**.fjl** 09:37
so that is more than 3

**.fjl** 09:38
anyway

**.fjl** 09:38
I think we have a better understanding now.

**popef** 09:38
3 is the number of copies you will receive or send on average, not just the initial node.

**.fjl** 09:38
yes

**.fjl** 09:39
but I was curious to know the traffic requirement of the initial node, i.e. the block builder

**popef** 09:40
> anyway, so the whole point of trying to figure out this estimate, is that I was curious about the bandwidth requirements for DAS publishing of columns

What we usually do is to just do `D*S` and ignore the `R*S` part, because I think it's negligible.

**.fjl** 09:42
ok

**.fjl** 09:42
it is there though, and I am pretty sure `R > 1` on the initial node

**.fjl** 09:43
when the message size is large, it is not negligible

**popef** 09:44
The heartbeat interval is 0.7 second. See https://github.com/ethereum/consensus-specs/blob/dev/specs/phase0/p2p-interface.md?plain=1#L244.
If all the peers of the block builder receive the message in 0.7 second, `R` will be zero.

**.fjl** 09:44
let's maybe move onto another topic

**.fjl** 09:46
So in the call, there was this interesting question whether publishing shards of a message (i.e. columns) across 128 gossip subnets will have a higher overhead than publishing a single large message (i.e. block) within one subnet.

**.fjl** 09:46
It is true that the overhead is equal if we consider the message to be split up exactly.

**.fjl** 09:48
However, each message shard will have to be tagged with an identifier (slot number + hash), so there will be a bit of extra overhead per message.

**popef** 09:53
> So in the call, there was this interesting question whether publishing shards of a message (i.e. columns) across 128 gossip subnets will have a higher overhead than publishing a single large message (i.e. block) within one subnet.

We have done research on this already while doing EIP-4844. Of course, the overhead of the former is higher (which I think is negligible). The messages are certainly propagated faster in the former than the latter. That's why each blob in 4844 has a dedicated GossipSub topic and the blobs are not sent in a single topic. This PR https://github.com/ethereum/consensus-specs/pull/3244

**popef** 09:54
The intuition behind that is if you use multiple topics, you will have multiple paths to the entire network and can utilize the bandwidth better.

**popef** 09:54
The intuition is not 100% convincing, but we did the simulation to confirm that.

**.fjl** 09:57
Yeah it's a good result

**.fjl** 10:00
Another question

**.fjl** 10:00
The current PeerDAS proposal requires the block builder to publish columns to all subnets, right?

**.fjl** 10:01
So does this mean block building nodes must be supernodes?

**popef** 10:01
Yes

**.fjl** 10:01
But how can 'home stakers' (as they were referred in the meeting) even exist in that model?

**.fjl** 10:02
PBS is not implemented at this time

**.fjl** 10:02
So the only option for 'home stakers' will be signing blocks created by an external relay, such as mev-boost

**.fjl** 10:02
And they cannot even publish the block, just attest.

**popef** 10:03
That's what I think. Maybe someone else has a better answer, but I think that's the answer.

**.fjl** 10:04
I think the PeerDAS is not ready for inclusion in a fork, given these constraints.

**.fjl** 10:05
It seems rushed.

**popef** 10:08
I think the long-term vision is that eventually 'home stakers' cannot build the block otherwise it would be too hard to design the protocol.

**.fjl** 10:09
I understand

**.fjl** 10:10
Certainly, block building requires high resources. And PBS is being developed to allow decoupling building from the validator role. However, it is not yet decoupled.

**.fjl** 10:10
And feels a bit wrong to just raise the networking requirements so high for everyone.

**.fjl** 10:11
Anyway, I think it is too much of a philosophical discussion for this channel here.

**nishant0** 10:13
peerDAS doesn't change the current blob count though, so the the load on a proposer will be the same now as it will be with peerDAS to publish the respective columns. Block building can still be done locally

**popef** 10:14
We will increase the blob count in PeerDAS eventually. Otherwise, there is no point to do it.

**nishant0** 10:14
Yes that is a question of when we increase the blob count which is a separate concern from peerDAS

**popef** 10:15
I think before we launch PeerDAS, so the increase will be shipped with PeerDAS.

**nishant0** 10:18
Even if we increase to 4/8 it is still feasible for home stakers especially with michael's proposal to utilize the execution mempool

**popef** 10:18
I heard that the increase will be x4. Not sure about that.

**fradamt** 10:18
Imho we would want a bigger increase than from 3 to 4, at least by 2-4x

**fradamt** 10:19
What I mentioned was that this is the factor by which we can increase it while roughly keeping bandwidth consumption the same, if we do PeerDAS with only distribution and no sampling yet (say with custody = 16, 128 subnets)

**popef** 10:20
Yeah, we should go to the highest number while keeping the bandwidth consumption the same.

**fradamt** 10:21
It doesn't mean that this is what we have to do, but we have up to that much room when it comes to blob propagation. Of course that's not the case for block proposing, where all columns need to be published, but we are still not talking about crazy increases

**nishant0** 10:22
There are a few optimizations that can be done which would help a lot, this is one of them:
https://github.com/ethereum/execution-apis/pull/559

**.fjl** 10:22
For me it's also a question of networking.

**nishant0** 10:23
you could theoretically just publish the block with only the commitments for a home staker doing local building

**.fjl** 10:23
You need peers in all subnets to publish a block

**.fjl** 10:23
It's not inherently bad, just something to take note

**.fjl** 10:24
I think it kind of eats up the benefit of trying to optimize for subnet participation

**popef** 10:24
All nodes in PeerDAS need peers in all subnets, not just the block builder.

**.fjl** 10:24
Since any validator can be selected for block building, it kind of means all validators need to be in all subnets.

**.fjl** 10:25
But we were talking about trying to somehow optimize the subnet participation?

**.fjl** 10:25
Like, you guys had the idea to assign the subnets based on node ID, and possibly the validator address?

**nishant0** 10:25
By default you would have peers which are in all the column subnets, unless something is very wrong with discovery

**.fjl** 10:25
But what use is that when you have to participate in all subnets anyway?

**popef** 10:26
But someone has to send the blobs anyway

**nishant0** 10:26
you don't participate in it, just publish the message in that subnet

**.fjl** 10:26
ahh so you wouldn't be forwarding?

**nishant0** 10:26
yeah a supernode would reconstruct the columns from all the blobs

**nishant0** 10:27
no, just publishing it

**nishant0** 10:27
its the same for attestation subnets currently

**.fjl** 10:27
isn't it a bit like breaching protocol? does gossipsub allow for such participation?

**popef** 10:28
Yes, it's called fan-out

**nishant0** 10:28
gossipsub does allow for this to happen

**nishant0** 10:29
you don't have to be in that peer's mesh in order to send them a message

**.fjl** 10:30
ok

**nishant0** 10:32
Tangentially related to this is also the fact that blob data is duplicated both in consensus and execution:
https://github.com/ethereum/execution-apis/pull/559

Its not an issue now, but I imagine with higher blob counts this could be a lot more problematic.

**.fjl** 10:33
Yeah, we talked about this today in a Geth call as well

**.fjl** 10:34
It's cool to reduce to the bandwidth requirements for CL nodes with PeerDAS, but if that leads to a larger blob limit, the blob mempool traffic will also increase.

**.fjl** 10:34
So we won't be gaining much

**.fjl** 10:35
Anyway, I fully support that change to add `getBlobsV1` if it's wanted

**.fjl** 10:35
Very easy to implement

**.fjl** 10:35
We could look into a sharded mempool design in the future

**nishant0** 10:35
That would be very welcome, also allows block processing to be much quicker for consensus nodes

**popef** 10:35
It's worse only for block builders I think.

**.fjl** 10:36
but all full nodes are expected to participate in tx relay

**nishant0** 10:36
yeah, it affects all nodes

**.fjl** 10:36
the system doesn't really work otherwise

**.fjl** 10:36
I think sharded mempool is a hot topic, especially for blobs

**.fjl** 10:37
we implemented a disk-backed mempool for blob txs in geth, specifically so that the storage capacity of the mempool is effectively unbounded

**.fjl** 10:37
this means we could arbitrarily throttle the relay traffic

**popef** 10:38
I don't get it. Why? Full nodes get the transactions from beacon blocks, right?

**.fjl** 10:38
in order to validate the relayed transactions, you need access to other pending transactions

**.fjl** 10:39
you can imagine the tx relay to be like gossipsub, but with a very complicated filtering/validation function

**.fjl** 10:39
theoretically, we could remove tx relay from full nodes

**.fjl** 10:41
however in practice, there are a few reasons not to do this:

- people generally want access to pending transactions. If we added the option to remove txpool, many user-accessible functions of the client would be impacted.
- most full nodes have a validator, and it's not automatically known whether a node instance is being used for validating or not
- the p2p network does not distinguish validator/builder nodes from others

**.fjl** 10:49
I think the solution to this will be a sharded mempool for blob transactions

**nishant0** 10:49
How would that work in practice ?

**.fjl** 10:52
The blobpool is already structured around accounts. So maybe we could split up the network into a number of shards based on the sender address. When a block is requested for building, we'd just apply transactions from the locally known accounts.

**.fjl** 10:53
There are no dependencies between txs across accounts, the only requirement is the nonce must increase.

**.fjl** 10:54
Since builders are selected at random, it follows that shards of the mempool will also be selected at random.

**nishant0** 10:56
So if you see a tx announcement from a sender address that is not in your local shard , you would not relay it in that case and just ignore it ? In that case a normal node would not have a full view of all the blob txs in the network unless they explicitly opt into it (via a flag , etc)

**.fjl** 10:56
yes that's what I mean

**.fjl** 10:56
I am not saying this should be added now, just that it could be a measure to deal with the increased traffic in the future.

**.fjl** 10:57
It's not a fully built proposal, just a quick idea

**nishant0** 10:57
That seems reasonable to me

**hsiaowei** 12:43
Sorry for the delay. Video is here: https://youtu.be/Rqd_DuPQMvg


### 2024-07-26

**popef** 13:51
If the peer sampling is dropped, how do you validate the availability of the past blocks? I know that you can still validate the current block, but how about the past blocks? cc: <@520034910149410861>

**fradamt** 14:13
It's the same for the current block or for past blocks, in either case you do custody

**.fjl** 15:05
But I think what Pop means is, you won't be getting the columns delivered by gossip for older blocks. You will only get the new columns for new blocks.

**.fjl** 15:05
With sampling it's more of an active process of checking if the data is still live with some confidence. You can do that for older data as well.

**fradamt** 15:06
You would do the same that you do today when syncing blobs over the custody period, just only for the subnets you were assigned to

**.fjl** 15:07
Ahh, so there will be a way of requesting columns basically?

**fradamt** 15:21
Yeah, this is the relevant bit in the spec https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/p2p-interface.md#datacolumnsidecarsbyrange-v1

**jimmygchen** 19:37
Is there any appetite for prototyping 2D PeerDAS? Perhaps a naive and crazy idea, but I'm curious to see how much work it is to do this from the beginning vs having to take care of the transition from 1D to 2D PeerDAS. I think it might be a bit messy having to have the code for both 1D and 2D for a period of time, and also having to touch every part of peerdas code again (reconstruction, validator custody, custody groups) when we get there - we'll essentially need to maintain both 1D and 2D logic in every part of the PeerDAS code.


### 2024-07-27

**cskiraly** 06:30
The diff of 1D and 2D in code is small. In fact all our simulators do 2D, and  we use them in 1D mode by setting one of the dimensions to size 1, or something larger with N=K

**cskiraly** 06:31
One might think peer count is an issue, but you can start by 64x64 instead of 128 columns, and you are better off in finding peers for a given cell, since either column match or row match is good for you

**cskiraly** 06:32
So the probability of not having a peer for a given segment is actually less in the 2D case

**cskiraly** 18:42
<@194432762315407360> , on GossipSub, in the ideal case, each message traverses each mesh link exactly once. From the node's perspective, you either receive on a mesh link, or you send on it. So when you say `S*D`, I suppose you mean the sum of inbound and outbound traffic. Otherwise it would be `S*D/2`, on average.
Then, there are extras:
- the IHAVE/IWANT traffic. On this I have some stats. I have added the metrics a few years ago, and I see not all are enabled on nodes running currently, but you can get some here https://metrics.status.im/d/BIfreAX7k/gossipsub-test-experimental?orgId=1&refresh=15m&var-instance=linux-02.ih-eu-mda1.nimbus.mainnet&var-container=beacon-node-mainnet-stable-01&from=now-24h&to=now
We receive IWANTs for 10 messages (not 10 IWANT messages, but requests to send 10 messages) on average per second. Compare this to the 1000 unique messages forwarded per second. So your `R` is quite low, at least in normal operation, where IWANT based recovery is not needed. 
- some links are traversed not once, but twice by a message, in both directions, due to information delay. We receive a first copy, forward it to a peer, but the same peer is also sending it to us before the message arrives to it. On the specific node this amounts to 30%, but this can vary a lot based on the resources of the node, and thus how "good" is the position of the node in the mesh. Some techiques (IDONTWANT, cancel in app queue) aim to reduce this.

**cskiraly** 18:49
Oh, I just see Yiannis has quite different numbers for R. I have done the patches a long time ago, but the dashboard is fresh .... so I wonder where is the difference coming from.


### 2024-07-28

**cskiraly** 01:20
An important modification we do in our simulators on default GossipSub publish behaviour is that we send out 1 copy every segment first, to one randomly selected peer on the relevant topic (column topic in the 1D case; column or row topic in the 2D case). This means that if your block producer is low bandwidth, it would send out a single copy of the block only, segment-by-segment, and by the time it would start to send out second copies, the P2P distribution would make such that the whole network has the whole data. So it can see this (if it interprets the feedback it gets), and it can avoid wasting bandwidth.
You can find this and similar techniques described in this sub-section of our FullDAS writeup: https://ethresear.ch/t/fulldas-towards-massive-scalability-with-32mb-blocks-and-beyond/19529#the-dispersal-protocol-18

**popef** 04:40
> The diff of 1D and 2D in code is small. In fact all our simulators do 2D, and  we use them in 1D mode by setting one of the dimensions to size 1, or something larger with N=K 

The  diff is not small and I think it's significant. He was talking about transtioning from 1D to 2D, not 2D to 1D. Even transitioning from 2D to 1D is not trivial. For example, the sample size in 2D is constant (cell size), while the sample size in 1D is variable (depending on the blob count). There are many other issues like in 2D, we do partial reconstruction, while in 1D, we reconstruct the whole matrix. In term of the network simulation, it's easy to turn the 2D setting into the 1D setting, but in term of the protocol, we have many things to do.

Let's get back to the transition from 1D to 2D. In term of validator custody and custody groups, I have it's not hard we just have make them cover rows as well not just columns. But for reconstruction, the reconstruction may not be restricted to super nodes anymore in 2D, because you can just reconstruct rows and columns instead of the whole matrix.


### 2024-07-29

**cskiraly** 00:47
I think you misunderstood what I said. I don’t want to transition from 2D to 1D erasure code, neither <@466006586477772831> wants to, as I understand. The question was, at least in my interpretation, about writing 2D ready code upfront, and I said (based on my experience) that it is not that complex, and once you do it, you can use it in “1D mode” if you have/want to.

You raise the issue of **reconstruction**: reconstruction might feel different at first sight, but actually it is simple from the code perspective. You can apply the same basic RS reconstruction in both 1D and 2D (and even more dimensional) cases, since you can anyway reconstruct dimension-by-dimension. Reconstructing the whole block from cells can be a bit more tricky, but with tricky I mean you need one more for loop. That's it.
 
You also raise the issue of the sample size, or more in general, how to **dynamically change blob-count block-by-block.** This is indeed something that was not yet discussed for the 2D case in sufficient detail, so let me give it a shot.

With 1D EC, we are having EC in the row dimension (encoding individual blobs), and we are stacking blobs on top of each other in the column dimension. Not having an EC on the column dimension, or in other words having it as an unprotected dimension allows us to change the blob count block-by-block.

At first sight, it might seem that the 2D structure is much more rigid. Each dimension has its fixed size, you do not have an unprotected dimension, so we can’t modulate the blob count.

**cskiraly** 00:47
Here are a few ways of still having a variable blob count with a 2D RS encoding:

- Padding: One could fill only as much rows as there are blobs (B), and pad the rest. Then, do the 2D erasure coding. Importantly, padding is virtual, padded cells do not need to be transmitted. The downside of this is that the size of parity data would be the same all the time, independent of B. Another downside is that sample count would depend on B (but we can derive the formula). Finally, network traffic on row topics would be unbalanced.

- Padding with shuffling: you can solve the latter downside mentioned above by randomly shuffling rows using public randomness. Still, it remains that you would have half of each column as parity data even if B is small, and you would have sampling dependent on B.

- Dynamic code size in the column dimension: With B blobs, use a column erasure code of K=B, N=2B. This solves the overhead problem, but it has the downside that it needs to handle EC with sizes that are not powers of 2. It can be done AFAIK, but more complex.

- Dynamic cell size: this might sound a bit complex, but essentially you can encode individual blobs using a 2D RS code, and then stack them. This allows row/column based repair. Since each cell would contain pieces from every single blob (like in the case of 1D columns), we would not be able to do partial txpool based reconstruction, or distributed building.

Overall I agree that there are still research questions on the 2D case. Still, writing code that can handle the 2D encoding, dispersal, and sampling is not much more difficult, and I’m happy If someone else also wants to experiment with it. I think having an understanding of what’s needed in the 2D case helps to write cleaner code that is easier to adapt later.

**popef** 03:59
> I think you misunderstood what I said. I don’t want to transition from 2D to 1D erasure code, neither @Jimmy Chen wants to, as I understand. The question was, at least in my interpretation, about writing 2D ready code upfront, and I said (based on my experience) that it is not that complex, and once you do it, you can use it in “1D mode” if you have/want to.

Oh, sorry about that then.

**jimmygchen** 05:54
actually i think those are good points you both raised and some of them I've not thought about. I do tend to agree that we are going to have a lot to do when upgrading to 2D. The gossip and rpc interfaces are likely completely different too. i think change may be as big as our transition from Deneb to 1D, and having two sets of peerdas logic to coexist in the code base is going to increase complexity a lot - and we'd have to keep them both in the code base for quite a long time.

**jimmygchen** 05:57
> I think having an understanding of what’s needed in the 2D case helps to write cleaner code that is easier to adapt later.
yeah i think right now we're not thinking as much about the 2D case, so it may require quite significant changes - although im not too worried about the refactor, more about how complex the codebase will become and how much extra effort it's going to take to do it incrementally

**linoscope** 17:36
Hi everyone! I have written a blog post on data availability sampling and Danksharding. Let me know if you have any feedback or comments, especially around the Danksharding part, my understanding may be wrong or outdated 🙏

https://mirror.xyz/linoscope.eth/m-GtfDd_sux7B2j_3l4ddffJRfhoAFbfhLPoxBCFuzk


### 2024-07-31

**jimmygchen** 07:10
Hi <@539495253418180618> <@520034910149410861> From the ACD calll there was a proposal to ship peerdas without sampling. Is there any write-up on this? I'm curious what network parameter changes are required and the impact on security. 

I think most clients that have participated in devnet-1 have basic sampling implemented (without applying it to fork choice). Is there any concerns around implementation complexity of the current proposal on sampling & fork choice?

**fradamt** 07:11
Hey <@466006586477772831> I will have a write up as soon as I come back home, most likely by Friday 🙂 In the meantime happy to answer questions here

**fradamt** 07:12
The concern is about the implementation complexity of getting sampling right, being sure of all edge cases, DoS protection etc...

**fradamt** 07:12
Not so specific to the fork choice PR (which anyway uses sampling with a huge delay)

**fradamt** 07:13
It's more that having to have sampling at all implies having to think about all of the complexity that comes with it and being super confident that it doesn't cause problems, even if it is not in the critical path

**fradamt** 07:13
Of course I/we don't have the view the implementers have, so it would be great to hear everyone's perspective on this

**jimmygchen** 07:14
Thanks! looking forward to that. 
My only concern is the security, if nodes don't perform sampling, then I think to achieve 99% confidence is to custody at least 50% of data, unless we're willing to make assumption on the rest of the network, but I haven't spent as much time thinking about this as you have, so keen to hear your thoughts

**fradamt** 07:15
Ah right, so that gets back to your question about parameters. The idea would be to increase the baseline custody requirement (the one for full nodes) to 8 or 12 or 16 or something which we are happy with

**fradamt** 07:16
This means that we can say things like "at most X% of the full nodes can be tricked into seeing a chain as available when it is not", where X is low

**fradamt** 07:16
Note that this is actually only relevant to full nodes, as validators already have an increased custody requirement anyway

**fradamt** 07:17
The price we pay is that increasing the custody requirement means less scalability (peer sampling is cheaper than mesh propagation because no duplication), but with 8 out of 128 we still get an 8x bandwidth reduction (at equal blob count). Even with custody = 16, it's a 4x bandwidth reduction

**fradamt** 07:18
Either way, plenty of room to increase blob count by conservative amounts in the short term, which is anyway the plan

**fradamt** 07:19
Basically dropping peer sampling means going back to one path which had been proposed at some point, which is to have SubnetDAS as a stepping stone (the current protocol minus peer sampling is precisely SubnetDAS, where custody = subnet sampling)

**fradamt** 07:20
(Saying this to emphasize that it's something that had been thought about from the beginning)

**fradamt** 07:21
If you have any insights on implementation complexity and whether or not this can be a useful stepping stone, would love to hear them 🙂

**jimmygchen** 07:22
> This means that we can say things like "at most X% of the full nodes can be tricked into seeing a chain as available when it is not", where X is low

so this seems fine for the network as a whole, however for a node to be confident that they're not tricked (e.g. usage with high value), they would have to run a supernode right?

**fradamt** 07:27
Right, great question 🙂 Basically, the situation we are worried about there is exclusively one where an unavailable chain has been finalized, and it ultimately ends up not being the canonical chain because a social fork is coordinated and moves away from the unavailable chain. The reason why this is the only scenario we care about is that there's no point in doing sampling on a non finalized chain, from the perspective of transaction confirmation security: before a chain is finalized, you are relying on honest majority assumptions anyway, and if those hold it is just not possible for an unavailable chain to look confirmed

**jimmygchen** 07:27
I think to make sampling robust and optimized will take some time, but i don't see that being a huge amount of work. Although if not including it doesn't sacrifice security too much, reducing scope is good. At least the networking side of things are a bit more flexible in terms of upgrades

**fradamt** 07:31
So one aspect of the question is, the scenario we are trying to protect against is the absolute catastrophe scenario where a supermajority of the validators has misbehaved and voted to finalize something unavailable. Given we are in such a horrible scenario, the question is then, does peer sampling protect a full node much more than subnet sampling? I don't think that's really the case in practice, since peer sampling does not come with anonymous routing of queries

**fradamt** 07:36
Like, we are talking about a situation where we basically can consider almost the whole network as malicious, and where a supermajority of validators is willing to go as far as forcing a social fork. If they want to double spend a full node, is it actually much harder to do so if the full node does peer sampling versus subnet sampling? Sure, subnet subscriptions are public, and it's easy to just make available exactly only the data that someone wants, while at least some of the peer sampling queries might be directed to a few good nodes (I say few because of the premise of being in an essentially adversarial network). On the other hand, the adversary has full control of what data is made available, and can just wait for the queries directed to honest nodes to timeout, so that eventually they are redirected to adversarial nodes, at which point the requested data is made available

**fradamt** 07:36
I am writing on the phone, sorry if this is not the clearest explanation

**jimmygchen** 07:38
> the situation we are worried about there is exclusively one where an unavailable chain has been finalized

I think this is the main scenario that we're trying to prevent from doing sampling right? Doesn't sampling reduce the likelihood of this from happening? Honest validators are less likely to vote on unavailble blocks (if we don't consider the case where majority of validators behaves maliciously)

**fradamt** 07:39
Main points:
- we should only worry about full nodes being tricked by a supermajority attack that leads to "social finality reversion", a super extreme case. Otherwise, a full node that just follows the finalized chain is fine 
- peer sampling does not actually offer much stronger protection in this scenario. Imho the main strength of peer sampling is actually just that it's more efficient in bandwidth usage, at least until someone figures out a way to make queries private, which is a long-term research project 
- any use case that has a lot of value at risk of double spend is likely just going to download all the data (e.g. exchanges)

**jimmygchen** 07:40
thanks for explaining, I'll need some time to digest this properly, so i might be a bit slow responding!

**fradamt** 07:42
Yes, sampling protects us (as in, the network as a whole) from this scenario happening at all, *as long as there are sufficiently many honest validators*. Ofc, if instead there is a supermajority of malicious validators, they can finalize something unavailable. A key point here is this though: for this purpose, it is *completely* irrelevant how the samples get to validators (peer vs subnet). As long as the number of samples is high enough (e.g. 8 or 12 or 16 or whatever, depending on desired security), we get what we want

**fradamt** 07:44
What sampling also does (again, irrespective of which kind of sampling) is protecting us (again, the network as a whole) from a malicious supermajority of validators which finalizes something unavailable. Basically, if the validator set is bad and the bad scenario cannot be avoided, full node sampling guarantees that most of the network will know something is wrong and sound the alarm

**fradamt** 07:46
What sampling does *not* do is give strong protections to a *specific* full node, in the case when such a worst case attack actually happens (again, requires malicious supermajority of validators, willing to cause a social fork). If this happens and the corrupted validator set wants to double spend a specific non-supernode full node, they can likely do it, *regardless of whether the full node does peer or subnet sampling*

**fradamt** 07:46
Let me know if this makes sense 🙂 Take your time ofc

**fradamt** 07:49
Note also that we can protect against this scenario even more strongly if we make validator custody be a public assignment, e.g. validator 1 is known to have to custody column groups {1, 10, 15..., 78, 127}. With that, this kind of attack would be accountable, in the sense that the social fork would be able to point out exactly which validators lied about availability, and could decide to slash them, so that the attack could in principle be very costly, up to as costly as double finality


### 2024-08-05

**fradamt** 14:12
<@466006586477772831> a few days late, but here's the write up I promised 🙂
https://hackmd.io/@fradamt/no-peer-sampling

**fradamt** 14:15
If you (or anyone else) have any questions lmk. Also any implementers' perspectives on whether or not this would actually simplify the work significantly are very much appreciated

**fradamt** 14:17
basically I think the goal from on our side is to get to a minimum viable form of DAS which can be shipped in a few months, where viable means both secure and laying the ground for future iterations. Imo both boxes are checked here


### 2024-08-07

**fradamt** 09:51
<@476250636548308992> wrt to the question of lowering the custody requirement requiring a fork/coordination point, one possible way around it could be to keep the custody requirement (as in, the advertised and enforced number) low, and make the extra "subnet sampling" be separate, not advertised and not enforced. E.g., a full node might advertise that they custody 4 subnets, but then also participate in 4 more subnets (or generally `SAMPLES_PER_SLOT` - `CUSTODY_REQUIREMENT` subnets), either still chosen in the same way (by node id, as if the advertised custody was `SAMPLES_PER_SLOT`) or chosen through local randomness

**fradamt** 09:54
this way, once we want to introduce peer sampling and drop the extra subnet sampling, we can just do it on an individual basis (you stop participating in the extra subnets and only stick to the 4 you custody, and the rest you do with sampling)

**nishant0** 10:35
ah that is a good idea

**nishant0** 10:35
makes the extra custody requirement invisible from the view of the protocol. So if a client chooses they can independently drop it and use sampling if they want to

**nishant0** 10:36
I like this idea, allows clients to go at their own pace without any coordination necessary

**fradamt** 10:36
Then it becomes almost a local decision of doing subnet sampling vs peer sampling basically

**fradamt** 10:37
Like, in principle you could even have a single client switching to peer sampling by itself I think

**nishant0** 10:38
exactly, could be an optional feature (ex: use peer sampling to reduce b/w requirement for a node that wants to).

**asn_d6** 11:12
Hm. How come this works? I thought without peer sampling, we had to increase the custody requirement from 4 to 8 for security.

Feels like the suggested 4+4 approach treats the second group of 4 subnets differently. For example, I guess nodes won't be asked for historical samples on their second group, and they won't be held accountable for the second group in case of a disaster scenario. How come that's OK? And then why can't we do 2+6, or whatever?

Thanks!

**fradamt** 11:33
There's a few things:
- The custody requirement for full nodes was set to 4 (out of 128) mostly to provide a stable backbone for the subnets (this answers why we still want to do 4 + x instead of 2 + x or whatever). This includes helping other nodes to sync by serving historical data
- That said, if a node stably joins a subnet, it is going to be helpful regardless of whether or not they advertise this as part of their custody. Their behavior won't be different. The difference is that other nodes won't enforce anything regarding that subnet, so that the node is at some point free to drop out of it
- Validator custody is a separate issue. Validators would still be asked to custody a higher minimum amount of subnets

**fradamt** 13:12
Here's a first version of a spec corresponding to this first simplified version: https://github.com/ethereum/consensus-specs/pull/3870
Any feedback is appreciated 🙂

**fradamt** 13:13
This would replace this unmerged PR: https://github.com/ethereum/consensus-specs/pull/3779. There's no validator custody in this new PR though, I think it makes sense to have that be a separate one

**potuz** 14:27
Posted in the wrong channel, here comes again

I have a little problem with peer DAS that it's not specification related but rather implementation. In many parts of Prysm code we assume that the commitments come in the beacon block. Within ePBS this is not true. Working on top of Electra requires us to change the DA code to take the commitments instead of the blocks on most helpers. Peer DAS is a complication cause clients keep a separate branch for it. So ePBS is explicitly in conflict with peer DAS at the time of merging. Could it be possible to clean the spec to make minimal assumptions that the commitments are in blocks and have the helpers take them directly rather than accessing them from blocks?

**jtraglia** 16:46
<@755590043632140352> would something like this work for you? Only `get_data_column_sidecars` needs to change, right? Diff: https://github.com/ethereum/consensus-specs/compare/dev...jtraglia:consensus-specs:update-get-data-column-sidecars-params

**fradamt** 21:00
(this is the separate one for a basic form of validator custody, similar to the previous PR https://github.com/ethereum/consensus-specs/pull/3871)


### 2024-08-08

**potuz** 00:22
Thanks for getting back to me Justin, yeah those changes are the kind of things that I'd like to see. I Don't follow the peer das spec to know where else it appears and surely clients will have their own separate signatures on implementations. I would just ask to err on the safe side and take the commitments as you did there (and if it appears somewhere else). This will at least make my life easier when I need to rebase 7732 on top of peer DAS. Otherwise you'll have me pushing to ship both together 😝

**abcoathup** 01:12
<@466006586477772831> & <@415109946682769408> is there a recording, notes, summary of PeerDAS breakout #5 on Aug 6?
https://github.com/ethereum/pm/issues/1114

**jimmygchen** 01:16
I think it was recorded but not yet published - might have to wait for <@415109946682769408>  for this. I can share my notes in the mean time

**hsiaowei** 01:18
sorry! I will upload it today!

**jimmygchen** 01:28
Notes added here
https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing

**hsiaowei** 05:14
uploaded PeerDAS Breakout Room #5 to YouTube: https://www.youtube.com/watch?v=scOJSLiMFy4


### 2024-08-09

**nashatyrev** 12:29
BTW here I've done some write-up which claims to come up with the theoretically most efficient pubsub algorithm: https://hackmd.io/Cnh8tkPmSUW9GmZj0YvUVw
It abstracts away from practical application but may give some intuitions why it's better to split the message to smallest parts possible and why (as you described) it's effective to send distinct parts (columns) to distinct nodes


### 2024-08-12

**owanikin** 12:31
<@592004585506340885> , I sent you a DM, ser. Would really appreciate it if you could respond🙏 .


### 2024-08-14

**jimmygchen** 00:15
Does `MAX_CELLS_IN_EXTENDED_MATRIX` need to be a config value? 
https://github.com/ethereum/consensus-specs/blob/dev/specs/_features/eip7594/das-core.md#data-size

It's based on `MAX_BLOBS_PER_BLOCK` and would need to be increased as well when we increase blob count. May not be an issue (we're not using it atm), but thought worth checking here

**jtraglia** 00:32
No not really. That's an artifact of `ExtendedMatrix` which no longer exists. Right now, the config value is used to define the return type for two functions. We could change them to return a `Sequence[MatrixEntry]` instead. Does Lighthouse use an "extended matrix" similar to the spec?

**jimmygchen** 00:49
We don't use the intermediate type at the moment, and just transform returned the cells and proofs into `DataColumnSidecars` directly

**jtraglia** 01:04
Makes sense. I think most clients do something like that. That configuration value is specific to the spec's implementation, which isn't necessarily the best way to do things.


### 2024-08-15

**jtraglia** 01:37
<@466006586477772831> I made a PR for this:
https://github.com/ethereum/consensus-specs/pull/3887


### 2024-08-20

**hsiaowei** 11:28
PeerDAS Breakout Room #6
- Notes: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit#heading=h.r7qjcvfi9b5q (Thanks to <@466006586477772831> !)
- Video: https://www.youtube.com/watch?v=szACus93VNU


### 2024-08-29

**nishant0** 15:01
<@427491045308235776> <@592004585506340885> Do you guys see any low hanging fruits or optimizations in the computation of cells and kzg proofs from a blob ? In devnets that we have run we do see that the computing of data columns takes a non-trivial amount of time. ( 1- 2s in the average case) . If the node is stressed it can blow up to (6 - 7s). Even in the average case, its not reasonable to have the data columns take that long to create as it increases the risk of the block being reorged by quite a bit.

**jtraglia** 15:11
Even 1-2 seconds is longer than I think it should take. I have some questions. In this situation, how many blobs are there? Is this computing cells/proofs for 6 blobs sequentially? In our tests, it should take ~200ms to do this per blob or 1.2s for 6 blobs sequentially. Could you run the benchmarks in the c-kzg-4844 repo? I can provide instructions for this. Also, how expensive are the conversions from blobs to data columns?

**jtraglia** 15:12
One low hanging fruit optimiziation would be to configure `precompute=8` when loading the trusted setup, if you aren't already doing this.

**nishant0** 15:15
These are all for 6 blobs, and the numbers were after parallelization. It would be relevant to mention that the node was doing other stuff too ( advancing states, verifying attestations and aggregates, etc) which is why it might be different from a standard benchmark. 

I can try running the ckzg benchmarks tomorrow on my machine

**nishant0** 15:16
Thanks ! I can try that, is there any downside to it ?

**jtraglia** 15:17
Yes, higher memory usage. Here's a table of performance/memory usage:
https://notes.ethereum.org/@jtraglia/windowed_multiplications

**cskiraly** 15:18
I remember running the tests before even there was the precompute, and I think it was around 200ms per blob also on my M1.

**cskiraly** 15:21
Actually, it wasn't the M1, but a 12th gen Intel. These were the measurements back then:

12th Gen Intel(R) Core(TM) i5-12450H, with 4 P-cores and 4 E-cores

# Performance Core
(avoid cores 0,1, since 0 is mostly used by system, 1 is it's HT pair)
```
cskiraly@beelink-i5:~/DAS/c-kzg-4844/bindings/go$ taskset -c 2 go test -bench=Benchmark/VerifyRows -run=Benchmark/VerifyRows
goos: linux
goarch: amd64
pkg: github.com/ethereum/c-kzg-4844/bindings/go
cpu: 12th Gen Intel(R) Core(TM) i5-12450H
Benchmark/VerifyRows(count=1)                 27          42468229 ns/op
Benchmark/VerifyRows(count=2)                 14          77891558 ns/op
Benchmark/VerifyRows(count=4)                  7         147629896 ns/op
Benchmark/VerifyRows(count=8)                  4         282894263 ns/op
Benchmark/VerifyRows(count=16)                 2         549648874 ns/op
Benchmark/VerifyRows(count=32)                 1        1074110572 ns/op
Benchmark/VerifyRows(count=64)                 1        2103399612 ns/op
PASS
ok      github.com/ethereum/c-kzg-4844/bindings/go      49.788s
```

# Efficiency core
```
cskiraly@beelink-i5:~/DAS/c-kzg-4844/bindings/go$ taskset -c 9 go test -bench=Benchmark/VerifyRows -run=Benchmark/VerifyRows
cpu: 12th Gen Intel(R) Core(TM) i5-12450H
Benchmark/VerifyRows(count=1)                 10         103660779 ns/op
Benchmark/VerifyRows(count=2)                  6         190962519 ns/op
Benchmark/VerifyRows(count=4)                  3         361197748 ns/op
Benchmark/VerifyRows(count=8)                  2         692331416 ns/op
Benchmark/VerifyRows(count=16)                 1        1343995351 ns/op
Benchmark/VerifyRows(count=32)                 1        2626470604 ns/op
Benchmark/VerifyRows(count=64)                 1        5152357216 ns/op
PASS
ok      github.com/ethereum/c-kzg-4844/bindings/go      106.907s
```

**cskiraly** 15:22
this is however for the verification

**cskiraly** 15:22
I can't find the logs of other tests now, but it should be easy to run them.

**jtraglia** 15:24
Cool sounds good. As a sanity check, it might be worth adding timers around the call to `kzg.ComputeCellsAndKZGProof`. If these times seems reasonable, then the problem is elsewhere, probably in conversions. And here's how to run the ckzg benchmarks:

```
git clone git@github.com:ethereum/c-kzg-4844.git
cd c-kzg-4844/bindings/go
go clean -cache && go test -cpu=1 -bench=Benchmark
```

**cskiraly** 17:06
Here are the results for a few CPUs. Just giving the `precompute=8` values, on a single core
```
Benchmark/ComputeCellsAndKZGProofs(precompute=8) 
- Apple M1:  178ms
- Intel 12th gen P-core: 315ms
- Intel 12th gen E-core: 541ms
```
It is indeed more than 200ms on the Intel. Also, I've noticed that precompute=0 is faster than precompute=1,2,3. Is that normal?

**jtraglia** 17:12
Yes, `precompute=8` is expected to be faster 👍 it uses a different MSM function.

**jtraglia** 17:14
<@857052906495017000> the Intel results are a bit slower than I expected, but reasonable I suppose. As a sanity test, could you re-run the benchmarks on that machine with the "portable" flag? This:

```
CGO_CFLAGS="-O2 -D__BLST_PORTABLE__" go test -cpu=1 -bench=Benchmark/ComputeCellsAndKZGProofs -run=Benchmark/ComputeCellsAndKZGProofs
```


### 2024-08-30

**nishant0** 05:51
Benches on my machine <@592004585506340885>
[attachment: message.txt]

**nishant0** 06:09
I tried with `precompute=8` , and it seems marginally better.
https://github.com/prysmaticlabs/prysm/pull/14399

**cskiraly** 10:42
Hmm, I get the same results with the portable flag. That's not what we want to see right? I suppose I need more verbose output from the go test to see what's happening.

**cskiraly** 10:50
wait, cache was not cleaned. After cleaning it, I get 387ms instead of the 315ms

**kevaundray** 10:51
I’m going to be afk for about four more hours but can check once I log on — could you benchmark the methods in the prysm codebase that wrap the cryptography methods to see the discrepancy?

**kevaundray** 10:56
There are likely some optimizations that we could employ though it might be good to figure out why this is happening and also why the time to compute the blobs increases when the node is stressed by at least 3x, since that is unexpected

**cskiraly** 10:59
interesting your i7-8550U is running it faster (233ms) then my i5-12450H (315ms). Maybe I should check my setup. It is a miniPC that I wanted silent .... and maybe I've set up some limits that I don't remember, but keep it slow.

**cskiraly** 11:24
OK, now I think I understand a few things
- BLST_PORTABLE is not slower on mine. It was showing slower, but only occasionally, because the process was not pinned to a core, adding variance to the test results.
- my 12th-gen i5 was slower because it was not using turbo frequencies. I had my cpu governor on `powersave`, which prevented it from going above 2.2GHz. After changing it to `performance`, it goes up to turbo freq (4.4GHz), and can sustain it for the whole test, giving me 162ms.

Note that testing with turbo frequencies and assuming that can go sustained on multiple cores is quite optimistic. I think performance numbers without turbo are more realistic to expect.

Some useful commands:
get current governor and other options: `sudo cpupower frequency-info`
set governor to performance: `sudo cpupower frequency-set --governor performance`
monitor power states and frequencies per core: `watch -n1 sudo cpupower monitor`
pin to core for more stable test results: `taskset -c 2 go test ...`

**jtraglia** 11:48
Actually the results with the portable flag should be the same. It’s just a quick way to ensure optimized cpu instructions are being used.

**jtraglia** 11:55
Cool, yeah 233ms is good. That means it would take 1.4 seconds to compute everything sequentially, with a single core. With parallelization it should be even faster.

**potuz** 12:11
It's hard to use this number though cause nodes are already taking up most cores so it's unlikely that you'd get a linear correlation with the number of cores. I think we need to use the 1.2" as the bench

**kevaundray** 12:15
I would have expected portable to be slower since it switches out cpu specific instructions/assembly code with more “generic” instructions/c code

**jtraglia** 12:16
The flag was repurposed to enable “CPU runtime detection”

**cskiraly** 12:17
I think the portable flag is to build a portable binary, one that does not use some of the CPU features of the CPU you build on (if you build on a newer CPU). So I would expect portable to be slower on new CPUs.

**cskiraly** 12:18
just seeing your previous answer 🙂 . If there is runtime detection for everything, than it is indeed the same speed.

**kevaundray** 12:21
If the speed is the same with or without the flag, what is the purpose of the flag?

**cskiraly** 12:24
I guess it is mostly for bughunting in various compile time and runtime CPU detection code parts at this point. When grepping for it, I've seen some strange combinations of flags (AVX, NO_ASM, PORTABLE), and also some related issues.

**jtraglia** 12:38
It's not always the case. The main purpose is to prevent SIGILLs when running on older hardware. By default, blst assumes that ADX instructions are available on x86_64 systems. If they aren't, it's going to crash. Before adding runtime detection, the portable flag would tell the compiler to not use any CPU features like ADX, SHA, and `__ARM_FEATURE_CRYPTO`. Now, the portable flag will cause blst to check if these features are available on startup. For the latter two features, blst will only use those if the compiler knows the feature is supported and it doesn't always know this. For example, our fuzzers use AMD processors and the compiler doesn't know it supports SHA extensions.

**jtraglia** 13:07
Yes, I agree. But <@476250636548308992> said that it was taking 1 to 2 seconds on average with parallelization.

**potuz** 13:14
yeah this is kinda consistent with what I'm saying though 🙂

**jtraglia** 13:20
But this (1-2s upto 6-7s) is worse than the expected single-core time.

**potuz** 13:21
I'd assume is a mixture of Nishant's environment running vs a clean testing environment, and a rather stressed node.

**jimmygchen** 13:32
btw we're getting somewhere ~1s as well with `rust-eth-kzg` on devnets. The benchmark for compute cells & proofs is also ~200ms on a single thread.
I think similar to the proposer bandwidth problem - computation could potentially be a bottleneck here for local block builders (given the current hardware requirements, quad core CPU). They may have to rely on supernodes to compute and disseminate data columns to avoid blocks getting orphaned / missed, if we're looking to scale above 6 blobs. 

I'm hoping we can get these `getBlobsV1` spec changes finalised, and spec out the distributed blob building solution (https://github.com/sigp/lighthouse/pull/6268)
- https://github.com/ethereum/execution-apis/pull/559
- https://github.com/ethereum/consensus-specs/pull/3864

**nishant0** 14:24
The issue is that a live node is doing a lot of other things at a time, so a static benchmark isnt always accurate on what happens. When this was profiled, calling into ckzg was the bottleneck

**kevaundray** 14:38
So that I can reproduce and experiment; how are you profiling and running the node?

**kevaundray** 14:42
It’s a bit surprising that the effective speed up of adding parallelism is nothing — which could imply that thread usage is very high.

I now wonder how the go runtime scheduler and for rust the os scheduler would perform if there are parts inside of computeCellsAndProofs that could be parallelised (essentially splitting up the function even more from the perspective of the scheduler)

**nishant0** 14:44
This was while running a peerdas devnet on my machine (1 supernode and 1 full node). Blocks were constantly late until we managed to fetch a profile and figure out the bottleneck

**nishant0** 14:48
What machine is that 1s number on ?

**jimmygchen** 14:52
4 nodes (2 supernode and 2 full node) on 16 core and cpu

**nishant0** 14:53
Which processor would this be ?

**jimmygchen** 14:53
This is with ckzg right? We haven’t tried ckzg since we switched over to rust-eth-kzg

**kevaundray** 14:54
Since there are 2 nodes running on one machine, how are the resources being shared?

**jimmygchen** 14:55
Oh its actually 8 cores

AMD Ryzen 7 3700X (3.6 GHz, 8 cores)

**nishant0** 14:56
This was run on kurtosis via docker containers. As far as i understood there was no restricition on CPU utilization per node
cc <@412614104222531604>

**nishant0** 14:56
Yeap ckzg

**jimmygchen** 14:57
IIRC benchmark for rust kzg compute cells on this machine was also around 200ms

**barnabasbusa** 15:01
there is 1core limit by default per participant

**jimmygchen** 15:01
I think <@427491045308235776> might have told me in my dreams that he can parallelize this further and get a 80% gain

**barnabasbusa** 15:02
resources are limited due to the requirement to be able to autoscale (with kube backend)

**jimmygchen** 15:02
Ahhh that explains it

**nishant0** 15:02
Oh that starts to explain a lot lol

**barnabasbusa** 15:02
https://github.com/ethpandaops/ethereum-package/blob/main/src/package_io/constants.star#L395

**barnabasbusa** 15:02
sorry for the confusion that this has caused

**barnabasbusa** 15:03
you can override this for each run

**barnabasbusa** 15:03
by setting cl_max_cpu: 0

**barnabasbusa** 15:03
0 stands for infinity

**jimmygchen** 15:04
All good, <@412614104222531604> was trying to get kzg performance optimised by 10x, can’t blame you 😉

**barnabasbusa** 15:06
also ram is limited by default (for the same reasons)

**barnabasbusa** 15:06
core resources are allocated based on millicores. so 1000 = 1 full core.

**barnabasbusa** 15:07
don’t stop just because of me! Any speed up is appreciated still haha

**barnabasbusa** 15:15
could you please confirm that you see speed up with cl_max_cpu: 0?

**nishant0** 15:23
Its nearly 12 here, I wont be able to test this out by today

**barnabasbusa** 15:25
we need to get better mobile phone support for kurtosis

**barnabasbusa** 15:25
cc <@199561711278227457>

**jimmygchen** 15:26
can confirm my cpu has reached 90C


### 2024-09-02

**nishant0** 11:18
Even after allowing for multiple cores on each node, the improvement on cell and proof computation time is minor

It takes up 70% of the CPU's time
[attachment: image.png]

**barnabasbusa** 11:21
can you check with pre peerdas metrics, if blob kzg computation is still high?

**nishant0** 11:28
Thats one big difference vs mainnet. For the CL, blob kzg proofs are already computed when retrieving it from the EL via the engine

**barnabasbusa** 11:34
Could we not create a more realistic test by using precomputed kzg proofs on kurtosis?

**nishant0** 11:38
How does that work ? The CL only knows what the blobs are at the time of block building

**kevaundray** 11:40
Just to check I'm reading this right; it takes 7.3 seconds to compute the cells and proofs needed for a block and 100% of that time is spent in the C function call to c-kzg?

**kevaundray** 11:42
Also is this showing the accumulated time for calling computeCellsAndProofs, so assuming there are 7 blobs, the 7 seconds indicates that computeCellsAndProofs is taking 1 second each and was called 7 times for example

**nishant0** 11:42
So this is for the whole process and not just block building. But yeah from a 10s snapshot 7.3s is spent on the call to ckzg

**nishant0** 11:43
Yeah that would make sense

**kevaundray** 11:45
Is it possible to show cpu usage?

**kevaundray** 11:49
For a time of 7 seconds, I would expect the input to be 35 blobs computed sequentially

**nishant0** 11:52
What particular usage are you looking for ?

**nishant0** 11:52
Yeah but it appears to only be 6 blob txs

**kevaundray** 11:53
How many threads are being used for the computeCellsAndProofs section -- ie are we actually using N threads to call computeCellsAndProofs or is it all still being locked to one thread

**kevaundray** 11:56
<@476250636548308992> what branch of prysm are you using (for kurtosis)?

**nishant0** 11:59
Each call for each blob is on its own thread

**nishant0** 11:59
The branch is `peerDAS`

**nishant0** 11:59
https://github.com/prysmaticlabs/prysm/tree/peerDAS

**parithosh** 12:07
wdym by this? isn't the CL computing proofs the same way on mainnet? Or is the difference mev-related?

**nishant0** 12:12
its not, blob kzg proofs are retrieved from the EL as the El already verifies it along with the commitment in the particular blob bundle

**nishant0** 12:12
in peerDAS the big difference is that cell proofs are generated in the CL during the critical path

**parithosh** 12:14
ahh got it, i forgot this was the peerDAS chat. i thought something was off on local vs mainnet devnets 😅


### 2024-09-03

**jtraglia** 13:14
Have you tried computing blobs on a single-thread sequentially? Also, what is the kurtosis config? How many nodes are there in this local devnet?

**jtraglia** 13:17
We're wondering if excessive context switching might be the issue. As in, too many active threads competing for CPU time.


### 2024-09-04

**nishant0** 02:40
```
# Supernodes
  - cl_type: prysm
    cl_image: gcr.io/prysmaticlabs/prysm/beacon-chain:peerDAS
    cl_extra_params: [--subscribe-all-subnets, --pprof]
    cl_max_cpu: 0
# # Non supernodes
  - cl_type: prysm
    cl_image: gcr.io/prysmaticlabs/prysm/beacon-chain:peerDAS
    cl_max_cpu: 0
network_params:
  eip7594_fork_epoch: 0
  eip7594_fork_version: "0x50000038"
snooper_enabled: true
global_log_level: debug
additional_services:
  - dora
  - goomy_blob
```
This is the kurtosis config

**nishant0** 02:41
We did run it single-threaded before and the performance was worse, which is why we changed it to run it on its own thread individually

**nishant0** 02:42
This isn't an issue for signature verification in mainnet for all the attestations, seems specific to peerDAS.

**jtraglia** 03:12
Thanks for the config. I'll test it out myself tomorrow morning. How would I take a profiling snapshot?

**jtraglia** 03:14
Gotcha. Kev mentioned that performance seems to be better with gokzg. Is that correct? I suspect ckzg is having issues because of cgo & I'm not sure what we could do to fix that.

**nishant0** 03:15
```
go tool pprof -http=localhost:7070 127.0.0.1:$PORT/debug/pprof/profile
```
where `PORT` is the profiling port assigned by kurtosis

**nishant0** 03:18
Yeah definitely seems to be an issue with cgo, possibly the large amount of data being sent back and forth across cgo might be causing some issues since it is a completely separate stack.

**jtraglia** 03:28
How is performance if you configure `cl_max_cpu` to half of your system's cores? For an 8-core CPU, 4 for each. This could prevent computation overlap. Is it possible these two nodes are computing cell proofs at the same time?

**nishant0** 03:30
I can try but, each node is only computing cell proofs when its their time to propose. Since each slot only has 1 proposer its very unlikely to have them intersect with each other

**asn_d6** 15:31
<@476250636548308992> Hey. Can you please provide rough benchmarks for Prysm when its using gokzg? Like how much time does it take to call `compute_cells_and_kzg_proofs()` N times? Curious to see how close we get to the optimal time with gokzg (compared to the terrible performance of ckzg with golang). Thanks!

**asn_d6** 20:18
Hello all!

In Tuesday's PeerDAS call we discussed the amount of blobs that local block builders have time to prepare before they propose a block.

At the moment, the CL "prepares" the blobs by calling `compute_cells_and_kzg_proofs()` during the critical block building window of four seconds. This essentially computes the blob KZG proofs and it's a process that takes between 170ms and 300ms per blob on a single core of a decent CPU. This means that a 4-core decent CPU can prepare 32 blobs in two seconds. Two seconds is already too slow for just proof generation during block building.

Hence, If PeerDAS launches with a MAX_BLOBS_PER_BLOCK of 32 blobs (or possibly even 16) there is not enough time for actors with limited resources (i.e. few cores, or older CPUs) to prepare all those blobs.

**asn_d6** 20:18
Here are three ways to look at this problem:

1) Keep the status quo: Most local block builders will be using a multi-core machine that can process a good amount of blocks in the allowed window. An eight core CPU can prepare 32 blobs in one second.  Acknowledge that it's OK for local block builders with low resources to not be able to fill the maximum amount of blobs.

2) Pre-prepare blobs on the EL: The EL actually sees the blobs in the mempool **well before** the new slot. This allows the EL to pre-prepare the blobs as it sees them, and then pass them already prepared to the CL. For this approach to work:
   1) the EL needs to know when the CL is gonna propose
   2) the EL needs to know which blobs it should prepare
   3) the EL must run the PeerDAS cryptography library to prepare the blobs
   4) the engine API must be enhanced to allow the cells/proofs to be passed to the CL

3) Pre-prepare blobs on the CL: The CL knows when its gonna propose. Some seconds before it proposes, the CL asks the EL for the blobs floating in the mempool. The EL passes the list of blobs to CL, and the CL prepares them ahead of the new slot. This means that the engine API needs to be enhanced to allow this communication to take place.

I won't go deeper into the various options and the pros/cons of each, so as to not drag this message longer.

Alex will allocate a slot on tomorrow's ACDC to discuss this matter.

Thanks!

**bridge-bot** 21:00
<dankrad> I would strongly favour option 3 over option 2, because 2 breaks the separation of concerns between EL and CL. Sample proofs are a detail of data availability implementation (that is also subject to more future changes) and the EL should not be concerned with it

**jtraglia** 21:49
<@476250636548308992> So we figured out the problem. Setting `max_cl_cpu: 0` does not use all CPU cores. When I set it to 6000 (millicores) the performance is much better (exactly what I would expect). We added some debug prints and it was clear that computation time scaled with the number of blobs. I'll share some screenshots.

**jtraglia** 21:49
This is with `max_cl_cpu: 0`
[attachment: image.png]

**jtraglia** 21:53
And this is with `max_cl_cpu: 6000`
[attachment: image.png]

**jtraglia** 21:53
It's a little strange that `runtime.NumCPU()` reports 20 in both cases.

**jtraglia** 21:57
Checking out `ethereum-package` (the kurtosis package), using 0 will use the default value for that client. See this code:

**jtraglia** 21:57
https://github.com/ethpandaops/ethereum-package/blob/main/src/cl/prysm/prysm_launcher.star#L84-L88

**jtraglia** 21:58
```python
cl_max_cpu = (
    int(cl_max_cpu)
    if int(cl_max_cpu) > 0
    else constants.RAM_CPU_OVERRIDES[network_name]["prysm_max_cpu"]
)
```

**jtraglia** 21:58
And for devnets, `prysm_max_cpu` is 1000:
https://github.com/ethpandaops/ethereum-package/blob/94dc531e332f4fd4466a9473dfec328a3a681b01/src/package_io/constants.star#L355


### 2024-09-05

**jimmygchen** 05:54
I mentioned on the call as well - the distributing blob building approach can also be an alternative to solving this.

The proposer CL could publish the block first and start computing the cell proofs in parallel.
- Once other nodes in the network receive the block, they would likely be able to fetch the blobs from the EL (`getBlobsV1`) and make the block available before having to receive columns from gossip.
- if they're supernodes, they can compute the cell proofs from the EL blobs (they'll likely have enough CPU power to compute it quickly), and then publish it to the network.
- If the proof computation is the proposer's bottleneck, they might even receive the data columns via gossip first.

This only works for blob tx in the public mempool, if the builder includes a blob tx from the private pool, they'll need to have enough resources and bandwidth to build and disseminate the columns themselves.

**jimmygchen** 05:58
we've got a working implementation and could deploy to peerdas-devnet-2  too.
I'm in the process of collecting more metrics, but initial local testing show that this approach is possible with 32 blobs (with one of the proposer not publishing data columns at all), although it's a lot more stable with 16 blobs.

**jimmygchen** 06:17
^ this is not mutually exclusive with option 3 though. With option 3, even if the CL can compute the proofs on time, the other bottleneck is publishing up to 32mb of data (16 blobs with gossip amp) to the network timely.

**parithosh** 08:10
oh shit, I'm so sorry about that :/
I'll change the behaviour to use all CPU cores if set to 0, that should be the expected outcome

**nishant0** 08:41
hey this is what i have:
```
Benchmark/ComputeCellsAndKZGProofsParallel(count=1)-8                    5     204123746 ns/op    20527800 B/op       81809 allocs/op
Benchmark/ComputeCellsAndKZGProofsParallel(count=2)-8                    5     416978469 ns/op    20527896 B/op       81810 allocs/op
Benchmark/ComputeCellsAndKZGProofsParallel(count=4)-8                    2     777799406 ns/op    20527848 B/op       81809 allocs/op
Benchmark/ComputeCellsAndKZGProofsParallel(count=8)-8                    5     212051057 ns/op    20527838 B/op       81809 allocs/op
Benchmark/ComputeCellsAndKZGProofsParallel(count=16)-8                   5     216389924 ns/op    20527857 B/op       81809 allocs/op
Benchmark/ComputeCellsAndKZGProofsParallel(count=32)-8                   5     214870414 ns/op    20527876 B/op       81809 allocs/op
Benchmark/ComputeCellsAndKZGProofsParallel(count=64)-8                   5     216945505 ns/op    20527896 B/op       81810 allocs/op
```
Interestingly, using multithreaded ops makes it worse ( count is the number of goroutines it runs with)

**nishant0** 08:43
ah ! That makes a lot more sense

**nishant0** 09:06
The problem with distributed blob building is that the latency for column broadcast still increases. In order for the supernodes to be able to construct all these data columns they need to receive the block first. This would roughly take 1 second to be gossiped across the network and then only can these nodes start building all the cells and proofs. The added latency of a data column across the network would be `block_propagation_time + column_construction_time` which would come up to around ~1.5 seconds for a powerful node.  This becomes even trickier in the context of timing games by proposers where they release a block at 2s instead of 0s in the slot which would move this window dangerously close to the 4s deadline. 

Generally everything should be ready to go at 0s in the slot, its fine to have this as a fallback in the case where the proposer can't broadcast the data columns at all. But this shouldn't be computed in the 4s proposal window in the normal case

**bridge-bot** 13:44
<dankrad> Maybe we could add a gossipsub channel to send block headers, that would be much faster than sending full blocks?

Then at least the supernode could start building as soon as they receive the header, and don't have to wait for the full block. 

(proposer can't send a header different from block to DOS attack because then they could be slashed)

**fradamt** 14:51
It doesn't need to be broadcast across the network though. Every node will likely be connected to many supernodes, and one should get it within two hops at most

**fradamt** 15:07
Can we agree on a word other than supernode? It really fails at communicating what kind of node we are talking about imo

**parithosh** 15:08
masternode /s

**bridge-bot** 15:23
<dankrad> Telegram group to continue discussion on distributed block building: https://t.me/+_WyAuIAMVfxhZDlk


### 2024-09-06

**nishant0** 06:08
Even in the optimistic case its still added latency to column propagation

**jimmygchen** 06:11
There's always going to have latency waiting for block headers. Even if the propose node has the proofs ready to go, if it's bandwidth limited, then it's unlikely it would be able to broadcast the blobs timely

**nishant0** 06:24
You would only need to wait for block header if the proposer can't publish the proofs at 0s . If it has the proofs ready to go, it can be propagated in parallel with the block

**jimmygchen** 06:26
but if the proposer if bandwidth limited, it may take longer for them to propagate the blobs than for a supernode to compute and publish right?

**nishant0** 06:32
If nodes can participate on mainnet right now, they should be able to broadcast columns at the current blob count. I don't think bandwidth constraint will be a bottleneck unless we start raising the blobcount. The issue is the compute power of most nodes in the network at the current count of 6. It will always be added latency to compute these column proofs

**jimmygchen** 06:38
oh ok, I've been assuming 16 / 32 blobs on these discussions, I think we'd want to raise blob count when we ship peerdas?

**nishant0** 07:03
Its likely that the blobcount will change. I don't know if we will be going as high as 16/32 , but even with 3/6 this is an issue. With bandwidth being *manageable* . For self-building to continue being viable, we should not rely on having the proof computation happen in the critical path

**bridge-bot** 07:07
<fradamt> Have there been further benchmarks of how long proof computation takes on a node while it's busy doing other stuff in its proposal slot?

**nishant0** 07:13
I don't have exact benchmarks but it does appear to be roughly 600ms on my node for about 6 blobs in kurtosis.

**nishant0** 07:14
I expect mainnet would be a different case, we could possibly measure this on mainnet/testnet nodes by computing columns when proposing the block. Holesky would be a good candidate

**jimmygchen** 10:18
<@520034910149410861> The chart here doesn't show enough granuarity (will fix the buckets), but it shows that computation time falls between 250ms - 500ms on a 16core cpu for both 8 blobs, and 16 blobs. This node runs 64 validators and also perform distributed blob building on a small devnet. Will be interesting to see it on holesky though.
[attachment: image.png]


### 2024-09-17

**jimmygchen** 11:47
Notes from PeerDAS breakout call today:
https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing

- Welcome back <@412614104222531604> 🎉 
- Teams progressing well and will continue with local testing and iron out forking issues before `peerdas-devnet-2` launch 🚀
- Distributed Block Building breakout call later today 🛠️
- The main remaining spec change before we can ship PeerDAS is validator custody

Video will be uploaded later (<@415109946682769408> 🙏 )

**hsiaowei** 15:08
Thank you <@466006586477772831> 🙏
The video has been uploaded: https://youtu.be/UYUJCbDf6po
I added the meeting chat & AI summary to the notes. (The first thing I wanted to check in the video was what happened with Barnabas's dog. 🎉)

Happy Moon Festival everyone! 🎑🥮


### 2024-10-01

**hsiaowei** 12:13
Thank you to <@466006586477772831> , notes from PeerDAS breakout call today:
https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing + Zoom chat log + AI summary.

Video: https://youtu.be/v5BWEX4FYnw

**hsiaowei** 18:07
Hey! As I briefly mentioned in today's PeerDAS breakout, <@1010280066028142662> and I recently started to work on improving (Peer)DAS R&D transparency and communication.

We put some ideas in this doc: https://notes.ethereum.org/@hww/das-acc
Including:
1. Creating a (Peer)DAS Contributor List to enhance collaboration channels and improve transparency across teams.
2. Preparing a PeerDAS Resource Collection and FAQs to provide educational resources for the community.

Hopefully, it will help strengthen PeerDAS readiness and focus efforts on delivering PeerDAS. 🫶 

**[ACTION REQUEST] To the generate the (Peer)DAS contributor list, please help fill in this form: https://forms.gle/tt1L2QvSq3JnKPoW7 **

Thank you for your time!


### 2024-10-02

**m.kalinin** 08:36
Merged!
https://github.com/ethereum/execution-apis/pull/559

**jochembrouwer** 11:29
The SSZ encoding of the blob, is this mandatory?

**lightclient** 12:59
it is mandatory


### 2024-10-15

**jimmygchen** 11:49
Notes from the PeerDAS breakout call today:
https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing

- Client teams have been investigating various sync issues on `peerdas-devnet-3`. Some clients are functional on the main fork (Prysm, Lodestar etc).
- There is a proposal to launch the next devnet with only supernodes as an immediate step. For now, teams will continue to debug the current devnet for another 1-2 weeks. 
- Issue raised regarding KZG verification time during sync (Prysm) and batching the verification seems to significantly improve this.
- Client teams to review Katya's DAS metrics PR and provide feedback

Video will be uploaded later when  <@415109946682769408> is back 🙏

**hsiaowei** 12:48
Thank you <@466006586477772831>!

YouTube video here: https://youtu.be/o2hpnJBjSyw


### 2024-10-23

**popef** 02:32
I have a significant refactor in the spec for both Deneb and PeerDAS. https://github.com/ethereum/consensus-specs/pull/3993


### 2024-10-29

**hsiaowei** 11:46
PeerDAS breakout #11 
Agenda: https://github.com/ethereum/pm/issues/1183
YouTube video: https://youtu.be/QBNPQhDYgcY
Meeting notes: https://docs.google.com/document/d/1Ng2IrCe28kTt1BnIsjtMlKHq2MHgaja24LhFXSvqfJQ/edit?usp=sharing


### 2024-10-30

**abcoathup** 00:18
<@415109946682769408> would be great if you could add a short summary of actions/decisions (either here or Eth Magicians)
https://ethereum-magicians.org/t/peerdas-breakout-11-october-29-2024/21383

**jimmygchen** 04:06
- Client teams have been working on sync refacotring, pectra rebase, various optimisation and devnet issues.
- `peerdas-devnet-3` is in a pretty bad state and will be shut down today. `peerdas-devnet-4` has been scheuled for end of November.
- Client teams discussed whether to activate PeerDAS at the Fulu fork, and agreed to discuss with the wider group in the next ACD.
- Discussions on various spec changes: `consensus-spec#3832`, `consensus-spec#3993`, and activation of `EIP-7742`. Client teams to review the PRs and provide feedback.
- Discussed PeerDAS metric PRs, client teams to review and provide feedback.
- The next breakout call will be cancelled due to devcon, next call will be on the 26th Nov.


### 2024-11-11

**etharkh** 11:18
Hi everyone.  I am looking for a beacon api ednpoint which let me retrieve partial data from the beacon state without fetching the full beacon state.
I am intersted in getting data on withdrawals
```
    // Withdrawals
    nextWithdrawalIndex
    nextWithdrawalValidatorIndex
```
Is there any API endpoint which I can call for these except `/eth/v2/debug/beacon/states/{state_id}`


### 2024-11-12

**potuz** 03:07
There's no endpoint for this afaik, if there's a real world use you could open a PR in the beacon API repo, it's very simple to implement

**potuz** 03:09
There's another endpoint that hasn't been approved yet but that clients are implementing that returns any piece of the state with a Merkle proof

**potuz** 08:32
That will also serve you

**etharkh** 14:36
Thanks. The real world scenario would be to get estimate on when the next withdrawal of a validator would happen. Having to fetch the full beacon state only for this info, would be too much of data waste. I will open an issue there

**jgm** 15:34
You don't need the full state, the current block and validators state is enough.

If you want this information as a one-off you can use something like this:

```
ethdo validator withdrawal --validator=12345
Withdrawal expected at 2024-11-13T04:25:23 in block 10387325
```

If you are running this repeatedly then you could fetch the data periodically to keep it relatively fresh.  Bear in mind that it's only ever going to be an estimate until very close to the actual withdrawal block (because blocks can be not proposed or orphaned, which pushes all subsequent withdrawals further out).


### 2024-11-15

**etharkh** 10:26
Great Thanks.  I totally missed that withdrawals are also visible on execution payload of beacon block body. 
I will just fetch the block body : eth/v2/beacon/blocks/finalized
and get the execution_payload.withdrawals. The last index+1 would be the `next_withdrawal_validator_index`

**jgm** 10:44
For an estimate of the next withdrawal you also need to know which validators are eligible for withdrawal, hence requiring the validators state as well.

**etharkh** 16:20
That is true. However, the estimate error by considering all are withdrawables, would be just a few slots, I dont expect 100s of unwithdrawable validators having subsequent indexes.

**jgm** 18:09
Current validator statuses:

```
Validator states:
  Pending: 371
  Activating: 498
  Active: 1077451
  Exiting: 768
  Exited: 583831
```

So it is likely that at least 1/3 of the validator indices aren't eligible for withdrawal.  Up to you as to if you are okay with that level of imprecision.


### 2024-11-19

**etharkh** 08:09
good point, best is at least considering the length of the queue as withdrawables not the whole validator set. Thanks


### 2024-12-18

**jimmygchen** 11:53
Two small PRs related to PeerDAS subnet decoupling for review please 🙏  cc <@964433541813375036> <@592004585506340885> 
https://github.com/ethereum/consensus-specs/pull/4060
https://github.com/ethereum/consensus-specs/pull/4059

**popef** 12:45
Addressed


### 2024-12-20

**notnotstorm** 02:01
what is the right way to think about blobcount bottlenecks under peerdas? what will be the specific constraints that limit blobcount per block? with full 2d peerdas horizontal scaling, what might prevent us getting to 100+ or 1000+ blobs per block?

**leobago** 10:45
One of the main constraints is network bandwidth. How fast can the block builder disseminate the entire block over the p2p network, how fast can validators and full nodes download parts of it. And then how fast can they sample the other parts of the data to verify if the block is indeed available or not. There is also some computational work related to erasure coding and KZG proofs and verification.

**cskiraly** 15:11
<@716119813675548694> So with PeerDAS, and SubnetDAS, and any 1D structure, where both the sharding and the sampling is done at the column level, you bandwidth requirements scale linearly with blob count. More or less the same holds for CPU requirements, which to some extent also transforms into delay, although some parts of the processing can be parallelised to multiple cores (assuming your cores are not busy doing other things, but they ofter are busy).

In the 2D case we are trying to move away from these linear scaling properties. Still we need:
- Enough custody rows and columns for statistical coverage on the DA side.
- A networking stack that can handle the amount of row/column “topics” we deal with.

Maybe even more importantly, we need the builders to be able to push out the data needed, with the required level of redundancy. There are a few proposals around this on the table (e.g. distributed block building), but if you assume a single home builder doing this, it is easy to see that bandwidth is a clear bottleneck.

**notnotstorm** 17:59
does a builder need all of the 2D peerdas'd blobs in order to build the block? or just the hashes of blobs?


### 2024-12-21

**boma_naps** 12:32
Technically No, they don't need to hold all the 2D peerDAS system to build, they can use hashes of blobs instead. but there are some tradeoff regardless of which is been used like the need to make sure the blobs are available and that the network itself has sufficient redundancy to enable validators to verify the data, also there should be enough data across the network for validators to sample and reconstruct blobs, as this blobs increases, so will bandwidth and computational needs grow here by affecting the scalability of single builder which leads to my dumb question: What happens if redundancy or distribution fails, will block verification fail as well?

**notnotstorm** 21:12
I'm looking for a handwavey formulaic understanding of what limits the max blobs per block

lets say we compute redunancy with this formula:
```
redundancy = n_validators * n_blobs_per_validator / n_blobs_per_block
```
without peerdas, `n_blobs_per_validator=n_blobs_per_block`, and so `redundancy=n_validators`

we can rearrange formula to compute max blobs per block for a given level of redunancy. for example lets say we want `redundancy>1000`, `n_validators=100000`, `n_blobs_per_validator=6`. then:
`n_blobs_per_block < n_validators * n_blobs_per_validator / redundancy = 600`

is this the right way to think about the problem?


### 2024-12-22

**boma_naps** 13:57
I don't think this is the ideal formula to precisely look at this, because the major factor limiting the maximum blobs per block is bandwidth. Sending more blobs requires more bandwidth for propagation and storage.

**boma_naps** 14:14
I can't figure out how to type formula on Discord, before we can come up with this we need to account for; Number of active validators in the network, Number of samples of each blob is divided into, Number of samples each validator is responsible for sampling from a blob, Desired redundancy, Maximum blobs per block.

**boma_naps** 14:31
My thoughts might be wrong


### 2024-12-23

**notnotstorm** 08:54
well assuming full 2D peerdas where the proposer only needs to collect hashes of each blob, bandwidth is mostly encapsulated by `n_blobs_per_validator` in the formula I wrote above. using `n_blobs_per_validator=6` would mean that validators need only 6*128KB of blobs per block

if my understanding is flawed (very possible) please let me know

**boma_naps** 11:00
I think this is mostly correct there some gaps for example If validators are sampling overlapping subsets of the same blob, actual redundancy might be higher than your formula suggests.


### 2024-12-26

**boma_naps** 08:29
I don’t know if I can post an image here so I can show you what I formulated and give your input on what you think


### 2025-02-27

**jimmygchen** 03:18
Added some more R&D tasks from various discussions to the PeerDAS readiness checklist: https://github.com/ethereum/pm/pull/1333


### 2025-03-03

**pnyda** 13:17
Is there any research on mempool sampling for 2D extended blobs? I read this document https://hackmd.io/@fradamt/blob-tickets I get that this works for 1D extended blobs, but I was wondering what happens in the case of 2D extended blobs. A guy who sends a blob tx can extend his blob horizontally before posting it on the mempool, because he knows his blob, but who is going to be responsible for extending the multiple blobs vertically? Is the L1 builder going to extend all columns vertically? Or is it gonna be a more of a distributed approach where each column subnet is responsible for extending the column vertically on their own? or is this an open question?  <@555483069038198827> <@520034910149410861>


### 2025-04-08

**greystroke** 01:33
Why will there be a premium for Ethereum DA versus altDA options (EigenDA, Celestia, Near and even AWS)? The main advantage I can see is it requires less security assumptions when both L2 proofs and DA are posted to the same L1. Beyond this quality of DA argument, are there any specific and concrete UX/UI or functionality advantages for L2s and their users if a rollup uses L1 DA versus alt-DA? Any additional functionality in cross-L2 composability and bridging, or anything else, which is not available to L2s that use alt-DA?

**leobago** 10:11
I pushed this a few weeks ago. This is my vision of how this could work. https://hackmd.io/TB0cLLa5S6-mrGdODj1l_A


### 2025-06-10

**jimmygchen** 12:52
<@412614104222531604> <@531934490826768418> <@491624610215886849> <@199561711278227457> 
So.... have we agreed on this?
1. update CGC immediately
2. optional backfill 
3. new status msg field `lowest_block_slot` field?

Let's bring it up in the PeerDAS breakout

**barnabasbusa** 12:54
+ advertise correct cgc when fulu fork epoch < far away epoch

**bridge-bot** 12:58
<Leobago> There is a backfill session after the peerDAS session

**bridge-bot** 12:59
<Leobago> BTW, i was asked to share this here: https://ethresear.ch/t/a-new-design-for-das-and-sharded-blob-mempools/22537

**manunlp** 13:26
https://github.com/ethereum/consensus-specs/pull/4373

**manunlp** 13:27
Actually I'm not sure if it should be done in status or metadata.
The issue is if we do it status, a the peer could think that the updated cgc in ENR/metadata corresponds to the (old) value in status.
(Prysm requires status twice per epoch.)

**barnabasbusa** 13:27
Also pinged all cl devs

**agnxsh** 14:53
so we do enr before fulu and metadata after, i think that is ok?

**agnxsh** 14:54
> update CGC immediately
> optional backfill
if we update cgc immediately and keep backfill optional, are we not preparing for a potential downscoring spree?

**jimmygchen** 16:20
There’s a new proposal to add a lowest_block_epoch field to status message to address that. Just had a breakout and seems like a good solution without introducing too much complexity.

**jimmygchen** 16:22
So if a node increases CGC, and advertise it immediately, they’d update lowest_block_epoch to the current epoch, to indicate they only have the advertise columns from this point. So peers would not Downscore them from not having columns before this epoch. 

If the node chooses to backfill, then it will update this field as they progress with backfill.

**jimmygchen** 16:24
Happy to create a spec PR tomorrow morning if no one gets to it. <@412614104222531604> <@531934490826768418>

**jimmygchen** 16:25
Thanks for volunteering <@412614104222531604> 🤗

**agnxsh** 16:26
alright

**parithosh** 16:29
He might not see msgs for a bit, feel free to commit him to other tasks 😂

**manunlp** 19:58
Proposal <@&1367819082019377202> :
https://github.com/ethereum/consensus-specs/pull/4374

**Note 1:** This proposal does not take into account the <@833706406699073536> 's idea about bitmasks to allow beacon nodes to convey different coverage ranges for different sets of columns. Could you tell more about it?
**Note 2:** Issue from <@293154341127454721>: If a malicious peer advertises a given `cgc`, but keeps maintaining its `lowest_slot` equals to `head_slot`, then the malicious peer will never have to actually serve any sidecar, without being penalized.

This is the idea resulting from the breakout session.


### 2025-06-11

**parithosh** 08:50
Isnt note 2 true if the malicious node advertises that it’s syncing forever? Or do you request data from syncing peers?

**cskiraly** 15:58
Regarding note 1, we've discussed it with <@833706406699073536> and others after the breakout yesterday. To put things in perspective:
- the bitmaps would allow us to do least frequent chunk based scheduling, which is well known to be more efficient than a strictly ordered backfill.
- as an analogy, you can think of the video streaming solutions built on bittorent tech. You have the option to use "normal chunk scheduling", "in-order download", and even prioritize "first and last chunks". Each has its reasons and performance characteristics. 
- the main question is what value do we associate with various parts of the history within the 18 days. We've already said that the head (filling forward) is more valuable than backfilling. But is there a difference in going back? Is recent backfill history more valuable than the part 18 days ago, which will soon just fall out of the window? I don't think we have a clear answer to this at the moment.

**cskiraly** 16:04
I hope I've summarized things correctly 🙂

**__kasey__** 16:11
My suggestion was to add something like the following:
```
class Status(Container):
    ...
    columns_available: List[AvailableColumns, N]
```
Where `AvailableColumns` looks like:
```
class AvailableColumns(Container):
    minimum_slot: Slot
    columns: Bitvector[128]
```
This would be useful for ordinary cgc increases, where the beacon node has some set of columns only recently, and others perhaps going back to the beginning of the retention period.

**__kasey__** 16:11
Note that I would love to replace all of our rpc requests that use column indices with bitvectors as they would also make by-root and by-range requests far more compact. I also think it would be nice to allow by-range requests to specify a list of something like `AvailableColumns` values to give us more flexibility to deal with situations where we are missing part of a batch for some columns (eg we got a partial batch from a peer when range syncing, or we are backfilling across the epoch where custody requirements changed).


### 2025-06-12

**hangleang.eth** 06:23
<@&1367819082019377202> is there any CL already implement BPO fork digest? I would like to test interop with

**dmitriishmatko** 10:20
we have added nfd to beacon-API's GetIdentity, to ENR, but it's not here https://github.com/ethereum/consensus-specs/blob/dev/specs/fulu/p2p-interface.md#metadata
Is it intentional?

**dmitriishmatko** 13:58
The question to other CL teams. 
We found an issue in our implementation on RPC negotiation. We don't have mechanism to dynamically add v2 Status support. So as far as FULU is scheduled we register both v1 and v2 and when 2 nodes with v2 meet each other, they choose v2 for exchange even if both are in Electra. 
We could probably fix it one day, but looks like it's deep in libp2p implementation we never had active handlers registration. We always register everything at startup.
Does anyone have similar issue?

**bridge-bot** 14:46
<jimmygchen> Exchanging v2 before fulu seems ok if both nodes support it?

**dmitriishmatko** 15:03
yeah, same for me
but do we allow this in spec? I think we should allow

**dmitriishmatko** 15:05
There are also cases electra-fulu, crossing the fork boundary etc. It sounds legit for me to allow v2 exchange before the fulu, otherwise there are several places to get bugs


### 2025-06-13

**lucassaldanhaconsensys** 08:21
Teku is going to support StatusV1/StatusV2 regardless of the fork, fully based on the multistream agreed version.


### 2025-06-20

**dmitriishmatko** 15:49
<@592004585506340885> could you take a look please?

**jtraglia** 16:17
Hmm is it necessary here? I don't believe it is.

**dmitriishmatko** 17:04
ahh this one was rejected https://github.com/ethereum/beacon-APIs/pull/538

**dmitriishmatko** 17:04
ook


### 2025-06-25

**agnxsh** 11:34
is there downscoring if one doesn't comply to v2 pre-fulu, there shouldn't be any

**agnxsh** 12:40
cc <@425907307621122049>

**dmitriishmatko** 12:41
there shouldn't be 
we just handshake based on compatibility of the other side

**dmitriishmatko** 12:41
if other side answers that only v1 is supported, we should use v1 too

**agnxsh** 13:56
thanks

**lucassaldanhaconsensys** 23:17
correct, it is mostly part of multistream negotiation and no downscore involved


### 2025-06-27

**dmitriishmatko** 12:48
It would be good to see word `GROUP` in all 3 constants for clarity. A bit not clear after column/group separation
```
SAMPLES_PER_SLOT: 8
CUSTODY_REQUIREMENT: 4
VALIDATOR_CUSTODY_REQUIREMENT: 8
```


### 2025-06-30

**jimmygchen** 00:33
I agree this is quite confusing.
`SAMPLES` is the number of columns a full node must sample, so it's not number of groups I think.

`CUSTODY_REQUIREMENT` and `VALIDATOR_CUSTODY_REQUIREMENT` are number of custody groups - and i think it make sense to clarify it.

**fradamt** 05:25
For custody sampling, `SAMPLES_PER_SLOT` is also a number of custody groups, since that's what you're sampling. In general it could be any "vertical unit" that you're able to sample

**jimmygchen** 06:18
ah i might have misunderstood it, in my mind `SAMPLES_PER_SLOT` is the number of samples a node need to verify - for 1D its the entire column and for 2D its a cell - regardless of how we group the nodes in the network.

**jimmygchen** 06:35
yeah in that case i feel like it's worth the clarification - in LH we currently use `SAMPLES_PER_SLOT` as number of columns, so we'll need to fix that

**jimmygchen** 06:38
lets say if we decide to make columns smaller and increase number of columns to 512,  how would the change look like?

I assume we have to also increase the number of custody groups - otherwise, if `SAMPLES_PER_SLOT` is the number of custody groups, then we'd end up sampling more columns and requiring the same bandwidth

**jimmygchen** 06:55
I guess we'd have to also tweak the number of custody group and custody requirements. (Sorry, going off-topic a bit 😅 )

**fradamt** 07:21
> lets say if we decide to make columns smaller and increase number of columns to 512,  how would the change look like?
> 
> I assume we have to also increase the number of custody groups - otherwise, if SAMPLES_PER_SLOT is the number of custody groups, then we'd end up sampling more columns and requiring the same bandwidth

If we don't increase the number of subnets as well, there would anyway not be a way to "subnet sample" columns individually. We could say that columns are the sampling unit, but effectively you'd still be downloading whole custody groups. And for peer sampling, which definitely should have columns as the sampling unit, the selection of samples is very different, so regardless we don't have a way to say "this is the set of samples you care about, up to you how you get them (subnet sampling, peer sampling...)"

See the discussion [here](https://github.com/ethereum/consensus-specs/pull/4251#discussion_r2045001427).

**jimmygchen** 07:30
yeah make sense, thanks for linking the PR, i missed this one!

**jimmygchen** 07:35
ah ok and the reason here (discussion in the above PR, cc <@425907307621122049>) but may no longer be relevant with the removal of peer sampling
> I would consider changing SAMPLES_PER_SLOT to not specify the units, so that it can be used by both custody sampling (sample = custody group) and the separate peer sampling spec (sample = column)

**dmitriishmatko** 16:01
It sounds even more strange for me.  Especially if we want to have 2 differrent sampling we'd better have 2 separate constants for such case: GROUP_SAMPLES_PER_SLOT and PEER_SAMPLE_COLUMNS_PER_SLOT for example

**dmitriishmatko** 16:02
But as far as we dropped peer sampling, it's not needed now. Everything is about groups (which is not clear)


### 2025-07-01

**fradamt** 00:12
It doesn't make sense to me to have two constants, the number is going to be the same because security is about how many samples you get, not about how "wide" the samples are

**fradamt** 00:12
You can think of `SAMPLES_PER_SLOT` as a security parameter without units I guess

**fradamt** 00:14
And whatever sampling you  choose to do needs to get `SAMPLES_PER_SLOT` random/pseudo-random samples, for whatever sample definition you use, as long as it's some verifiable vertical slice of the extended matrix

**fradamt** 00:17
As for custody sampling specifically, this paragraph clarifies that we are sampling custody groups:

```
At each slot, a node advertising custody_group_count downloads a minimum of sampling_size = max(SAMPLES_PER_SLOT, custody_group_count) custody groups, selected by groups = get_custody_groups(node_id, sampling_size)
```

Would you want more clarifications here?

**dmitriishmatko** 12:30
I've just suggested. No support is ok. Some support is ok 😀

**fradamt** 12:38
What do you mean by support? 🙂

**fradamt** 12:38
Anyway, happy to add clarifications if needed, just wanted to explain the current state more

**dmitriishmatko** 17:20
I mean if noone else wants this I'm pretty fine to keep it as is
We have enough info around to clarify it, like the method you mentioned

**dmitriishmatko** 17:21
I just used to have long names for everything in Java 😂


### 2025-07-02

**jimmygchen** 00:44
you can still have it in Teku 😄 we just renamed ours from `sampling_size` to `num_of_custody_groups_to_sample`


### 2025-07-03

**jimmygchen** 07:36
Benchmark for serde costs (JSON vs SSZ) in `BlobsBundle` used in engine API:
https://hackmd.io/@jimmygchen/HygYqsmSle

**agnxsh** 10:23
pretty valuable, thank you <@466006586477772831> 😄


### 2025-07-19

**raulvk** 10:33
Very useful, thanks! The conclusions state that decoding with SSZ gains more advantage as the blob count increases — but it looks like it (almost) consistently underperforms JSON (by a short margin). Is this an impl thing?

**raulvk** 10:47
Would be great to have benchmarks across all impls. And maybe agree on a trigger condition to seriously consider a migration, eg. when the delta represents 1% of block validation time (4s).


### 2025-07-30

**ncitron** 16:14
qq about the current PeerDAS (with subnet sampling) scheme. What is the most natural way to scale this scheme? Is it to decrease the size of the cells (increasing the number of subnets) which will let us increase the number of blobs but consume the same bandwidth?

**ncitron** 16:16
or is the current thinking to try and get 2D sampling to scale rather than 1D

**fradamt** 16:28
Here's some thinking on that 🙂 https://ethresear.ch/t/revisiting-secure-das-in-one-and-two-dimensions/22762


### 2025-08-04

**fradamt** 10:37
Coming back to this, imo in the short term there isn't much of a reason to go to 2D. For a few reasons:
- We can first get a lot of efficiency gains by just minimizing the networking overhead (duplication factor in particular), which is currently very high. This could for example look moving to to pull-based gossip or to peer sampling. The ROI here is much higher than big architectural changes.
- Looking at the last table in the post above, 2D is about ~3x more efficient than 1D with 32 field elements per cell (1/2 the current). However that's only considering the samples themselves, and not the data distribution. I think a minimal distribution would be 1 row and 1 column per node, versus 1 row in 1D (we want to add this for distributed reconstruction). The table in the picture takes into account custody as well, and as you can see 1D is only ~50% worse with 32 field elements per cell. Imo in the short term it neither makes sense to try to get this extra efficiency by moving to 2D, nor by cutting the cell size down much more than 2x for 1D (at the cost of more computational overhead from proof computation and verification). I think we should most likely move to 32 field elements per cell, but beyond that (even after having reduced the networking overhead) I think it's worth focusing efforts elsewhere instead (e.g. the mempool and its integration with the rest of the system). 

Eventually 2D is better if we want to increase the blob count a lot more, because 1D efficiency just scales with blob count while 2D only does for the custody part (though we could first increase the size of blobs as well). However imo there just isn't a lot of urgency to go there quite yet.
[attachment: image.png]


### 2025-11-17

**pcaversaccio** 08:15
ok apparently there is a PeerDAS channel (thx <@798785877815459891>); resposting here: https://discord.com/channels/595666850260713488/856943705209569291/1438874788960534650

**pcaversaccio** 08:15
> I haven't found a specific PeerDAS channel, so I'm asking here. Please take this an example from someone who is not a core dev but is trying to follow and understand all the proposed technical changes. So I was reading PeerDAS (https://eips.ethereum.org/EIPS/eip-7594) a few times and also started testing on Sepolia. It was not clear to me that presigned "OG" EIP-4844 transactions will not propagate on the network layer after Osaka. After talking to a few people and also reading (https://blog.ethereum.org/2025/10/15/fusaka-blob-update) things became more clear. But the EIP is missing this important fact. Sure, you can do a conversion, but please point this out in the EIP. The original reason why I found out about this is that I have a simple script that raw-signs an EIP-4844 tx and broadcasts it on Sepolia. From the "unexpected eip-4844 sidecar after osaka" error I was very confused first.


### 2026-01-14

**leobago** 17:25
In the ACDC call last week, there was a question about how are we doing regarding Blobs, post-Fusaka/BPO1/BPO2 and no one had a very clear answer about it. So I did this study: https://ethresear.ch/t/blob-analysis-after-fusaka-and-bpo-updates/23853


### 2026-04-28

**trigdomide** 04:19
Hello, could you check your DM ? Thank you !


### 2026-05-05

**mratsim** 23:09
I have improved single-threaded PeerDAS crypto vs c-kzg-4844 by about 30% for 4x less precomputed table memory usage in Constantine.

https://github.com/mratsim/constantine/pull/619
[attachment: message.txt]


### 2026-05-27

**mratsim** 15:56
https://ethresear.ch/t/peerdas-30-acceleration-for-4x-less-memory-usage/24978

**jtraglia** 16:01
Nice, this is really cool!

**jtraglia** 16:01
Does Nimbus (cc <@654267572107083777>) plan on using Constantine for KZG soon?

**jtraglia** 16:03
I suppose other clients could use it too via bindings. I see them for Go and Rust.

**mratsim** 16:10
Needs to be audited. I got 2 quotes in the past based on https://github.com/mratsim/constantine/pull/483

But I think it would be nice to pool funds because it's expensive

**mratsim** 16:10
nethermind and Besu even have bindings

**mratsim** 16:11
https://github.com/besu-eth/besu-native/blob/c837d7b850612e601177e2d96be51c347fe42aa0/build.sh#L317

**manunlp** 19:32
Nice!

https://github.com/OffchainLabs/prysm/issues/16850

**tersec** 20:07
yeah, see what <@570268431522201601> said. it's not therefore in immediate plans right now, but we've of course looked at the idea. It has a lot of appeal


### 2026-06-23

**trigdomide** 11:29
Hello Kevin, could you check your DM please ?


### 2026-06-30


### 2026-08-03


### 2026-08-24

**trent_vanepps** 15:16
anyone have thoughts on this?

https://x.com/trent_vanepps/status/2091907333135671399


### 2026-09-04

**trent_vanepps** 17:31
new alltime highs for blob consumption
[attachment: image.png]

**trent_vanepps** 17:32
there might be a cool off period, but i think we should have a plan for the next BPO ahead of time - at what threshold of consumption should we increase?


### 2026-09-09

**leobago** 12:11
It's an ATH but is still not even half of the current target.


### 2026-10-09

**jtraglia** 13:27
Blob usage has declined again, below 5 blobs/block on average.
[attachment: image.png]

**barnabasbusa** 13:27
https://klipy.com/gifs/adrastea-rollercoster

**trent_vanepps** 13:31
i maintain the argument that you need to prepare for latent/unrealized demand

there are clearly large DA consumers which exist that do not use Ethereum DA because their usecase outstrips available supply

**trent_vanepps** 13:31
please do not overly anchor to the current userbase

**barnabasbusa** 13:31
we can schedule a BPO in 3 weeks approx imo.

**trent_vanepps** 13:32
great!

**barnabasbusa** 13:32
So if we do see some trend going upwards, we can always bump a bit

**trent_vanepps** 13:33
generally, if the average posture of core devs is "we dont need to increase" or "we'll wait until demand shows up to a certain level" we risk losing latent demand

**cskiraly** 13:33
I think the important part is to understand the undelying reasons. While I was not digging into this, I can imagine demand moving elsewhere because we are not signaling we would, or could, increase it.

**trent_vanepps** 13:34
> I can imagine demand moving elsewhere because we are not signaling we would, or could, increase it.

you dont have to imagine the counterfactual 🙂 there are large DA consumers which currently do not use blobs or cannot use it for eg. payments usecases because there is not enough supply

**barnabasbusa** 13:34
I haven't heard anyone saying this

**barnabasbusa** 13:34
haven't heard from L2s either that they hate paying for blob data

**trent_vanepps** 13:35
that's also a poor framing. no one is complaining about paying for blobs

but at a certain point, there is a cap on the total supply

**cskiraly** 13:35
I see lots of negative messages around this subject (no demand, no priority, not focus, etc.). My preferene would be to test higher and make sure what Barnabas said holds (I think it does), and then communicate that.

**leobago** 13:36
I don't think is a question about "we don't need" or "wait until demand arrives". The real question is whether the network can handle the pressure at a sustained high bandwidth level.

**leobago** 13:37
It is kind of equivalent to say to my kid, well you have no experience driving at 100km/h but here this bike that can go at 200km/h. Just in case you need it.

**cskiraly** 13:39
To be more specific, making sure we have the capacity when need arises requires networking changes. Until the attitude to networking improvements is "there is anyway no demand so there will be no demand till Hegota", we are just not giving good signs.

**trent_vanepps** 13:39
if you've spoken with DA consumers recently, please forward to derek at ethlabs! he's putting together a blob survey. my conversations with blob consumers suggest they would like a clear projection of the future to plan around

> give us the actual capability to support payments use cases that require way more throughput.

https://x.com/jessepollak/status/2092321710846742760?s=20

**trent_vanepps** 13:41
as a comparative frame: why are we increasing the gas limit 3.3X with glamsterdam? base fees are reasonably low lately

i assume it is because greater throughput to enable lower fees, even in congestion, is good consistent goal to have

the blob target/cap shouldn't be a threshold to hit, it should just be congestion pricing

**trent_vanepps** 13:42
[attachment: image.png]

**leobago** 13:47
meh, I have a different definition of the term "target".

**trent_vanepps** 15:16
cc. <@421767904053297152>

**jtraglia** 15:19
Hey Derek 👋 If it's possible, I would be very interested in seeing the survey questions you're working on!

**derekchiang** 15:30
<@592004585506340885> sure thing this is the survey: https://ethlabs.notion.site/3e46b805a717808c933cddc4879b6af9?pvs=105.  in practice we hop on a call with the project to walk through these questions, and as you can imagine we sometimes take the convo to other directions depending on what the project said, as opposed to strictly following the script.  but still these questions are generally the baseline

**jtraglia** 16:15
These questions look good to me, thanks for sharing!

**__flcl** 17:07
What could be a proper test before a significant increase?

